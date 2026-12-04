"""PROCESS R2 native regression tests (Windows/Linux, all supported profiles)."""
import os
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
assert process.is_windows() or process.is_linux()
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
assert process.run("missing-executable")==126
assert process.run(CHILD)==7
first=process.capture(CHILD,"work",5000)
assert first.code==7 and first.failed() and not first.ok() and not first.timed_out()
assert first.output=="child output\n" or first.output=="child output\r\n"
assert not first.truncated and first.duration_ms>=0
second=process.capture(GOOD,"work",5000)
assert second.ok() and second.code==0
large=process.capture(FLOOD,"work",10000)
assert large.ok() and large.truncated and len(large.output)==65535
slow=process.capture(SLOW,"work",50)
assert slow.timed_out() and slow.failed()
assert process.capture("missing-executable").code==-3
assert process.capture(GOOD,"missing-directory").code==-3
assert process.capture(GOOD,"work",0).code==-3
again=process.capture(GOOD,"work",5000)
assert again.ok()
show "PROCESS R2 verified"
'''
with tempfile.TemporaryDirectory(prefix="tripol-process-") as tmp:
    work = Path(tmp)
    (work / "work").mkdir()
    def build(name, source, profile="balanced"):
        src = work / (name + ".tri")
        dst = work / (name + extension)
        src.write_text(source, encoding="utf-8")
        run([compiler, "build", src, "--stdlib", root / "stdlib",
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
