"""Verify the native PROCESS R2 library on the isolated development catalog."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from bootstrap import run

PROFILES = ("compact", "balanced", "fast", "debug")
PROGRAM = r'''
import tripol.process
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

slow=process.start(PYTHON,args:list(["-c","import time;time.sleep(4)"]),timeout:100)
assert slow.wait().timed_out()
abort=process.start(PYTHON,args:list(["-c","import time;time.sleep(4)"]))
assert abort.terminate()
assert not abort.terminate() and abort.wait().code==-4
big=process.run(PYTHON,args:list(["-c","import sys;sys.stdout.write('x'*80000);sys.stderr.write('y'*80000)"]))
assert big.ok() and big.truncated and len(big.output)==65535 and len(big.stderr)==65535
assert process.run("./missing-executable").code==-3
assert process.run(PYTHON,directory:"missing-directory").code==-3
assert process.run(PYTHON,timeout:0).code==-3
show "PROCESS R2 verified"
'''


def main():
    compiler, launcher = (Path(value).resolve() for value in sys.argv[1:])
    root = Path(__file__).resolve().parents[1]
    python = Path(sys.executable).resolve()
    suffix = ".exe" if os.name == "nt" else ""
    with tempfile.TemporaryDirectory(prefix="tripol-process-") as tmp:
        work = Path(tmp)
        (work / "espacio ñ").mkdir()
        library = work / "stdlib"
        shutil.copytree(root / "stdlib", library)
        shutil.copy2(root / "compiler/process-r2/process.tri", library / "process.tri")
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
