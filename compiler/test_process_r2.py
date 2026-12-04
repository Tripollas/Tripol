"""Isolated native-only PROCESS R2 candidate. Does not replace published stdlib."""
import os
import shutil
import sys
import tempfile
from pathlib import Path
from bootstrap import run

compiler = Path(sys.argv[1]).resolve()
root = Path(__file__).resolve().parents[1]
extension = ".exe" if os.name == "nt" else ""
program = r'''
import tripol.process
assert process.supported()
assert process.id()>0
assert process.executable()!="" and process.cwd()!=""
assert process.argc()==3
assert process.arg(0)=="hello world"
assert process.arg(1)==""
assert process.arg(2)=="--flag"
assert process.arg(-1,"fallback")=="fallback"
assert process.arg(3,"fallback")=="fallback"
values=process.args()
assert len(values)==3 and values[0]=="hello world" and values[1]=="" and values[2]=="--flag"
assert process.env("TRIPOL_PROCESS_R2_TEST")=="available"
assert process.run_inherited("missing-executable")==126
assert process.run_inherited(CHILD)==7
first=process.run(CHILD,"work",5000)
assert first.exit_code==7 and first.failed() and not first.success and not first.timed_out()
assert first.output=="child output\n" or first.output=="child output\r\n"
assert not first.truncated and first.duration_ms>=0
cmd=process.command(GOOD)
assert cmd.directory("work") and cmd.timeout(5000)
second=cmd.run()
assert second.success and second.code==0
large=process.capture(FLOOD,"work",10000)
assert large.ok() and large.truncated and len(large.output)==65535
child=process.start(SLOW,"work",50)
assert child.active
assert process.start(GOOD).code==-3
slow=child.wait()
assert slow.timed_out() and slow.failed()
assert process.capture("missing-executable").code==-3
assert process.capture(GOOD,"missing-directory").code==-3
assert process.capture(GOOD,"work",0).code==-3
again=cmd.start()
assert again.wait().ok()
assert not again.running()
assert again.exit_code()==0
show "PROCESS R2 verified"
'''
with tempfile.TemporaryDirectory(prefix="tripol-process-") as tmp:
    work = Path(tmp)
    (work / "work").mkdir()
    library = work / "stdlib"
    shutil.copytree(root / "stdlib", library)
    shutil.copy2(root / "compiler" / "process-r2" / "process.tri", library / "process.tri")
    def build(name, source, profile="balanced"):
        src = work / (name + ".tri")
        dst = work / (name + extension)
        src.write_text(source, encoding="utf-8")
        run([compiler, "build", src, "--stdlib", library,
             "--profile", profile, "-o", dst], cwd=work, isolated=True)
        return dst
    child = build("child", 'import tripol.process\nshow "child output"\nprocess.exit(7)\n')
    good = build("good", 'show "ok"\n')
    flood = build("flood", 'repeat 4000 {show "0123456789abcdefghijklmnopqrstuvwxyz"}\n')
    slow = build("slow", 'sleep_ms(3000)\n')
    body = program
    for token, path in (("CHILD", child), ("GOOD", good), ("FLOOD", flood), ("SLOW", slow)):
        body = body.replace(token, '"' + path.name + '"')
    os.environ["TRIPOL_PROCESS_R2_TEST"] = "available"
    for profile in ("compact", "balanced", "fast", "debug"):
        binary = build("process-" + profile, body, profile)
        output = run([binary, "hello world", "", "--flag"], cwd=work, isolated=True)
        assert output.splitlines() == ["child output", "PROCESS R2 verified"], output
        print(profile + ": PROCESS R2 verified")
