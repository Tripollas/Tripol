"""Validate scheduling, typed results, errors and scratch boundaries."""

from bootstrap import invoke, native_build, run


def verify_tasks(stage, directory, extension, target, library):
    source = directory / "native-tasks.tri"
    image = directory / ("native-tasks" + extension)
    source.write_text('''import tripol.thread
import tripol.memory

struct Box {value:int}
async func increase(value:int,by=2)->int {value+=by;value}
async func twice(value:int) {value*2}
func promise(box:Box)->task[int] {
    return async {box.value+=1;box.value}
}
box=Box(40)
assert task_limit(8)
first=promise(box)
second=async {value=await first;value+1}
assert not first.ready() and not second.ready()
ordered=await list([second,first])
assert ordered[0]==42 and ordered[1]==41 and box.value==41
assert first.await()==41 and first.ready() and not first.cancel()
assert (await increase(13))==15 and (await increase(by:3,value:12))==15
assert (await twice(21))==42

async_error=async {throw 173;return 0}
try {show await async_error;assert false} catch caught {assert caught==173}
void_job=async {box.value+=1}
await void_job
assert box.value==42

dead=async {box.value+=100;box.value}
assert dead.cancel() and dead.ready() and not dead.cancel()
try {show await dead;assert false} catch caught {assert caught==125}
assert task_step()

expired=async {box.value+=100;box.value}
assert expired.timeout(1)
thread.sleep(20)
try {show expired.await();assert false} catch caught {assert caught==126}
assert box.value==42 and not task_step()

assert task_limit(1)
only=async {box.value}
before_full=memory.used()
repeat 1000 {
    try {other=async {box.value};assert false} catch caught {assert caught==124}
}
assert only.await()==42 and memory.used()==before_full

assert task_limit(4)
kept=async {Box(55)}
retained=await kept
for i in range(5000) {
    job=async {i+1}
    assert (await job)==i+1
}
assert kept.ready() and (await kept).value==55
retained.value=56
assert (await kept).value==56
try {show await dead;assert false} catch caught {assert caught==125}
try {show await expired;assert false} catch caught {assert caught==126}

async func sequence(count:int)->int {
    total=0
    for i in range(count) {
        a=await twice(i)
        if i==1 {total+=await increase(a)} else {total+=a}
    }
    return total
}
assert (await sequence(3))==8

func submit()->task[int] {return async {72}}
try {scratch {attempt=submit();assert false}} catch caught {assert caught==123}
assert not task_step()

func fresh(n:int)->task[int] {return async {n+1}}
func forward(n:int)->task[int] {return fresh(n)}
func borrow(job:task[int])->task[int] {return job}
func terminal(n:int)->int {
    private=fresh(n)
    return await private
}
assert (await forward(20))==21 and terminal(21)==22
assert (await borrow(first))==41 and first.ready() and (await first)==41
survivor=await async {Box(91)}
try {show await async {throw 191;return 0};assert false} catch caught {assert caught==191}
assert (await forward(30))==31 and survivor.value==91

async func descend(n:int)->int {
    if n==0 {return 0}
    return 1+await descend(n-1)
}
assert task_limit(64)
try {show await descend(40);assert false} catch caught {assert caught==127}
assert not task_step() and (await descend(4))==4

broken=async {throw 193;return 0}
sibling=async {box.value+=100;return 9}
unrelated=async {29}
try {show list([broken,sibling,sibling]).join();assert false} catch caught {assert caught==193}
assert sibling.ready() and box.value==42 and not unrelated.ready()
try {show await sibling;assert false} catch caught {assert caught==125}
assert (await unrelated)==29 and not task_step()
x=async {1}
y=async {2}
ordered_group=list([y,x]).join()
assert ordered_group[0]==2 and ordered_group[1]==1

struct Active {job:task[int]?=null}
owner=Active()
active=async {
    child=async {assert owner.job.unwrap().request_cancel();1}
    assert task_step()
    assert child.ready()
    task_checkpoint()
    box.value+=100
    0
}
owner.job=some(active)
try {show await active;assert false} catch caught {assert caught==125}
assert box.value==42 and not task_step() and not active.request_cancel()

next_owner=Active()
waiting=async {
    child=async {assert next_owner.job.unwrap().request_cancel();1}
    result=await child
    box.value+=100
    result
}
next_owner.job=some(waiting)
try {show await waiting;assert false} catch caught {assert caught==125}
assert box.value==42 and not task_step()
show "native tasks verified"
''', encoding="utf-8")
    native_build(stage, source, image, target, library)
    assert run([image], cwd=directory, isolated=True).strip() == "native tasks verified"

    tests = []
    for count in (40_000, 100_000, 1_000_000):
        stress = directory / f"native-task-stress-{count}.tri"
        stress_image = directory / f"native-task-stress-{count}{extension}"
        iterations = count // 2
        expected = iterations * (iterations - 1) // 2 + 2 * iterations
        stress.write_text(f'''import tripol.memory
assert task_limit(4)
total=0
start=memory.used()
for i in range({iterations}) {{
    first=async {{i+1}}
    second=async {{value=await first;value+1}}
    total+=await second
}}
assert total=={expected} and not task_step()
show memory.used()-start
''', encoding="utf-8")
        native_build(stage, stress, stress_image, target, library)
        growth = int(run([stress_image], cwd=directory, isolated=True).strip())
        assert growth <= count * 16 + 256, (count, growth)
        tests.append({"completed_tasks": count, "arena_growth_bytes": growth})
    isolated = directory / "native-task-exclusive.tri"
    isolated_image = directory / ("native-task-exclusive" + extension)
    isolated.write_text('''import tripol.memory
func make(n:int)->task[int] {return async {n+1}}
func forward(n:int)->task[int] {return make(n)}
assert (await forward(0))==1
before=memory.used()
total=0
for i in range(1000000) {total+=await forward(i)}
assert total==500000500000 and not task_step()
show memory.used()-before
''', encoding="utf-8")
    native_build(stage, isolated, isolated_image, target, library)
    assert run([isolated_image], cwd=directory, isolated=True).strip() == "0"
    invalid = {
        "scratch-task-create": ("scratch {job=async {1}}", "Create a local task after leaving scratch"),
        "scratch-task-await": ("job=async {1}\nscratch {show await job}", "Await a local task after leaving scratch"),
        "scratch-group-join": ("job=async {1}\nscratch {show list([job]).join()}", "Join local tasks after leaving scratch"),
    }
    for name, (program, diagnostic) in invalid.items():
        invalid_source = directory / (name + ".tri")
        invalid_source.write_text(program + "\n", encoding="utf-8")
        result = invoke([stage], f"check\n{invalid_source}\n{library}\n", cwd=directory, isolated=True)
        assert result.returncode == 101 and diagnostic in result.stdout, (name, result)
    return {"ordered_join": True, "nested_wait": True, "error_and_cancellation_paths": 5,
            "reusable_jobs_preserve_handles": True, "full_queue_rejections_without_allocation": 1000,
            "conditional_and_loop_awaits": True, "structured_group": True,
            "active_cancellation": True, "exclusive_awaits": 1_000_000,
            "exclusive_arena_growth_bytes": 0, "static_scratch_diagnostics": len(invalid), "stress_workloads": tests}
