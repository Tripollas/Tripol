package core

import (
	"strings"
	"testing"
)

func TestCooperativeAsyncBlocksAndFunctions(t *testing.T) {
	runCase(t, `async func plus(n:int)->int {
    show "plus"
    n+2
}
func data()->int {return 40}
task=async {
    result=data()
    extra=plus(0)
    result+await extra
}
waiting=async {show "waiting";7}
show "scheduled",task.ready()
answer=await task
show answer,waiting.ready(),await waiting
show task.await()
`, "scheduled false\nwaiting\nplus\n42 true 7\n42\n", false)
}

func TestCooperativeTaskCancellationTimeoutAndErrors(t *testing.T) {
	runCase(t, `show task_limit(2)
first=async {show "unexpected";1}
second=async {throw 131;2}
try {third=async {3}} catch code {show code}
show first.cancel(),first.ready()
try {show await first} catch code {show code}
try {show await second} catch code {show code}
late=async {show "unexpected deadline";4}
show late.timeout(1)
started=monotonic_ms()
while monotonic_ms()-started<20 {sleep_ms(1)}
try {show await late} catch code {show code}
try {scratch {never=async {5}}} catch code {show code}
show task_step()
`, "true\n124\ntrue true\n125\n131\ntrue\n126\n123\nfalse\n", false)
}

func TestMutableAggregateClosuresRetainArenaObjects(t *testing.T) {
	const source = `struct Counter {value:int}
func make(state:Counter, history:list)->func(int)->int {
    return func (step:int) {
        state.value=state.value+step
        history.add(state.value)
        state.value
    }
}
counter=Counter(1)
history=list()
inc=make(counter,history)
show inc(2),inc(3),counter.value,history[0],history[1]
`
	runCase(t, source, "3 6 6 3 6\n", false)
	if _, err := CompileWeb(source); err != nil {
		t.Fatal(err)
	}
	runCase(t, source+`try {scratch {show inc(1)}} catch code {show code}
show counter.value
`, "3 6 6 3 6\n123\n6\n", false)
}

func TestNativeTaskUnavailableOnWeb(t *testing.T) {
	_, err := CompileWeb(`job=async {4};show await job`)
	if err == nil || !strings.Contains(err.Error(), "requires a native target") {
		t.Fatal(err)
	}
}
