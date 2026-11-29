package core
import ("testing";"fmt";"strings";"sort";"math")
func TestStatsR2Operations(t *testing.T) {
 source:=`import tripol.stats
import tripol.math
a=[1,2,3,4,5]
b=[2,4,6,8,10]
d=list([1.0,2.0,3.0,4.0,5.0])
w=list([1.0,1.0,1.0,1.0,1.0])
show stats.mean(a),stats.mean(d),stats.total(a),stats.total(d)
show stats.minimum(a),stats.maximum(d),stats.median(a),stats.mode(a)
show stats.range(a),stats.midrange(a),stats.weighted_mean(a,w),stats.trimmed_mean(a,0.2)
show math.approximately(stats.geometric_mean(a),2.605171084697352),math.approximately(stats.harmonic_mean(a),2.18978102189781),math.approximately(stats.rms(a),3.3166247903554)
s=stats.summary(a)
show s.count,s.mean,s.median,s.variance
show stats.variance(a),stats.sample_variance(a),stats.mean_absolute_deviation(a),stats.median_absolute_deviation(a)
show math.approximately(stats.deviation(a),1.4142135623730951),math.approximately(stats.sample_deviation(a),1.5811388300841898)
show math.approximately(stats.standard_error(a),0.7071067811865476),math.approximately(stats.coefficient_variation(a),0.4714045207910317)
show stats.skewness(a),stats.kurtosis(a),stats.z_score(a,3)
show stats.quantile(a,0.25),stats.percentile(a,75.0),stats.quartiles(a),stats.iqr(a)
show stats.frequency(a,2),stats.relative_frequency(a,2),stats.histogram(a,2)
show stats.outliers(a),stats.outliers(d)
show stats.covariance(a,b),stats.sample_covariance(a,b),stats.correlation(a,b),stats.spearman(a,b)
m=stats.linear_regression(a,b)
show m.predict(6),stats.predict(m,6),stats.slope(a,b),stats.intercept(a,b),stats.r_squared(a,b)
show stats.residuals(a,b)
show stats.moving_average(a,3),stats.weighted_moving_average(a,2)
show stats.exponential_average(a,0.5),stats.difference(a),stats.cumulative_mean(a)
show stats.growth_rate(b),stats.normalize(a)
show stats.z_scores(a)[2],stats.standardize(d)[2]
show stats.mae(a,b),stats.mse(a,b),math.approximately(stats.rmse(a,b),3.3166247903554),stats.mape(a,b)
actual=[1,1,0,0]
pred=[1,0,1,0]
show stats.accuracy(actual,pred),stats.precision(actual,pred),stats.recall(actual,pred),stats.f1_score(actual,pred)
acc=stats.accumulator()
acc.add(1);acc.add(2.0);acc.add(3)
show acc.count(),acc.mean(),acc.total(),acc.sample_variance(),acc.minimum(),acc.maximum()
show acc.reset(),acc.count()
`
 want:="3.000000 3.000000 15 15.000000\n1 5.000000 3.000000 1\n4.000000 3.000000 3.000000 3.000000\ntrue true true\n5 3.000000 3.000000 2.000000\n2.000000 2.500000 1.200000 1.000000\ntrue true\ntrue true\n0.000000 -1.300000 0.000000\n2.000000 4.000000 [2.000000, 3.000000, 4.000000] 2.000000\n1 0.200000 [2, 3]\n[] []\n4.000000 5.000000 1.000000 1.000000\n12.000000 12.000000 2.000000 0.000000 1.000000\n[0.000000, 0.000000, 0.000000, 0.000000, 0.000000]\n[2.000000, 3.000000, 4.000000] [1.666667, 2.666667, 3.666667, 4.666667]\n[1.000000, 1.500000, 2.250000, 3.125000, 4.062500] [1.000000, 1.000000, 1.000000, 1.000000] [1.000000, 1.500000, 2.000000, 2.500000, 3.000000]\n[100.000000, 50.000000, 33.333333, 25.000000] [0.000000, 0.250000, 0.500000, 0.750000, 1.000000]\n0.000000 0.000000\n3.000000 11.000000 true 100.000000\n0.500000 0.500000 0.500000 0.500000\n3 2.000000 6.000000 1.000000 1.000000 3.000000\ntrue 0\n"
 for _,p:=range []string{"nano","balanced","turbo","debug"}{t.Run(p,func(t *testing.T){got,bad:=hyperRun(t,source,p);if bad||got!=want{t.Fatalf("%q %v",got,bad)}})}
 if _,err:=CompileWeb(source);err!=nil{t.Fatal(err)}
}
func TestStatsR2Stability(t *testing.T) {
 runCase(t,`import tripol.stats
import tripol.math
a=list([1000000000001.0,1000000000002.0,1000000000003.0])
show stats.variance(a)>0.666666 and stats.variance(a)<0.666667
c=list([10000000000000000.0,1.0,-10000000000000000.0])
show stats.total(c)==1.0
x=[1,2,2,4];y=[4,2,2,1]
show math.approximately(stats.spearman(x,y),-1.0)
z=[1,1,2,3,100]
show stats.mode(z),stats.outliers(z)
a2=[9223372036854775807,9223372036854775807]
show stats.mean(a2)>0.0
acc=stats.accumulator()
acc.add(1000000000001.0);acc.add(1000000000002.0);acc.add(1000000000003.0)
show math.approximately(acc.variance(),stats.variance(a))
`,"true\ntrue\ntrue\n1 [100]\ntrue\ntrue\n",false)
}
func TestStatsR2Invalid(t *testing.T) {
 runCase(t,`import tripol.stats
a=[1,2,3];b=[1,1,1];c=[1,2];one=[1]
try {show stats.mean(ints(0))} catch code {show code}
try {show stats.sample_variance(one)} catch code {show code}
try {show stats.correlation(a,b)} catch code {show code}
try {show stats.linear_regression(b,a).predict(5)} catch code {show code}
try {show stats.mse(a,c)} catch code {show code}
try {show stats.quantile(a,1.1)} catch code {show code}
`,"12\n12\n12\n12\n12\n12\n",false)
}
func TestStatsR2BenchmarkMillion(t *testing.T) {
 source:=`import tripol.stats
import tripol.arrays
import tripol.time
a=arrays.range(1,1000001)
for run in range(7) {
 start=time.now_ns()
 avg=stats.mean(a)
 v=stats.variance(a)
 elapsed=time.elapsed_ns(start)
 assert avg==500000.5 and v>83333333332.0 and v<83333333334.0
 show elapsed
}
`
 got,bad:=hyperRun(t,source,"nano");if bad{t.Fatal(got)}
 var samples []int64
 for _,line:=range strings.Split(strings.TrimSpace(got),"\n"){var n int64;if _,err:=fmt.Sscan(line,&n);err!=nil||n<=0{t.Fatalf("%q %v",line,err)};samples=append(samples,n)}
 if len(samples)!=7{t.Fatal(got)}
 sort.Slice(samples,func(i,j int)bool{return samples[i]<samples[j]})
 t.Logf("STATS_R2_BENCH n=1000000 mean+variance samples=7 profile=nano median_ns=%d",samples[3])
}

func TestStatsR2FloatOverloads(t *testing.T) {
 source:=`import tripol.stats
import tripol.math
a=list([1.0,2.0,3.0,4.0,5.0])
b=list([2.0,4.0,6.0,8.0,10.0])
w=list([1.0,1.0,1.0,1.0,1.0])
show stats.mean(a),stats.total(a),stats.minimum(a),stats.maximum(a),stats.median(a),stats.mode(a)
show stats.range(a),stats.midrange(a),stats.weighted_mean(a,w),stats.trimmed_mean(a,0.2)
show math.approximately(stats.geometric_mean(a),2.605171084697352),math.approximately(stats.harmonic_mean(a),2.18978102189781),math.approximately(stats.rms(a),3.3166247903554)
s=stats.summary(a)
show s.count,s.mean,s.median,s.variance
show stats.variance(a),stats.sample_variance(a),stats.mean_absolute_deviation(a),stats.median_absolute_deviation(a)
show math.approximately(stats.deviation(a),1.4142135623730951),math.approximately(stats.sample_deviation(a),1.5811388300841898)
show math.approximately(stats.standard_error(a),0.7071067811865476),math.approximately(stats.coefficient_variation(a),0.4714045207910317)
show stats.skewness(a),stats.kurtosis(a),stats.z_score(a,3.0)
show stats.quantile(a,0.25),stats.percentile(a,75.0),stats.quartiles(a),stats.iqr(a)
show stats.frequency(a,2.0),stats.relative_frequency(a,2.0),stats.histogram(a,2)
show stats.outliers(a)
show stats.covariance(a,b),stats.sample_covariance(a,b),stats.correlation(a,b),stats.spearman(a,b)
m=stats.linear_regression(a,b)
show m.predict(6.0),stats.predict(m,6.0),stats.slope(a,b),stats.intercept(a,b),stats.r_squared(a,b)
show stats.residuals(a,b)
show stats.moving_average(a,3),stats.weighted_moving_average(a,2)
show stats.exponential_average(a,0.5),stats.difference(a),stats.cumulative_mean(a)
show stats.growth_rate(b),stats.normalize(a)
show stats.z_scores(a)[2],stats.standardize(a)[2]
show stats.mae(a,b),stats.mse(a,b),math.approximately(stats.rmse(a,b),3.3166247903554),stats.mape(a,b)
actual=list([true,true,false,false])
pred=list([true,false,true,false])
show stats.accuracy(actual,pred),stats.precision(actual,pred),stats.recall(actual,pred),stats.f1_score(actual,pred)
`
 runCase(t,source,"3.000000 15.000000 1.000000 5.000000 3.000000 1.000000\n4.000000 3.000000 3.000000 3.000000\ntrue true true\n5 3.000000 3.000000 2.000000\n2.000000 2.500000 1.200000 1.000000\ntrue true\ntrue true\n0.000000 -1.300000 0.000000\n2.000000 4.000000 [2.000000, 3.000000, 4.000000] 2.000000\n1 0.200000 [2, 3]\n[]\n4.000000 5.000000 1.000000 1.000000\n12.000000 12.000000 2.000000 0.000000 1.000000\n[0.000000, 0.000000, 0.000000, 0.000000, 0.000000]\n[2.000000, 3.000000, 4.000000] [1.666667, 2.666667, 3.666667, 4.666667]\n[1.000000, 1.500000, 2.250000, 3.125000, 4.062500] [1.000000, 1.000000, 1.000000, 1.000000] [1.000000, 1.500000, 2.000000, 2.500000, 3.000000]\n[100.000000, 50.000000, 33.333333, 25.000000] [0.000000, 0.250000, 0.500000, 0.750000, 1.000000]\n0.000000 0.000000\n3.000000 11.000000 true 100.000000\n0.500000 0.500000 0.500000 0.500000\n",false)
 if _,err:=CompileWeb(source);err!=nil{t.Fatal(err)}
}
func TestStatsR2IndependentReference(t *testing.T) {
 x:=[]float64{1.5,3.25,4.0,6.75,9.5,12.25}
 y:=[]float64{2.0,4.75,3.25,8.0,10.5,10.25}
 n:=float64(len(x));mx,my:=0.0,0.0
 for i:=range x{mx+=x[i];my+=y[i]};mx/=n;my/=n
 xx,yy,xy:=0.0,0.0,0.0
 for i:=range x{a,b:=x[i]-mx,y[i]-my;xx+=a*a;yy+=b*b;xy+=a*b}
 slope:=xy/xx;intercept:=my-slope*mx;corr:=xy/math.Sqrt(xx*yy)
 source:="import tripol.stats\nimport tripol.math\na=list([1.5,3.25,4.0,6.75,9.5,12.25])\nb=list([2.0,4.75,3.25,8.0,10.5,10.25])\n"
 for _,v:=range []struct{expr string;expected float64}{
 {"stats.mean(a)",mx},{"stats.variance(a)",xx/n},{"stats.sample_variance(a)",xx/(n-1)},{"stats.covariance(a,b)",xy/n},{"stats.correlation(a,b)",corr},{"stats.slope(a,b)",slope},{"stats.intercept(a,b)",intercept},{"stats.r_squared(a,b)",corr*corr},
 }{source+=fmt.Sprintf("show math.approximately(%s,%.16f,0.000000001)\n",v.expr,v.expected)}
 runCase(t,source,strings.Repeat("true\n",8),false)
}

func TestStatsR2Int64SmallDifferences(t *testing.T) {
 source:=`import tripol.stats
import tripol.math
a=[9007199254740992,9007199254740993,9007199254740994]
b=[9007199254740993,9007199254740994,9007199254740995]
show math.approximately(stats.variance(a),0.6666666666666666)
show stats.sample_variance(a),stats.range(a)
show stats.difference(a),stats.normalize(a),stats.histogram(a,2)
show stats.mae(a,b),stats.mse(a,b)
show math.approximately(stats.covariance(a,b),0.6666666666666666),math.approximately(stats.correlation(a,b),1.0),stats.slope(a,b)
c=[-9007199254740994,-9007199254740993,-9007199254740992]
show math.approximately(stats.variance(c),0.6666666666666666),stats.range(c)
d=[-9223372036854775807-1,9223372036854775807]
show stats.range(d)>18446744073709549568.0,stats.normalize(d),stats.histogram(d,2)
`
 want:="true\n1.000000 2.000000\n[1.000000, 1.000000] [0.000000, 0.500000, 1.000000] [1, 2]\n1.000000 1.000000\ntrue true 1.000000\ntrue 2.000000\ntrue [0.000000, 1.000000] [1, 1]\n"
 for _,p:=range []string{"nano","balanced","turbo","debug"}{t.Run(p,func(t *testing.T){got,bad:=hyperRun(t,source,p);if bad||got!=want{t.Fatalf("%q %v",got,bad)}})}
 if _,err:=CompileWeb(source);err!=nil{t.Fatal(err)}
}

func TestStatsR2TranslationInvariance(t *testing.T) {
 source:=`import tripol.stats
import tripol.math
a=[9007199254740992,9007199254740993,9007199254740994,9007199254740995,9007199254741092]
b=[0,1,2,3,100]
show math.approximately(stats.mean_absolute_deviation(a),stats.mean_absolute_deviation(b))
show math.approximately(stats.median_absolute_deviation(a),stats.median_absolute_deviation(b))
show stats.iqr(a),stats.outliers(a)
show math.approximately(stats.skewness(a),stats.skewness(b)),math.approximately(stats.kurtosis(a),stats.kurtosis(b))
show math.approximately(stats.z_score(a,9007199254740993),stats.z_score(b,1)),math.approximately(stats.z_scores(a)[1],stats.z_scores(b)[1])
x=[9007199254740992,9007199254740993]
y=[9007199254740993,9007199254740994]
show stats.growth_rate(x)[0]>0.0,stats.mape(x,y)>0.0
`
 want:="true\ntrue\n2.000000 [9007199254741092]\ntrue true\ntrue true\ntrue true\n"
 for _,p:=range []string{"nano","balanced","turbo","debug"}{t.Run(p,func(t *testing.T){got,bad:=hyperRun(t,source,p);if bad||got!=want{t.Fatalf("%q %v",got,bad)}})}
 if _,err:=CompileWeb(source);err!=nil{t.Fatal(err)}
}
