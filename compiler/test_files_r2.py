"""Native FILES R2 regression tests."""
import os
import sys
import tempfile
from pathlib import Path
from bootstrap import run

compiler=Path(sys.argv[1]).resolve()
root=Path(__file__).resolve().parents[1]
program=r'''
import tripol.files

assert files.mkdir("sandbox")
assert files.ensure_dir("sandbox")
assert files.is_dir("sandbox") and not files.is_file("sandbox")
assert files.size("sandbox")==-1 and files.size("missing")==-1
assert not files.exists("missing")
assert files.read_or("missing","fallback")=="fallback"
assert files.entry_count("missing")==-1
assert not files.is_empty_dir("missing")
assert not files.is_empty("missing")
assert files.is_empty_dir("sandbox")
func local_shadow()->int {
    files=list([1,2,3])
    return files.size()
}
assert local_shadow()==3
dir=files.directory("sandbox")
file=dir.file("note.txt")
assert not file.exists()
assert file.read_or("absent")=="absent"
assert files.create_text("sandbox/extra.txt","new")
assert not files.create_text("sandbox/extra.txt","overwrite")
assert files.read("sandbox/extra.txt")=="new"
assert files.delete("sandbox/extra.txt")
extra=dir.file("extra.txt")
assert extra.create_text("test") and not extra.create_text("again")
assert extra.delete()
assert file.create() and not file.create()
assert file.write("hello")==5
assert file.append("!")==1
assert file.read()=="hello!" and file.size()==6
assert file.write_lines(list(["alpha","beta"]))==11
lines=file.read_lines()
assert lines[0]=="alpha" and lines[1]=="beta"
assert files.append_lines(file.path,list(["gamma"]))==6
assert len(file.read_lines())==3
assert file.first_line()=="alpha" and files.first_line(file.path)=="alpha"
assert file.line_count()==3 and files.line_count(file.path)==3
assert file.contains_text("beta") and files.contains_text(file.path,"gamma")
assert not files.contains_text("missing","x")
assert file.append_lines(list(["delta"]))==6
assert file.line_count()==4
assert files.write_lines_atomic(file.path,list(["alpha","beta","gamma"]))==1
assert not file.is_empty()
assert file.info().name=="note.txt" and file.info().extension==".txt"
assert file.info().is_file and file.info().size==17
payload=ints(3)
payload[0]=0
payload[1]=255
payload[2]=10
assert files.write_binary("sandbox/raw.bin",payload)==3
data=files.read_binary("sandbox/raw.bin",3)
assert len(data)==3 and data[0]==0 and data[1]==255 and data[2]==10
assert files.create_binary("sandbox/empty.bin",ints(0))
assert files.size("sandbox/empty.bin")==0
one_byte=ints(1)
one_byte[0]=1
assert not files.create_binary("sandbox/raw.bin",one_byte)
payload2=ints(2)
payload2[0]=4
payload2[1]=5
assert files.write_binary_atomic("sandbox/atomic.bin",payload2)==1
invalid=ints(1)
invalid[0]=300
assert files.write_binary_atomic("sandbox/atomic.bin",invalid)==0
raw=files.read_binary("sandbox/atomic.bin",2)
assert raw[0]==4
assert files.write_atomic(file.path,"changed",false)==0
lines=file.read_lines()
assert lines[0]=="alpha"
assert file.write_atomic("changed")==1 and file.read()=="changed"
assert file.copy_to("sandbox/copy.txt")==1
assert file.copy_to("sandbox/copy.txt")==0
assert files.read("sandbox/copy.txt")=="changed"
assert files.rename("sandbox/copy.txt","renamed.txt")==1
assert not files.exists("sandbox/copy.txt")
assert files.move("sandbox/renamed.txt","elsewhere.txt")==0
assert len(dir.find(".txt"))==2
assert files.mkdir("sandbox/sub")
assert len(dir.directories())==1 and len(dir.files())==5
assert len(dir.entries())==6 and dir.count()==6
assert files.entry_count("sandbox")==6
assert len(files.find_prefix("sandbox","ren"))==1
assert len(files.find_suffix("sandbox",".bin"))==3
metadata=files.list_info("sandbox")
assert len(metadata)==6
records=dir.info()
assert len(records)==6
seen=false
for record in records {
    if record.name=="raw.bin" {assert record.size==3;seen=true}
}
assert seen
assert not files.is_empty_dir("sandbox")
assert files.is_empty_dir("sandbox/sub")
assert not files.rmdir("sandbox")
assert not files.delete("sandbox")
assert files.size("large.bin")==5368709120
assert files.copy("large.bin","too-large.bin")==0
assert not files.exists("too-large.bin")
assert file.move_to("sandbox/new.txt")==1
assert file.info().name=="new.txt" and file.read()=="changed"
assert file.clear() and file.size()==0
assert file.is_empty() and files.is_empty(file.path)
assert file.delete()
assert files.rmdir("sandbox/sub")
assert files.delete("sandbox/raw.bin") and files.delete("sandbox/empty.bin")
assert files.delete("sandbox/atomic.bin") and files.delete("sandbox/renamed.txt")
assert dir.remove()
show "FILES R2 verified"
'''
with tempfile.TemporaryDirectory(prefix="tripol-files-") as work:
    directory=Path(work)
    source=directory/"files.test.tri"
    source.write_text(program,encoding="utf-8")
    # Sparse file for int64 metadata; never load its bytes.
    large=directory/"large.bin"
    large.touch()
    if os.name=="nt":
        import subprocess
        subprocess.run(["fsutil","sparse","setflag",str(large)],check=True,capture_output=True)
    with large.open("r+b") as handle:
        handle.truncate(5*1024**3)
    for profile in ("compact","balanced","fast","debug"):
        binary=directory/("test-"+profile+(".exe" if os.name=="nt" else ""))
        run([compiler,"build",source,"--stdlib",root/"stdlib","--profile",profile,"-o",binary],cwd=directory,isolated=True)
        assert run([binary],cwd=directory,isolated=True).strip()=="FILES R2 verified"
        print(profile+": FILES R2 verified")
    if os.name!="nt":
        (directory/"link").symlink_to("large.bin")
        source.write_text('import tripol.files\nassert files.is_special("link")\nassert not files.is_file("link") and files.size("link")==-1\nassert not files.delete("link")\nshow "link preserved"\n',encoding="utf-8")
        binary=directory/"links"
        run([compiler,"build",source,"--stdlib",root/"stdlib","-o",binary],cwd=directory,isolated=True)
        assert run([binary],cwd=directory,isolated=True).strip()=="link preserved"
        assert (directory/"link").is_symlink()
