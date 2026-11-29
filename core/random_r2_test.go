package core
import ("testing";"fmt";"math/bits";"strings")

func randomOracle(seed uint64,n int)[]uint64 {
 var s [4]uint64
 x:=seed
 for i:=range s{x+=0x9e3779b97f4a7c15;z:=x;z=(z^(z>>30))*0xbf58476d1ce4e5b9;z=(z^(z>>27))*0x94d049bb133111eb;s[i]=z^(z>>31)}
 out:=make([]uint64,n)
 for i:=range out{out[i]=(bits.RotateLeft64(s[0]+s[3],23)+s[0])>>1;t:=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=bits.RotateLeft64(s[3],45)}
 return out
}
func TestRandomR2Oracle(t *testing.T) {
 var code strings.Builder
 code.WriteString("import tripol.random\nrandom.seed(42)\ng=random.generator(42)\n")
 want:=""
 // Width 2^62: cutoff zero, exact top-63-bit reference modulo.
 for _,v:=range randomOracle(42,32){code.WriteString("show random.int(0,4611686018427387903),g.int(0,4611686018427387903)\n");want+=fmt.Sprintf("%d %d\n",v%(1<<62),v%(1<<62))}
 code.WriteString("random.reset()\ng.reset()\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\n")
 v:=randomOracle(42,1)[0]%(1<<62);want+=fmt.Sprintf("%d %d\n",v,v)
 for _,p:=range []string{"nano","balanced","turbo","debug"}{t.Run(p,func(t *testing.T){got,bad:=hyperRun(t,code.String(),p);if bad||got!=want{t.Fatalf("%q %v",got,bad)}})}
 if _,err:=CompileWeb(code.String());err!=nil{t.Fatal(err)}
}
func TestRandomR2Operations(t *testing.T) {
 source:=`import tripol.random
import tripol.math
random.seed(2026)
show random.next(1)==48271,random.bounded(1,10)==0,random.unit(1)>0.0
show random.int(5,5)==5,random.float(2.0,2.0)==2.0,random.chance(0)==false,random.chance(100)
show random.bernoulli(0.0)==false,random.bernoulli(1.0),random.binomial(10,1.0)==10,random.poisson(0.0)==0
items=list(["a","b","c"])
weights=list([0.0,1.0,0.0])
show random.weighted_choice(items,weights)=="b",random.choice(list([7]))==7
s=random.sample(items,3)
show len(s)==3,s.contains("a"),s.contains("b"),s.contains("c"),len(items)==3
p=random.permutation(10)
p.sort()
show p
show len(random.string(8,"x"))==8,random.string(3,"x")=="xxx",len(random.hex(12))==12
show random.dice(1)==1,len(random.point2d(0.0,1.0))==2,len(random.point3d(0.0,1.0))==3
d=random.direction3d()
show math.approximately(d[0]*d[0]+d[1]*d[1]+d[2]*d[2],1.0)
show random.exponential(2.0)>=0.0,random.triangular(0.0,1.0,0.5)>=0.0,math.is_finite(random.normal())
a=random.generator(99)
b=random.generator(99)
show a.int(0,100)==b.int(0,100),a.bool()==b.bool(),a.unit()==b.unit()
`
 want:="true true true\ntrue true true true\ntrue true true true\ntrue true\ntrue true true true true\n[0, 1, 2, 3, 4, 5, 6, 7, 8, 9]\ntrue true true\ntrue true true\ntrue\ntrue true true\ntrue true true\n"
 runCase(t,source,want,false)
 if _,err:=CompileWeb(source);err!=nil{t.Fatal(err)}
}
func TestRandomR2Distribution(t *testing.T) {
 runCase(t,`import tripol.random
random.seed(42)
counts=ints(6)
total=0.0
squares=0.0
for i in range(12000) {v=random.dice();counts[v-1]+=1}
for i in range(4000) {v=random.normal();total+=v;squares+=v*v}
ok=true
for n in counts {if n<1700 or n>2300 {ok=false}}
show ok,total/4000.0>-0.08,total/4000.0<0.08,squares/4000.0>0.85,squares/4000.0<1.15
`,"true true true true true\n",false)
}

func TestRandomR2IndependentAndAutomatic(t *testing.T) {
 source:=`import tripol.random
import tripol.math
v=random.int(-100,100)
show v>=-100 and v<=100
random.seed(0)
g=random.generator(-17)
h=random.generator(-17)
show g.int(0,100)==h.int(0,100)
random.int(0,100)
show g.int(0,100)==h.int(0,100)
g.seed(0)
a=g.int(0,100)
g.reset()
show a==g.int(0,100)
random.seed(0)
g.seed(0)
show random.int(-100,100)==g.int(-100,100)
`
 runCase(t,source,"true\ntrue\ntrue\ntrue\ntrue\n",false)
}
func TestRandomR2InvalidParameters(t *testing.T) {
 runCase(t,`import tripol.random
try {show random.int(5,1)} catch code {show code}
try {show random.chance(101)} catch code {show code}
try {show random.poisson(31.0)} catch code {show code}
try {show random.choice(string_list())} catch code {show code}
try {show random.weighted_choice(list([0.0]))} catch code {show code}
try {show random.string(3,"é")} catch code {show code}
`,"12\n12\n12\n12\n12\n12\n",false)
}
