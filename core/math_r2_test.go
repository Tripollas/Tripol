package core
import ("testing";"fmt";"math";"strings")

func TestMathR2(t *testing.T) {
 source := `import tripol.math
show math.round(-2.5)==-3.0,math.floor(-2.1)==-3.0,math.ceil(-2.1)==-2.0,math.trunc(-2.9)==-2.0,math.sign(-2)==-1,math.mod(-7,3)==2,math.fraction(-2.5)==-0.5
show math.approximately(math.sin(math.pi()/6.0),0.5),math.approximately(math.cos(math.pi()/3.0),0.5),math.approximately(math.tan(math.pi()/4.0),1.0),math.approximately(math.asin(0.5),math.pi()/6.0),math.approximately(math.acos(0.5),math.pi()/3.0),math.approximately(math.atan2(1.0,-1.0),3.0*math.pi()/4.0)
show math.approximately(math.ln(math.e()),1.0),math.approximately(math.log2(1024.0),10.0),math.approximately(math.log10(1000.0),3.0),math.approximately(math.exp(1.0),math.e()),math.approximately(math.pow(2.0,0.5),sqrt(2.0)),math.approximately(math.pow(-2.0,3),-8.0),math.pow(2,10)==1024,math.approximately(math.cbrt(-27.0),-3.0)
show math.factorial(20)==2432902008176640000,math.fibonacci(92)==7540113804746346429,math.lcm(12,18)==36,math.is_prime(97),not math.is_prime(91),math.next_prime(97)==101,math.combinations(67,3)==47905,math.permutations(5,3)==60
show math.lerp(0.0,100.0,0.5)==50.0,math.inverse_lerp(0.0,100.0,25.0)==0.25,math.smoothstep(0.5)==0.5,math.smootherstep(0.5)==0.5,math.remap(5.0,0.0,10.0,0.0,100.0)==50.0,math.distance(0.0,0.0,3.0,4.0)==5.0,math.distance3d(0.0,0.0,0.0,0.0,3.0,4.0)==5.0,math.wrap(-1.0,0.0,10.0)==9.0,math.move_toward(0.0,10.0,3.0)==3.0
show math.is_nan(math.nan()),not math.is_finite(math.infinity()),math.is_finite(1.0),math.absolute(-2.5)==2.5,math.clamp(2.5,0.0,2.0)==2.0,math.minimum(2.5,1.5)==1.5,math.maximum(2.5,1.5)==2.5,math.approximately(math.sinh(1.0),1.1752011936438014),math.approximately(math.cosh(1.0),1.5430806348152437),math.approximately(math.tanh(1.0),0.7615941559557649)
d=math.divisors(12)
show d
`
 want := "true true true true true true true\ntrue true true true true true\ntrue true true true true true true true\ntrue true true true true true true true\ntrue true true true true true true true true\ntrue true true true true true true true true true\n[1, 2, 3, 4, 6, 12]\n"
 for _,profile:=range []string{"nano","balanced","turbo","debug"} {
  t.Run(profile,func(t *testing.T){got,bad:=hyperRun(t,source,profile);if bad||got!=want{t.Fatalf("%q %v",got,bad)}})
 }
 if _,err:=CompileWeb(source);err!=nil {t.Fatal(err)}
}
func TestMathR2DomainErrors(t *testing.T) {
 runCase(t,`import tripol.math
try {show math.ln(0.0)} catch code {show code}
try {show math.asin(2.0)} catch code {show code}
try {show math.factorial(21)} catch code {show code}
try {show math.mod(3,0)} catch code {show code}
try {show math.nth_root(-4.0,2)} catch code {show code}
`,"12\n12\n12\n12\n12\n",false)
}

func TestMathR2PrecisionGrid(t *testing.T) {
 var code strings.Builder
 code.WriteString("import tripol.math\n")
 check:=func(fn string,x,w,tol float64){
  // Fixed decimal literals are accepted by the language, including tiny values.
  arg:=fmt.Sprintf("%.17f",x)
  expected:=fmt.Sprintf("%.17f",w)
  tolerance:=fmt.Sprintf("%.17f",tol)
  fmt.Fprintf(&code,"show math.approximately(math.%s(%s),%s,%s)\n",fn,arg,expected,tolerance)
 }
 count:=0
 for _,x:=range []float64{-1000000,-1000,-31,-math.Pi,-2,-1,-0.5,0,0.5,1,2,math.Pi,31,1000,1000000}{
  check("sin",x,math.Sin(x),0.000000001);check("cos",x,math.Cos(x),0.000000001);check("atan",x,math.Atan(x),0.000000001);count+=3
 }
 for _,x:=range []float64{0.000001,0.1,0.5,1,2,10,1000,1000000}{
  check("ln",x,math.Log(x),0.000000001);count++
 }
 for _,x:=range []float64{-20,-5,-1,0,1,5,20}{
  check("exp",x,math.Exp(x),math.Max(0.000000001,math.Exp(x)*0.00000000001));count++
 }
 runCase(t,code.String(),strings.Repeat("true\n",count),false)
}
