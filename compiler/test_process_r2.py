"""Verify the native PROCESS R2 library on the isolated development catalog."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from bootstrap import run
from development_stdlib import stage

PROFILES = ("compact", "balanced", "fast", "debug")
PROGRAM = r'''
import tripol.process
import tripol.files
assert process.supported()
assert process.id()>0 and process.executable()!="" and process.cwd()!=""
assert process.argc()==3 and process.arg(0)=="hello world" and process.arg(1)=="" and process.arg(2)=="--flag"
assert process.arg(-1,"fallback")=="fallback"
assert process.args().size()==3
assert process.env("TRIPOL_PROCESS_R2_TEST")=="available"

args=list([SCRIPT,"hello world","","quote\"and\\","東京"])
cmd=process.command(PYTHON)
assert cmd.directory("espacio ñ") and cmd.timeout(8000)
assert cmd.arguments(args) and cmd.environment("TRIPOL_CHILD_OVERRIDE","changed")
first=cmd.start()
second=cmd.start()
assert first.pid>0 and second.pid>0 and first.pid!=second.pid
assert first.active and second.active
a=first.wait()
b=second.wait()
assert a.success and b.success and a.exit_code==0
assert a.output=="hello world||quote\"and\\|東京|changed|available|espacio ñ"
assert b.output==a.output and a.stderr=="stderr ✓"
assert not first.running() and first.elapsed()>=0

run=process.run(PYTHON,args:list(["-c","print(18)"]))
assert run.success and (run.output=="18\n" or run.output=="18\r\n")
absolute=process.run(BASENAME,args:list(["-c","print(28)"]))
assert absolute.success
cfg=process.command(PYTHON)
assert cfg.inherit_environment(false)
assert cfg.arguments(list(["-c","import os;assert 'TRIPOL_PROCESS_R2_TEST' not in os.environ"]))
assert cfg.run().ok()

stdin_child=process.start(PYTHON,args:list(["-c","import sys;print(sys.stdin.buffer.read().hex())"]))
text_write=stdin_child.write("東京")
assert text_write.sent==6 and text_write.error==""
binary_write=stdin_child.write_hex("00ff")
assert binary_write.sent==2 and binary_write.error==""
assert stdin_child.close_stdin()
assert stdin_child.write("closed").error=="stdin_closed"
assert stdin_child.wait().output=="e69db1e4baac00ff\n" or stdin_child.result().output=="e69db1e4baac00ff\r\n"

deadline=process.start(PYTHON,args:list(["-c","import pathlib,time;time.sleep(.4);pathlib.Path('deadline-marker').touch()"]),timeout:80)
sleep_ms(650)
assert deadline.wait().timed_out()
assert not files.is_file("deadline-marker")

slow=process.start(PYTHON,args:list(["-c","import time;time.sleep(4)"]),timeout:100)
assert slow.wait().timed_out()
abort=process.start(PYTHON,args:list(["-c","import time;time.sleep(4)"]))
sleep_ms(150)
info=abort.sample()
assert info.error=="" and info.cpu_ms>=0 and info.rss>0
assert abort.terminate()
assert not abort.terminate() and abort.wait().code==-4
big=process.run(PYTHON,args:list(["-c","import sys;sys.stdout.write('x'*80000);sys.stderr.write('y'*80000)"]))
assert big.ok() and big.truncated and len(big.output)==65535 and len(big.stderr)==65535
assert process.run("./missing-executable").code==-3
assert process.run(PYTHON,directory:"missing-directory").code==-3
assert process.run(PYTHON,timeout:0).code==-3
binary=process.command(PYTHON)
assert binary.arguments(list(["-c","import sys;sys.stdout.buffer.write(bytes([0,255,4]));sys.stderr.buffer.write(bytes([200,0]))"]))
bytes=binary.run_binary()
assert bytes.ok() and bytes.output_hex=="00ff04" and bytes.stderr_hex=="c800"
job=binary.run_async()
answer=await job
assert answer.success
tree=process.command(PYTHON)
assert tree.tree()
assert tree.arguments(list(["-c","import subprocess,sys,time;subprocess.Popen([sys.executable,'-c',\"import time,pathlib;time.sleep(.8);pathlib.Path('escaped-child').touch()\"]);print('ready',flush=True);time.sleep(8)"]))
head=tree.start()
limit=monotonic_ms()+3000
seen=""
while seen=="" and monotonic_ms()<limit {seen=head.read();if seen=="" {sleep_ms(10)}}
assert find_bytes(seen,"ready")==0
assert head.terminate() and head.wait().code==-4
sleep_ms(900)
assert not files.is_file("escaped-child")
show "PROCESS R2 verified"
'''


def main():
    compiler, launcher = (Path(value).resolve() for value in sys.argv[1:])
    python = Path(sys.executable).resolve()
    suffix = ".exe" if os.name == "nt" else ""
    with tempfile.TemporaryDirectory(prefix="tripol-process-") as tmp:
        work = Path(tmp)
        (work / "espacio ñ").mkdir()
        library = work / "stdlib"
        stage(library, ("process",))
        script = work / "fixture.py"
        script.write_text(
            "import os,sys,time\n"
            "time.sleep(.05)\n"
            "parts=sys.argv[1:]+[os.environ['TRIPOL_CHILD_OVERRIDE'],"
            "os.environ['TRIPOL_PROCESS_R2_TEST'],os.path.basename(os.getcwd())]\n"
            "sys.stdout.buffer.write('|'.join(parts).encode('utf-8'))\n"
            "sys.stderr.buffer.write('stderr ✓'.encode('utf-8'))\n", encoding="utf-8"
        )
        body = PROGRAM
        for token, value in (("PYTHON", str(python)), ("BASENAME", python.name), ("SCRIPT", str(script))):
            body = body.replace(token, json.dumps(value, ensure_ascii=False))
        source = work / "process.tri"
        source.write_text(body, encoding="utf-8")
        env = dict(os.environ, PATH=str(python.parent), TRIPOL_NO_UPDATE="1", TRIPOL_PROCESS_R2_TEST="available")
        for profile in PROFILES:
            binary = work / (profile + suffix)
            run([compiler, "build", source, "--stdlib", library, "--profile", profile, "-o", binary], cwd=work)
            result = subprocess.run([launcher, binary, "hello world", "", "--flag"], cwd=work, env=env,
                                    capture_output=True, timeout=40, encoding="utf-8")
            assert result.returncode == 0 and result.stdout.splitlines() == ["PROCESS R2 verified"], (
                profile, result.returncode, result.stdout, result.stderr)
            print(profile + ": PROCESS R2 verified")


if __name__ == "__main__":
    main()
