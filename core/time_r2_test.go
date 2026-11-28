package core

import "testing"

func TestTimeR2Conversions(t *testing.T) {
    runCase(t, `import tripol.time
show time.to_ms(2,unit:"min"),time.to_ms(1,"d"),time.to_ms(0)
show time.minutes(120000),time.hours(7200000),time.days(86400000)
show time.convert(1500,"s")
show time.format(3661000),time.format(3661000,style:"human")
show time.format(90000999)
try {show time.to_ms(-1)} catch code {show code}
try {show time.to_ms(9223372036854775807,"s")} catch code {show code}
try {show time.to_ms(1,"invalid")} catch code {show code}
try {show time.format(1,"invalid")} catch code {show code}
`, "120000 86400000 0\n2.000000 2.000000 1.000000\n1.500000\n01:01:01 1h 1m 1s\n25:00:00\n12\n12\n12\n12\n", false)
}

func TestTimeR2Timers(t *testing.T) {
    runCase(t, `import tripol.time
t=time.timer()
show t.running(),t.pause(),t.pause()
before=t.elapsed()
time.sleep(1,unit:"ms")
show before==t.elapsed(),t.resume(),t.resume()
show t.reset(),t.running()
c=time.countdown(0)
show c.remaining(),c.finished(),c.elapsed()
show c.reset(),c.finished()
show time.expired(time.deadline(0))
`, "true true false\ntrue true false\ntrue true\n0 true 0\ntrue true\ntrue\n", false)
    if _,err:=CompileWeb(`import tripol.time
t=time.timer()
t.pause()
show t.elapsed(),time.format(3661000)
c=time.countdown(0)
show c.finished()
`);err!=nil {t.Fatal(err)}
}
