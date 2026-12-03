"""Exercise region promotion and reclamation in native self executables."""

from bootstrap import invoke, native_build, run


def verify_scratch(stage, directory, extension, target, library):
    source = directory / "scratch-lifetimes.tri"
    image = directory / ("scratch-lifetimes" + extension)
    source.write_text('''import tripol.memory

struct Holder {
    message:string
    data:ints
    callback:func(int)->int
    saved:int?=null
}

func identity(n:int)->int {return n}
func write(target:Holder,message:string,data:ints)->int {
    target.message=message
    target.data=data
    target.saved=some(29)
    return 1
}
func through_list(callback:func(int)->int,values:list[func(int)->int])->int {
    values.add(callback)
    return 1
}

holder=Holder("initial",ints(1),&identity)
alias=holder
let callbacks:list[func(int)->int]=list(0)
numbers=list(0)
words=string_list(["initial"])
indexed={"key":"initial"}
saved="start"
try {
    scratch {
        older="outer "+text(17)
        scratch {
            data=ints(4)
            data[3]=42
            assert write(alias,older,data)==1
            action=func(n:int)->int {return n+data[3]}
            alias.callback=action
            assert through_list(action,callbacks)==1
            words.set(0,"set "+text(42))
            words[0]=words[0]+"!"
            indexed["key"]="key "+text(42)
            saved="saved "+text(42)
            numbers.add(7)
            assert action(1)==43
            throw 173
        }
    }
} catch caught {assert caught==173}

peak=memory.used()
repeat 40 {
    scratch {
        filler=ints(160000)
        filler[3]=99
        borrowed=callbacks.get(0)
        assert borrowed(2)==44
    }
}
assert memory.used()==peak,"Temporary allocations were retained"
assert holder.message=="outer 17" and holder.data[3]==42
callback=holder.callback
assert callback(2)==44 and holder.saved.unwrap()==29
callback=callbacks[0]
assert callback(3)==45 and numbers[0]==7
assert words[0]=="set 42!" and indexed["key"]=="key 42" and saved=="saved 42"

scratch {
    before=memory.used()
    local="start"
    scratch {local=text(80)}
    assert local=="80" and memory.used()>before
}
assert memory.used()==peak,"An inner capture outlived its destination scope"
// The same arena addresses hold strings of different lengths after a rewind.
repeat 128 {
    try {
        scratch {
            temporary=text(1234567)
            assert len(temporary)==7 and byte_at(temporary,6)==55
            throw 181
        }
    } catch caught {assert caught==181}
    scratch {
        temporary=text(8)
        assert len(temporary)==1 and byte_at(temporary,0)==56
        try {show byte_at(temporary,1);assert false} catch caught {assert caught==11}
        try {show byte_at(temporary,-1);assert false} catch caught {assert caught==11}
    }
}
assert memory.used()==peak
assert len("")==0 and len("é🚀")==6
assert byte_at("é🚀",5)==128
show "scratch lifetimes verified"
''', encoding="utf-8")
    native_build(stage, source, image, target, library)
    assert run([image], cwd=directory, isolated=True).strip() == "scratch lifetimes verified"

    failures = {
        "scratch-return": ("func bad()->string {scratch {return text(1)};return \"\"}\nshow bad()\n",
                           "Return after leaving scratch"),
        "scratch-capture": ("n=1\ncallback=func()->int {n=2;return n}\nassert callback()==2\n",
                            "Cannot rebind a captured value"),
        "scratch-loop": ("while true {scratch {break}}\n", "Loop control cannot leave"),
    }
    for name, (program, diagnostic) in failures.items():
        invalid = directory / (name + ".tri")
        invalid.write_text(program, encoding="utf-8")
        outcome = invoke([stage], f"check\n{invalid}\n{library}\n", cwd=directory, isolated=True)
        assert outcome.returncode == 101 and diagnostic in outcome.stdout, (name, outcome.stdout)
    return {"promotion_and_reclamation": True, "text_length_rewind_cases": 128, "rejected_control_or_capture_escapes": len(failures)}
