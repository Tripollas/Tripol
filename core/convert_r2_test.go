package core
import ("testing";"fmt";"math";"strconv";"strings")
func TestConvertR2(t *testing.T) {
 source:=`import tripol.convert
import tripol.math
show convert.to_int("  +150 "),convert.to_int(-3.9),convert.to_int(true)
show convert.try_int("9223372036854775808").has(),convert.try_int("-9223372036854775808").unwrap()
show convert.try_int(9223372036854775808.0).has(),convert.try_int(-9223372036854775808.0).unwrap()
show convert.to_float("3.14"),convert.to_float(" +001.25e2 "),convert.to_float(".5"),convert.to_float("1.")
show convert.try_float("1e999").has(),convert.try_float("NaN").has(),convert.try_float(".").has(),convert.try_float("1e").has()
show convert.to_string(2026),convert.to_string(0.5),convert.to_string(true)
show convert.to_bool(" YES "),convert.to_bool(0),convert.try_bool("maybe").has()
show convert.type_of(42),convert.type_of(1.0),convert.type_of("a"),convert.type_of(true)
show convert.to_binary(255),convert.to_hex(255),convert.to_octal(255),convert.from_hex("ff")
show convert.to_base(-9223372036854775807-1,16),convert.from_base("-8000000000000000",16)
show convert.from_base(convert.to_base(9223372036854775807,36),36)==9223372036854775807
show convert.length(5,"km","m"),convert.temperature(30,"C","F"),convert.storage(5,"GiB","MiB"),convert.speed(100,"km/h","m/s")
show math.approximately(convert.mass(1,"lb","kg"),0.45359237),math.approximately(convert.volume(1,"gal","L"),3.785411784)
show convert.duration(2,"h","s"),math.approximately(convert.angle(180,"deg","rad"),math.pi())
`
 want:="150 -3 1\nfalse -9223372036854775808\nfalse -9223372036854775808\n3.140000 125.000000 0.500000 1.000000\nfalse false false false\n2026 0.5 true\ntrue false false\nint float string bool\n11111111 FF 377 255\n-8000000000000000 -9223372036854775808\ntrue\n5000.000000 86.000000 5120.000000 27.777778\ntrue true\n7200.000000 true\n"
 for _,p:=range []string{"nano","balanced","turbo","debug"} {t.Run(p,func(t *testing.T){got,bad:=hyperRun(t,source,p);if bad||got!=want{t.Fatalf("%q %v",got,bad)}})}
 if _,err:=CompileWeb(source);err!=nil{t.Fatal(err)}
}
func TestConvertR2BaseGrid(t *testing.T) {
 var src strings.Builder;src.WriteString("import tripol.convert\n")
 count:=0
 for _,v:=range []int64{math.MinInt64,-123456789,-1,0,1,255,123456789,math.MaxInt64}{for _,b:=range []int{2,3,8,10,16,36}{
  s:=strings.ToUpper(strconv.FormatInt(v,b));lit:=fmt.Sprint(v);if v==math.MinInt64{lit="(-9223372036854775807-1)"}
  fmt.Fprintf(&src,"show convert.to_base(%s,%d)==%q,convert.from_base(%q,%d)==%s\n",lit,b,s,s,b,lit);count++
 }}
 runCase(t,src.String(),strings.Repeat("true true\n",count),false)
}
func TestConvertR2FloatGrid(t *testing.T) {
 var src strings.Builder;src.WriteString("import tripol.convert\n")
 count:=0
 for _,raw:=range []string{"0","-0","0.1","1.2345678901234567","2.2250738585072014e-308","4.9406564584124654e-324","1.7976931348623157e308","9007199254740993","1e-400","-1e-400"}{
  v,e:=strconv.ParseFloat(raw,64);if e!=nil{t.Fatal(e)}
  // Compare exact expansion to Go's shortest decimal re-parsed by TRIPOL;
  // Go bitwise oracle separately validates encoded exact value via native output.
  exact:=strconv.FormatFloat(v,'f',-1,64)
  fmt.Fprintf(&src,"show convert.to_string(convert.to_float(%q))==convert.to_string(convert.to_float(%q))\n",raw,exact);count++
 }
 runCase(t,src.String(),strings.Repeat("true\n",count),false)
}
func TestConvertR2Invalid(t *testing.T) {
 runCase(t,`import tripol.convert
try {show convert.from_base("2",2)} catch code {show code}
try {show convert.from_base("8000000000000000",16)} catch code {show code}
try {show convert.to_int("x")} catch code {show code}
try {show convert.to_float("1e999")} catch code {show code}
try {show convert.storage(1,"gb","MB")} catch code {show code}
`,"12\n12\n12\n12\n12\n",false)
}
