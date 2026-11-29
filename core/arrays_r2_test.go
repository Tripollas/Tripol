package core
import ("testing";"fmt";"strings";"sort")

func TestArraysR2Operations(t *testing.T) {
 source:=`import tripol.arrays
a=[5,2,8,1,3]
c=[9,10]
d=[1,2,1]
e=[3,1,3,2,1]
expected=[0,0,0,4,9]
x=[1,2];y=[3,4]
show arrays.zeros(3),arrays.ones(3),arrays.range(5),arrays.range(5,-1,-2)
show arrays.repeat(a,2),arrays.repeat(7,3)
show arrays.concat(a,c),arrays.slice(a,1,4)
show arrays.from_list(arrays.to_list(a))
show arrays.index_of(a,8),arrays.last_index_of(d,1),arrays.find_all(d,1)
show arrays.first(a),arrays.last(a),arrays.min(a),arrays.max(a)
show arrays.binary_search(arrays.sorted(a),3),arrays.binary_search(arrays.sorted(a),7)
b=arrays.copy(a)
show arrays.fill(b,6),b
show arrays.fill_range(b,1,3,9),b
show arrays.reverse_in_place(b),b
show arrays.swap(b,0,4),b
show arrays.replace(b,9,4),arrays.replace_all(b,6,0),b
show arrays.rotate(a,2),arrays.rotate(a,-2),arrays.unique(e)
show arrays.sort(b),b,arrays.is_sorted(b),arrays.equal(b,expected)
show arrays.sorted(a),a
show arrays.add(x,y),arrays.subtract(x,y),arrays.multiply(x,y),arrays.dot(x,y)
show arrays.map(a,func(n) {return n*2})
show arrays.filter(a,func(n) {return n>=3})
show arrays.reduce(a,0,func(x,y) {return x+y})
show arrays.any(a,func(n) {return n==8}),arrays.all(a,func(n) {return n>0})
show arrays.take(a,2),arrays.drop(a,2)
show arrays.prefix_sum(a),arrays.cumulative_product(a),arrays.is_empty(arrays.zeros(0))
`
 want:= "[0, 0, 0] [1, 1, 1] [0, 1, 2, 3, 4] [5, 3, 1]\n[5, 2, 8, 1, 3, 5, 2, 8, 1, 3] [7, 7, 7]\n[5, 2, 8, 1, 3, 9, 10] [2, 8, 1]\n[5, 2, 8, 1, 3]\n2 2 [0, 2]\n5 3 1 8\n2 -1\n5 [6, 6, 6, 6, 6]\n2 [6, 9, 9, 6, 6]\n5 [6, 6, 9, 9, 6]\ntrue [6, 6, 9, 9, 6]\ntrue 3 [0, 0, 4, 9, 0]\n[1, 3, 5, 2, 8] [8, 1, 3, 5, 2] [3, 1, 2]\n5 [0, 0, 0, 4, 9] true true\n[1, 2, 3, 5, 8] [5, 2, 8, 1, 3]\n[4, 6] [-2, -2] [3, 8] 11\n[10, 4, 16, 2, 6]\n[5, 8, 3]\n19\ntrue true\n[5, 2] [8, 1, 3]\n[5, 7, 15, 16, 19] [5, 10, 80, 80, 240] true\n"
 for _,p:=range []string{"nano","balanced","turbo","debug"}{t.Run(p,func(t *testing.T){got,bad:=hyperRun(t,source,p);if bad||got!=want{t.Fatalf("%q %v",got,bad)}})}
 if _,err:=CompileWeb(source);err!=nil {t.Fatal(err)}
}
func TestArraysR2LargeSort(t *testing.T) {
 runCase(t,`import tripol.arrays
a=ints(4096)
for i in range(len(a)) {a[i]=((4095-i)*113)%101}
b=arrays.sorted(a)
show arrays.is_sorted(b),arrays.total(a)==arrays.total(b),arrays.min(b),arrays.max(b)
u=arrays.unique(b)
show len(u),arrays.is_sorted(u),arrays.binary_search(b,0)==0
`,"true true 0 100\n101 true true\n",false)
}
func TestArraysR2Invalid(t *testing.T) {
 runCase(t,`import tripol.arrays
a=arrays.ones(3)
b=arrays.ones(2)
try {show arrays.range(1,4,0)} catch code {show code}
try {show arrays.fill_range(a,2,4,8)} catch code {show code}
try {show arrays.first(arrays.zeros(0))} catch code {show code}
try {show arrays.dot(a,b)} catch code {show code}
show a
`,"12\n12\n12\n12\n[1, 1, 1]\n",false)
 mustReject(t,func(){compile("import tripol.arrays\nconst a=[1,2,3]\narrays.fill(a,0)","linux")})
}
func TestArraysR2BenchmarkMillion(t *testing.T) {
 // Native million-element correctness workload.
 runCase(t,`import tripol.arrays
a=arrays.make(1000000,7)
b=arrays.copy(a)
show arrays.equal(a,b),arrays.total(b),arrays.fill(b,3),arrays.total(b),arrays.index_of(b,3)
`,"true 7000000 1000000 3000000 0\n",false)
}

func TestArraysR2BenchmarkBulkFill(t *testing.T) {
 source:=`import tripol.arrays
import tripol.time
n=1000000
a=arrays.zeros(n)
b=arrays.zeros(n)
arrays.fill(a,1)
arrays.fill(b,1)
for run in range(7) {
 scalar=0;bulk=0;start=0
 value=run+2
 if run%2==0 {
  start=time.now_ns()
  for i in range(n) {a[i]=value}
  scalar=time.elapsed_ns(start)
  start=time.now_ns()
  arrays.fill(b,value)
  bulk=time.elapsed_ns(start)
 } else {
  start=time.now_ns()
  arrays.fill(b,value)
  bulk=time.elapsed_ns(start)
  start=time.now_ns()
  for i in range(n) {a[i]=value}
  scalar=time.elapsed_ns(start)
 }
 assert arrays.equal(a,b) and arrays.total(b)==n*value
 show scalar,bulk
}
`
 // Match the two paths on warmed buffers; timing is advisory, never a pass threshold.
 got,bad:=hyperRun(t,source,"nano")
 if bad {t.Fatal(got)}
 lines:=strings.Split(strings.TrimSpace(got),"\n")
 if len(lines)!=7 {t.Fatal(got)}
 scalar:=[]int64{};bulk:=[]int64{}
 for _,line:=range lines{
  var a,b int64
  if _,err:=fmt.Sscan(line,&a,&b);err!=nil||a<0||b<0{t.Fatalf("%q %v",line,err)}
  scalar=append(scalar,a);bulk=append(bulk,b)
 }
 sort.Slice(scalar,func(i,j int)bool{return scalar[i]<scalar[j]})
 sort.Slice(bulk,func(i,j int)bool{return bulk[i]<bulk[j]})
 t.Logf("ARRAYS_R2_BENCH n=1000000 samples=7 profile=nano scalar_median_ns=%d bulk_median_ns=%d",scalar[3],bulk[3])
}
func TestArraysR2RangeAndCallbacks(t *testing.T) {
 runCase(t,`import tripol.arrays
show arrays.range(9223372036854775806,9223372036854775807,2)
show arrays.range(-9223372036854775807,-9223372036854775807-1,-2)
a=arrays.range(1,6)
threshold=3
show arrays.filter(a,func(n) {return n>=threshold})
show arrays.any(arrays.zeros(0),func(n) {return true}),arrays.all(arrays.zeros(0),func(n) {return false})
show arrays.reduce(arrays.zeros(0),17,func(a,b) {return a+b})
`,"[9223372036854775806]\n[-9223372036854775807]\n[3, 4, 5]\nfalse true\n17\n",false)
}
