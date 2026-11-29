'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),cp=require('node:child_process'),os=require('node:os'),path=require('node:path');
require('./wasm_exec.js');const host=require('./host-r3.js');
(async()=>{
 const go=new Go();const {instance}=await WebAssembly.instantiate(fs.readFileSync(path.join(__dirname,'tripol-compiler.wasm')),go.importObject);go.run(instance);
 const cases=[
 ["import tripol.stats\nimport tripol.math\na=[9007199254740992,9007199254740993,9007199254740994,9007199254740995,9007199254741092]\nb=[0,1,2,3,100]\nshow math.approximately(stats.mean_absolute_deviation(a),stats.mean_absolute_deviation(b))\nshow math.approximately(stats.median_absolute_deviation(a),stats.median_absolute_deviation(b))\nshow stats.iqr(a),stats.outliers(a)\nshow math.approximately(stats.skewness(a),stats.skewness(b)),math.approximately(stats.kurtosis(a),stats.kurtosis(b))\nshow math.approximately(stats.z_score(a,9007199254740993),stats.z_score(b,1)),math.approximately(stats.z_scores(a)[1],stats.z_scores(b)[1])\nx=[9007199254740992,9007199254740993]\ny=[9007199254740993,9007199254740994]\nshow stats.growth_rate(x)[0]>0.0,stats.mape(x,y)>0.0\n","true\ntrue\n2.000000 [9007199254741092]\ntrue true\ntrue true\ntrue true\n"],
 ["import tripol.stats\nimport tripol.math\na=[9007199254740992,9007199254740993,9007199254740994]\nb=[9007199254740993,9007199254740994,9007199254740995]\nshow math.approximately(stats.variance(a),0.6666666666666666)\nshow stats.sample_variance(a),stats.range(a)\nshow stats.difference(a),stats.normalize(a),stats.histogram(a,2)\nshow stats.mae(a,b),stats.mse(a,b)\nshow math.approximately(stats.covariance(a,b),0.6666666666666666),math.approximately(stats.correlation(a,b),1.0),stats.slope(a,b)\nc=[-9007199254740994,-9007199254740993,-9007199254740992]\nshow math.approximately(stats.variance(c),0.6666666666666666),stats.range(c)\nd=[-9223372036854775807-1,9223372036854775807]\nshow stats.range(d)>18446744073709549568.0,stats.normalize(d),stats.histogram(d,2)\n","true\n1.000000 2.000000\n[1.000000, 1.000000] [0.000000, 0.500000, 1.000000] [1, 2]\n1.000000 1.000000\ntrue true 1.000000\ntrue 2.000000\ntrue [0.000000, 1.000000] [1, 1]\n"],
 ["import tripol.stats\nimport tripol.math\na=list([1.0,2.0,3.0,4.0,5.0])\nb=list([2.0,4.0,6.0,8.0,10.0])\nw=list([1.0,1.0,1.0,1.0,1.0])\nshow stats.mean(a),stats.total(a),stats.minimum(a),stats.maximum(a),stats.median(a),stats.mode(a)\nshow stats.range(a),stats.midrange(a),stats.weighted_mean(a,w),stats.trimmed_mean(a,0.2)\nshow math.approximately(stats.geometric_mean(a),2.605171084697352),math.approximately(stats.harmonic_mean(a),2.18978102189781),math.approximately(stats.rms(a),3.3166247903554)\ns=stats.summary(a)\nshow s.count,s.mean,s.median,s.variance\nshow stats.variance(a),stats.sample_variance(a),stats.mean_absolute_deviation(a),stats.median_absolute_deviation(a)\nshow math.approximately(stats.deviation(a),1.4142135623730951),math.approximately(stats.sample_deviation(a),1.5811388300841898)\nshow math.approximately(stats.standard_error(a),0.7071067811865476),math.approximately(stats.coefficient_variation(a),0.4714045207910317)\nshow stats.skewness(a),stats.kurtosis(a),stats.z_score(a,3.0)\nshow stats.quantile(a,0.25),stats.percentile(a,75.0),stats.quartiles(a),stats.iqr(a)\nshow stats.frequency(a,2.0),stats.relative_frequency(a,2.0),stats.histogram(a,2)\nshow stats.outliers(a)\nshow stats.covariance(a,b),stats.sample_covariance(a,b),stats.correlation(a,b),stats.spearman(a,b)\nm=stats.linear_regression(a,b)\nshow m.predict(6.0),stats.predict(m,6.0),stats.slope(a,b),stats.intercept(a,b),stats.r_squared(a,b)\nshow stats.residuals(a,b)\nshow stats.moving_average(a,3),stats.weighted_moving_average(a,2)\nshow stats.exponential_average(a,0.5),stats.difference(a),stats.cumulative_mean(a)\nshow stats.growth_rate(b),stats.normalize(a)\nshow stats.z_scores(a)[2],stats.standardize(a)[2]\nshow stats.mae(a,b),stats.mse(a,b),math.approximately(stats.rmse(a,b),3.3166247903554),stats.mape(a,b)\nactual=list([true,true,false,false])\npred=list([true,false,true,false])\nshow stats.accuracy(actual,pred),stats.precision(actual,pred),stats.recall(actual,pred),stats.f1_score(actual,pred)\n","3.000000 15.000000 1.000000 5.000000 3.000000 1.000000\n4.000000 3.000000 3.000000 3.000000\ntrue true true\n5 3.000000 3.000000 2.000000\n2.000000 2.500000 1.200000 1.000000\ntrue true\ntrue true\n0.000000 -1.300000 0.000000\n2.000000 4.000000 [2.000000, 3.000000, 4.000000] 2.000000\n1 0.200000 [2, 3]\n[]\n4.000000 5.000000 1.000000 1.000000\n12.000000 12.000000 2.000000 0.000000 1.000000\n[0.000000, 0.000000, 0.000000, 0.000000, 0.000000]\n[2.000000, 3.000000, 4.000000] [1.666667, 2.666667, 3.666667, 4.666667]\n[1.000000, 1.500000, 2.250000, 3.125000, 4.062500] [1.000000, 1.000000, 1.000000, 1.000000] [1.000000, 1.500000, 2.000000, 2.500000, 3.000000]\n[100.000000, 50.000000, 33.333333, 25.000000] [0.000000, 0.250000, 0.500000, 0.750000, 1.000000]\n0.000000 0.000000\n3.000000 11.000000 true 100.000000\n0.500000 0.500000 0.500000 0.500000\n"],
 ["import tripol.stats\nimport tripol.math\na=[1,2,3,4,5]\nb=[2,4,6,8,10]\nd=list([1.0,2.0,3.0,4.0,5.0])\nw=list([1.0,1.0,1.0,1.0,1.0])\nshow stats.mean(a),stats.mean(d),stats.total(a),stats.total(d)\nshow stats.minimum(a),stats.maximum(d),stats.median(a),stats.mode(a)\nshow stats.range(a),stats.midrange(a),stats.weighted_mean(a,w),stats.trimmed_mean(a,0.2)\nshow math.approximately(stats.geometric_mean(a),2.605171084697352),math.approximately(stats.harmonic_mean(a),2.18978102189781),math.approximately(stats.rms(a),3.3166247903554)\ns=stats.summary(a)\nshow s.count,s.mean,s.median,s.variance\nshow stats.variance(a),stats.sample_variance(a),stats.mean_absolute_deviation(a),stats.median_absolute_deviation(a)\nshow math.approximately(stats.deviation(a),1.4142135623730951),math.approximately(stats.sample_deviation(a),1.5811388300841898)\nshow math.approximately(stats.standard_error(a),0.7071067811865476),math.approximately(stats.coefficient_variation(a),0.4714045207910317)\nshow stats.skewness(a),stats.kurtosis(a),stats.z_score(a,3)\nshow stats.quantile(a,0.25),stats.percentile(a,75.0),stats.quartiles(a),stats.iqr(a)\nshow stats.frequency(a,2),stats.relative_frequency(a,2),stats.histogram(a,2)\nshow stats.outliers(a),stats.outliers(d)\nshow stats.covariance(a,b),stats.sample_covariance(a,b),stats.correlation(a,b),stats.spearman(a,b)\nm=stats.linear_regression(a,b)\nshow m.predict(6),stats.predict(m,6),stats.slope(a,b),stats.intercept(a,b),stats.r_squared(a,b)\nshow stats.residuals(a,b)\nshow stats.moving_average(a,3),stats.weighted_moving_average(a,2)\nshow stats.exponential_average(a,0.5),stats.difference(a),stats.cumulative_mean(a)\nshow stats.growth_rate(b),stats.normalize(a)\nshow stats.z_scores(a)[2],stats.standardize(d)[2]\nshow stats.mae(a,b),stats.mse(a,b),math.approximately(stats.rmse(a,b),3.3166247903554),stats.mape(a,b)\nactual=[1,1,0,0]\npred=[1,0,1,0]\nshow stats.accuracy(actual,pred),stats.precision(actual,pred),stats.recall(actual,pred),stats.f1_score(actual,pred)\nacc=stats.accumulator()\nacc.add(1);acc.add(2.0);acc.add(3)\nshow acc.count(),acc.mean(),acc.total(),acc.sample_variance(),acc.minimum(),acc.maximum()\nshow acc.reset(),acc.count()\n","3.000000 3.000000 15 15.000000\n1 5.000000 3.000000 1\n4.000000 3.000000 3.000000 3.000000\ntrue true true\n5 3.000000 3.000000 2.000000\n2.000000 2.500000 1.200000 1.000000\ntrue true\ntrue true\n0.000000 -1.300000 0.000000\n2.000000 4.000000 [2.000000, 3.000000, 4.000000] 2.000000\n1 0.200000 [2, 3]\n[] []\n4.000000 5.000000 1.000000 1.000000\n12.000000 12.000000 2.000000 0.000000 1.000000\n[0.000000, 0.000000, 0.000000, 0.000000, 0.000000]\n[2.000000, 3.000000, 4.000000] [1.666667, 2.666667, 3.666667, 4.666667]\n[1.000000, 1.500000, 2.250000, 3.125000, 4.062500] [1.000000, 1.000000, 1.000000, 1.000000] [1.000000, 1.500000, 2.000000, 2.500000, 3.000000]\n[100.000000, 50.000000, 33.333333, 25.000000] [0.000000, 0.250000, 0.500000, 0.750000, 1.000000]\n0.000000 0.000000\n3.000000 11.000000 true 100.000000\n0.500000 0.500000 0.500000 0.500000\n3 2.000000 6.000000 1.000000 1.000000 3.000000\ntrue 0\n"],
 ["import tripol.convert\nimport tripol.math\nshow convert.to_int(\"  +150 \"),convert.to_int(-3.9),convert.to_int(true)\nshow convert.try_int(\"9223372036854775808\").has(),convert.try_int(\"-9223372036854775808\").unwrap()\nshow convert.try_int(9223372036854775808.0).has(),convert.try_int(-9223372036854775808.0).unwrap()\nshow convert.to_float(\"3.14\"),convert.to_float(\" +001.25e2 \"),convert.to_float(\".5\"),convert.to_float(\"1.\")\nshow convert.try_float(\"1e999\").has(),convert.try_float(\"NaN\").has(),convert.try_float(\".\").has(),convert.try_float(\"1e\").has()\nshow convert.to_string(2026),convert.to_string(0.5),convert.to_string(true)\nshow convert.to_bool(\" YES \"),convert.to_bool(0),convert.try_bool(\"maybe\").has()\nshow convert.type_of(42),convert.type_of(1.0),convert.type_of(\"a\"),convert.type_of(true)\nshow convert.to_binary(255),convert.to_hex(255),convert.to_octal(255),convert.from_hex(\"ff\")\nshow convert.to_base(-9223372036854775807-1,16),convert.from_base(\"-8000000000000000\",16)\nshow convert.from_base(convert.to_base(9223372036854775807,36),36)==9223372036854775807\nshow convert.length(5,\"km\",\"m\"),convert.temperature(30,\"C\",\"F\"),convert.storage(5,\"GiB\",\"MiB\"),convert.speed(100,\"km/h\",\"m/s\")\nshow math.approximately(convert.mass(1,\"lb\",\"kg\"),0.45359237),math.approximately(convert.volume(1,\"gal\",\"L\"),3.785411784)\nshow convert.duration(2,\"h\",\"s\"),math.approximately(convert.angle(180,\"deg\",\"rad\"),math.pi())\n","150 -3 1\nfalse -9223372036854775808\nfalse -9223372036854775808\n3.140000 125.000000 0.500000 1.000000\nfalse false false false\n2026 0.5 true\ntrue false false\nint float string bool\n11111111 FF 377 255\n-8000000000000000 -9223372036854775808\ntrue\n5000.000000 86.000000 5120.000000 27.777778\ntrue true\n7200.000000 true\n"],
 ["import tripol.arrays\na=[5,2,8,1,3]\nc=[9,10]\nd=[1,2,1]\ne=[3,1,3,2,1]\nexpected=[0,0,0,4,9]\nx=[1,2];y=[3,4]\nshow arrays.zeros(3),arrays.ones(3),arrays.range(5),arrays.range(5,-1,-2)\nshow arrays.repeat(a,2),arrays.repeat(7,3)\nshow arrays.concat(a,c),arrays.slice(a,1,4)\nshow arrays.from_list(arrays.to_list(a))\nshow arrays.index_of(a,8),arrays.last_index_of(d,1),arrays.find_all(d,1)\nshow arrays.first(a),arrays.last(a),arrays.min(a),arrays.max(a)\nshow arrays.binary_search(arrays.sorted(a),3),arrays.binary_search(arrays.sorted(a),7)\nb=arrays.copy(a)\nshow arrays.fill(b,6),b\nshow arrays.fill_range(b,1,3,9),b\nshow arrays.reverse_in_place(b),b\nshow arrays.swap(b,0,4),b\nshow arrays.replace(b,9,4),arrays.replace_all(b,6,0),b\nshow arrays.rotate(a,2),arrays.rotate(a,-2),arrays.unique(e)\nshow arrays.sort(b),b,arrays.is_sorted(b),arrays.equal(b,expected)\nshow arrays.sorted(a),a\nshow arrays.add(x,y),arrays.subtract(x,y),arrays.multiply(x,y),arrays.dot(x,y)\nshow arrays.map(a,func(n) {return n*2})\nshow arrays.filter(a,func(n) {return n>=3})\nshow arrays.reduce(a,0,func(x,y) {return x+y})\nshow arrays.any(a,func(n) {return n==8}),arrays.all(a,func(n) {return n>0})\nshow arrays.take(a,2),arrays.drop(a,2)\nshow arrays.prefix_sum(a),arrays.cumulative_product(a),arrays.is_empty(arrays.zeros(0))\n","[0, 0, 0] [1, 1, 1] [0, 1, 2, 3, 4] [5, 3, 1]\n[5, 2, 8, 1, 3, 5, 2, 8, 1, 3] [7, 7, 7]\n[5, 2, 8, 1, 3, 9, 10] [2, 8, 1]\n[5, 2, 8, 1, 3]\n2 2 [0, 2]\n5 3 1 8\n2 -1\n5 [6, 6, 6, 6, 6]\n2 [6, 9, 9, 6, 6]\n5 [6, 6, 9, 9, 6]\ntrue [6, 6, 9, 9, 6]\ntrue 3 [0, 0, 4, 9, 0]\n[1, 3, 5, 2, 8] [8, 1, 3, 5, 2] [3, 1, 2]\n5 [0, 0, 0, 4, 9] true true\n[1, 2, 3, 5, 8] [5, 2, 8, 1, 3]\n[4, 6] [-2, -2] [3, 8] 11\n[10, 4, 16, 2, 6]\n[5, 8, 3]\n19\ntrue true\n[5, 2] [8, 1, 3]\n[5, 7, 15, 16, 19] [5, 10, 80, 80, 240] true\n"],
 ["import tripol.random\nrandom.seed(42)\ng=random.generator(42)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nrandom.seed(0)\ng=random.generator(0)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nrandom.seed(-17)\ng=random.generator(-17)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\nshow random.int(0,4611686018427387903),g.int(0,4611686018427387903)\n","2898953286566229071 2898953286566229071\n2940605065665682376 2940605065665682376\n4463135939565352646 4463135939565352646\n1855148451452164828 1855148451452164828\n2707101102914024761 2707101102914024761\n812564932106678078 812564932106678078\n1156172208872954539 1156172208872954539\n969583453390267811 969583453390267811\n2993678451015520751 2993678451015520751\n3525535238832810627 3525535238832810627\n3316883296986414590 3316883296986414590\n105658420775825165 105658420775825165\n4568060102189592437 4568060102189592437\n189680855486580429 189680855486580429\n3295025670322290999 3295025670322290999\n3186756276980147372 3186756276980147372\n508671092514909647 508671092514909647\n1443144664496535230 1443144664496535230\n42119098863753931 42119098863753931\n3757266556807531523 3757266556807531523\n806488588875104223 806488588875104223\n2725002405029626317 2725002405029626317\n910175230747507165 910175230747507165\n1332288127931104769 1332288127931104769\n"],
 [`import tripol.random
random.seed(42)
g=random.generator(42)
show random.int(1,100)==g.int(1,100)
show random.unit()==g.unit()
random.reset()
g.reset()
show random.int(1,100)==g.int(1,100)
show random.choice(list(["x"]))`,'true\ntrue\ntrue\nx\n'],
 [`import tripol.math
show math.approximately(math.sin(math.pi()/6.0),0.5),math.approximately(math.exp(1.0),math.e())
show math.pow(2,10),math.factorial(5),math.fibonacci(20)
show math.is_nan(math.nan()),not math.is_finite(math.infinity())
show math.lerp(0.0,100.0,0.5),math.floor(-2.1)
d=math.divisors(12)
show d`,'true true\n1024 120 6765\ntrue true\n50.000000 -3.000000\n[1, 2, 3, 4, 6, 12]\n'],
 ['import tripol.text\nmessage="  hola mundo  "\nshow message.trim().upper()\nshow "aé😀".length()\nparts="a,b".split(",")\nshow text.join(parts,"-")','HOLA MUNDO\n3\na-b\n'],
 [`struct Context {username:string}
struct Handler {reply:func(Context)->string}
func greet(ctx:Context)->string {return "Hola, "+ctx.username}
func alternate(ctx:Context)->string {return "Bienvenido, "+ctx.username}
func dispatch(h:Handler,ctx:Context)->string {reply=h.reply;return reply(ctx)}
ctx=Context("Ada")
h=Handler(&greet)
show dispatch(h,ctx)
h.reply=&alternate
show dispatch(h,ctx)`, 'Hola, Ada\nBienvenido, Ada\n'],
 [`struct Counter {value:int=0}
func Counter.add(self:Counter,step=1)->int {self.value+=step;return self.value}
c=Counter()
alias=c
show alias.add(),c.add(2),Counter(6).add()`, '1 3 7\n'],
 [`import tripol.discord
a=discord.bot()
b=discord.bot()
a.prefix("!")
a.command("hola","¡Hola!")
b.command("hola","Otra respuesta")
show a.preview("!hola"),b.preview("hola"),a.preview("hola")==""`, '¡Hola! Otra respuesta true\n'],
 ['show input(),input_int()','Ada 42\n','Ada\n42'],
 ['import tripol.process\nshow process.platform()','web\n'],
 ['import tripol.collections\nitems=[1,2]\nvalues=collections.append(items,3)\nshow values\nshow items','[1, 2, 3]\n[1, 2]\n'],
 ['import tripol.arrays\nitems=[1,2,3]\nshow arrays.total(items)','6\n'],
 ['import tripol.collections\na=[1,2]\nb=[3,4]\nshow collections.concat(a,b),collections.equal(a,a)','[1, 2, 3, 4] true\n'],
 ['import tripol.files\nfiles.write("demo.txt","hello")\nfiles.append("demo.txt","!")\nshow files.read("demo.txt")','hello!\n'],
 ['import tripol.io\na=ints(2)\na[0]=255\nio.write("demo.bin",a)\nshow io.read("demo.bin")','[255, 0]\n'],
 ['import tripol.atomic\na=ints(1)\nshow atomic.add(a,0,4),atomic.compare_exchange(a,0,4,9),atomic.load(a,0)','4 true 9\n'],
 ['import tripol.system\nshow system.platform(),system.architecture(),system.is_linux(),system.is_windows()','web wasm32 false false\n'],
 ['import tripol.memory\na=ints(2)\nshow memory.capacity()==6291456, memory.used()>=16, memory.available()==memory.capacity()-memory.used()','true true true\n'],
 ['import tripol.audio\na=audio.square_wave(440,1)\nshow len(audio.wav_mono(a))','88\n'],
 ['import tripol.datetime\nshow datetime.leap(2024),datetime.leap(1900),datetime.days_in_month(2024,2)','true false 29\n'],
 ['import tripol.text\nshow text.size("é😀"),text.index_of("éabc","a"),text.part("é",0,2),text.to_int("-42")','6 2 é -42\n'],
 ["import tripol.json\nshow json.quote(\"é😀\"),json.valid(\"{\\\"a\\\":1}\")","\"é😀\" true\n"],
 ['import tripol.arrays\nvalues = arrays.make(4, 7)\nshow arrays.total(values)\ncopy = ints(4)\nassert arrays.copy_into(copy, values)\nshow copy','28\n[7, 7, 7, 7]\n'],
 ['import tripol.arrays\na=arrays.make(3,9)\nb=arrays.copy(a)\nb[0]=3\nshow arrays.contains(a,9),a[0],b[0]','true 9 3\n'],
 ['import tripol.collections\na=ints(2)\na[0]=5\na[1]=6\nshow collections.append(a,7)','[5, 6, 7]\n'],
 ['struct Player {name:string="Alex";score:int=0}\np=Player()\np.score=100\nshow f"{p.name}: {p.score}"','Alex: 100\n'],
 ['p={"name":"Alex","health":100}\np["health"]-=20\nshow p["name"],p["health"],len(p)','Alex 80 2\n'],
 ['show "Hello, TRIPOL!"','Hello, TRIPOL!\n'],
 ['show 42','42\n'],
 ['show true and not false','true\n'],
 ['show 1.25+2.5','3.750000\n'],
 ['show float(9)/2.0','4.500000\n'],
 ['show 1.5<2.0, 2.0==2.0','true true\n'],
 ['name="TRIPOL"\nshow f"Hello {name}: {2+3}"','Hello TRIPOL: 5\n'],
 ['name="TRIPOL"\nshow "Hello "+name','Hello TRIPOL\n'],
 ['show len("á")','2\n'],
 ['a=[1,2,3]\na[1]+=4\nshow a[1],len(a),sum(a)','6 3 10\n'],
 ['a=ints(3)\nfor i in range(3) {a[i]=i*2}\nshow a[2]','4\n'],
 ['a=[1,2,3]\nfor i,v in a {show i,v}','0 1\n1 2\n2 3\n'],
 ['a=list([1,2,3])\na.add(4)\nshow a.get(3),len(a)','4 4\n'],
 ['a=list(["a","b"])\na.add("c")\nshow a[2]','c\n'],
 ['func greet(name="Guest")->string {return name}\nshow greet()','Guest\n'],
 ['name=input("Name: ")\nshow name','Name: \nAda\n','Ada'],
 ['n=0\nwhile n<3 {n+=1}\nshow n','3\n'],
 ['for i in range(5) {if i==2 {continue}; if i==4 {break}; show i}','0\n1\n3\n'],
 ['func twice(n) => n*2\nshow twice(21)','42\n'],
 ['import tripol.math\nshow math.square(7)','49\n']
 ];
 function execute(src,input){const r=tripolCompileWeb(src);if(!r.ok)throw Error(r.error);return host.execute(r.wasm,{input}).output}
 const smokeRows=[];
 function check(name,fn){try{fn();smokeRows.push({name,status:'pass'})}catch(e){smokeRows.push({name,status:'fail',diagnostic:String(e.message||e)});console.error('FAIL',name,String(e.message||e))}}
 for(const [s,w,i] of cases)check(s,()=>assert.equal(execute(s,i),w,s));
 check('integer overflow',()=>assert.throws(()=>execute('show 9223372036854775807 + 1'),/overflow/i));
 check('array bounds',()=>assert.throws(()=>execute('a=ints(1)\nshow a[1]'),/bounds/i));
 check('Discord embed JSON',()=>{
  const source=`import tripol.discord
e=discord.embed()
e.title("¡Hola!")
e.color("#00A0ff")
e.field("Perfil","Básico",true)
show e.payload()`;
  assert.deepEqual(JSON.parse(execute(source)),{
   embeds:[{title:'¡Hola!',color:0x00a0ff,fields:[{name:'Perfil',value:'Básico',inline:true}]}],
   allowed_mentions:{parse:[]},
  });
 });
 check('Unicode JSON string equality',()=>{
  const source='import tripol.json\nshow json.string_equals(' +
   JSON.stringify('"!caf\\u00E9\\/\\uD83D\\uDE00"') + ', "!café/😀")';
  assert.equal(execute(source),'true\n');
 });
 check('Discord transport requires native execution',()=>{
  for(const source of ['b=discord.bot()\nb.start()','e=discord.embed()\ne.title("hello")\ne.send("123")','show discord.token()']){
   const result=tripolCompileWeb('import tripol.discord\n'+source);
   assert.equal(result.ok,false,source);
  }
 });
 check('unknown identifier',()=>assert.equal(tripolCompileWeb('show missing').ok,false));
 check('virtual file isolation',()=>assert.throws(()=>execute('import tripol.files\nshow files.read("demo.txt")'),/not found/i));
 check('virtual path traversal',()=>assert.throws(()=>execute('import tripol.files\nfiles.write("../escape.txt","x")'),/relative virtual/i));
 check('binary value range',()=>assert.throws(()=>execute('import tripol.io\na=ints(1)\na[0]=256\nio.write("bad.bin",a)'),/invalid binary/i));
 check('graphics framebuffer',()=>{const r=tripolCompileWeb("import tripol.game\nimport tripol.canvas\n\ngame.window(\"Preview\", 2, 2)\np = canvas.create(2, 2)\ncanvas.clear(p, 16711680)\ncanvas.pixel(p, 2, 2, 1, 1, 255)\nshow game.present(p, 2, 2)\ngame.close()");assert.equal(r.ok,true,r.error);const result=host.execute(r.wasm);assert.equal(result.output,'true\n');assert.equal(result.frames.length,1);assert.deepEqual([...result.frames[0].rgba],[255,0,0,255,255,0,0,255,255,0,0,255,0,0,255,255]);});
 check('graphics triangles',()=>{const r=tripolCompileWeb("import tripol.game\n\ngame.window(\"Triangle\", 32, 32)\nv = ints(9)\nv[0] = -800\nv[1] = -800\nv[2] = 16711680\nv[3] = 800\nv[4] = -800\nv[5] = 65280\nv[6] = 0\nv[7] = 800\nv[8] = 255\nshow game.gl_frame(v)\ngame.close()");assert.equal(r.ok,true,r.error);const result=host.execute(r.wasm);assert.equal(result.output,'true\n');assert.equal(result.frames[0].kind,'triangles');assert.deepEqual([...result.frames[0].vertices],[-800,-800,16711680,800,-800,65280,0,800,255]);});
 check('live input explicitly unsupported',()=>assert.equal(tripolCompileWeb('import tripol.events\nshow events.pressed(events.space())').ok,false));
 const smokeFailures=smokeRows.filter(r=>r.status==='fail');
 fs.writeFileSync(path.join(__dirname,'smoke-report.json'),JSON.stringify({total:smokeRows.length,passed:smokeRows.length-smokeFailures.length,failed:smokeFailures.length,rows:smokeRows},null,2));
 console.log('SMOKE',smokeRows.length-smokeFailures.length+'/'+smokeRows.length);
 // Native oracle: compare stdout from native x86-64 with actual WASM.
 // Report every disagreement (including unsupported examples), never substitute
 // the educational interpreter's result for the native compiler.
 const exampleFile=process.argv[2],native=process.argv[3];
 if(exampleFile&&native){
  const examples=require(path.resolve(exampleFile));const dir=fs.mkdtempSync(path.join(os.tmpdir(),'tripol-parity-'));let rows=[];
  try{for(const [name,es,source,want,input] of examples){
   const file=path.join(dir,'main.tri'),bin=path.join(dir,'program');fs.writeFileSync(file,source);
   const build=cp.spawnSync(native,['build',file,'--target','linux','-o',bin],{encoding:'utf8',timeout:10000});
   if(build.status!==0){rows.push({name,status:'native-rejected',detail:String(build.stderr||build.error||'').slice(0,500)});continue}
   const actual=cp.spawnSync(bin,[],{encoding:'utf8',input:(input||'')+'\n',timeout:2000});
   if(actual.status!==0){rows.push({name,status:'native-runtime-error',detail:String(actual.stderr||actual.error||'').slice(0,500)});continue}
   try{const wasm=execute(source,input);rows.push({name,status:wasm===actual.stdout?'match':'mismatch',native:actual.stdout,wasm})}catch(e){rows.push({name,status:'wasm-rejected',detail:e.message})}
  }}finally{fs.rmSync(dir,{recursive:true,force:true})}
  const counts={};for(const r of rows)counts[r.status]=(counts[r.status]||0)+1;
  fs.writeFileSync(path.join(__dirname,'parity-report.json'),JSON.stringify({total:rows.length,counts,rows},null,2));console.log('PARITY',counts);check('100 Playground examples',()=>assert.equal(rows.length,100));check('native/WASM parity',()=>assert.equal(counts.match,100,'Native/WebAssembly parity must be 100/100 before publishing'))

  // Library probes cover the candidate modules, not every function. Keep the
  // full report even when a module has partial/unsupported browser operations.
  const probes={"math":"show math.square(7)","arrays":"a=arrays.make(4,7)\nshow arrays.total(a)","collections":"a=ints(2)\na[0]=7\nshow collections.append(a,9)","datetime":"show datetime.leap(2024),datetime.leap(1900),datetime.days_in_month(2024,2)","bits":"show bits.set(0,5),bits.count(31)","bitset":"a=bitset.create(100)\nshow bitset.add(a,65),bitset.contains(a,65),bitset.count(a)","binary":"show binary.u16_le(513)","buffer":"b=buffer.create(1)\nb=buffer.push(b,10)\nb=buffer.push(b,20)\nshow buffer.values(b)","checksum":"show checksum.adler32(\"abc\")","colors":"show colors.rgb(255,0,0),colors.invert(0)","compression":"a=ints(3)\na[0]=7\na[1]=7\na[2]=7\nshow compression.rle_decode(compression.rle_encode(a))","console":"show console.line(\"hello\")","convert":"show convert.celsius_to_fahrenheit(20.0)","dictionary":"d=dictionary.create(2)\nshow dictionary.set(d,\"key\",42),dictionary.get(d,\"key\")","encoding":"show encoding.hex_text(\"é\")","geometry":"show geometry.distance(0.0,0.0,3.0,4.0)","json":"show json.quote(\"é😀\"),json.valid(\"{\\\"a\\\":1}\")","matrix":"show matrix.identity(2)","path":"show path.basename(\"a/b.txt\"),path.extension(\"a/b.txt\")","physics":"show physics.integrate(1.0,2.0,3.0)","random":"show random.next(1)","search":"a=ints(2)\na[1]=7\nshow search.linear(a,7)","sequences":"show sequences.fibonacci(8)","simd":"a=ints(2)\nb=ints(2)\nshow simd.equal(a,b)","sort":"a=ints(3)\na[0]=9\na[1]=2\na[2]=1\nshow sort.ascending(a)","stats":"a=ints(2)\na[0]=2\na[1]=4\nshow stats.mean(a),stats.variance(a)","text":"show text.size(\"é😀\"),text.index_of(\"éabc\",\"a\"),text.part(\"é\",0,2),text.to_int(\"-42\")","validate":"show validate.integer(\"-12\"),validate.ascii(\"é\")","vector":"show vector.length2(3.0,4.0)","stack":"s=stack.create(2)\nshow stack.push(s,7),stack.pop(s)","queue":"q=queue.create(2)\nshow queue.push(q,9),queue.pop(q)","animation":"show animation.smoothstep(0.5)","camera":"show camera.screen(12,2,3)","particles":"p=particles.create(2)\nshow particles.burst(p,1,2),particles.step(p)","canvas":"p=canvas.create(3,2)\nshow canvas.clear(p,0),canvas.rectangle(p,3,2,1,0,2,1,255)\nshow p","sprite":"p=sprite.solid(2,2,255)\nshow sprite.rotate90(p,2,2)","testing":"show testing.equal_int(4,4)","errors":"show errors.int_or(\"42\",0),errors.int_or(\"bad\",9)","network":"show network.ipv4(127,0,0,1)","http":"show http.status(\"HTTP/1.0 200 OK\"),http.body(\"HTTP/1.0 200 OK\\r\\n\\r\\nhello\")","image":"p=ints(2)\np[0]=1\np[1]=2\nshow image.flip_x(p,2,1)","time":"show time.seconds(2500),time.now_ms()>=0","profiler":"s=profiler.start()\nshow profiler.elapsed(s)>=0","heap":"h=heap.create(4)\nheap.push(h,8)\nheap.push(h,2)\nshow heap.pop(h)","utf8":"show utf8.count(\"é😀\"),utf8.scalar_at(\"é😀\",2)","csv":"show csv.fields(\"a,b,c\"),csv.escape(\"é\")","stream":"c=stream.create()\na=ints(2)\na[0]=1\na[1]=2\nshow stream.read_u16(c,a)","regex":"show regex.matches(\"a*b\",\"aaab\")","cli":"show cli.integer(\"--n=7\",\"n\",0)","crypto":"show crypto.sha256_text(\"abc\")"};
  probes.discord='b=discord.bot()\nb.command("hola","¡Hola!")\nshow b.preview("hola")\ne=discord.embed()\ne.title("¡Hola!")\nshow e.payload()';
  const libDir=fs.mkdtempSync(path.join(os.tmpdir(),'tripol-library-'));const libRows=[];
  try{for(const [name,body] of Object.entries(probes)){
   const source='import tripol.'+name+'\n'+body,file=path.join(libDir,'main.tri'),bin=path.join(libDir,'program');fs.writeFileSync(file,source);
   const build=cp.spawnSync(native,['build',file,'--target','linux','-o',bin],{encoding:'utf8',timeout:10000});
   if(build.status!==0){libRows.push({name,status:'native-rejected',detail:String(build.stderr||build.stdout||build.error||'').slice(0,500)});continue}
   const actual=cp.spawnSync(bin,[],{encoding:'utf8',timeout:2000});
   if(actual.status!==0){libRows.push({name,status:'native-runtime-error',detail:String(actual.stderr||actual.error||'').slice(0,500)});continue}
   try{const wasm=execute(source);libRows.push({name,status:wasm===actual.stdout?'match':'mismatch',native:actual.stdout,wasm})}catch(e){libRows.push({name,status:'wasm-rejected',detail:e.message})}
  }}finally{fs.rmSync(libDir,{recursive:true,force:true})}
  const libraryCounts={};for(const r of libRows)libraryCounts[r.status]=(libraryCounts[r.status]||0)+1;
  fs.writeFileSync(path.join(__dirname,'library-parity-report.json'),JSON.stringify({total:libRows.length,counts:libraryCounts,rows:libRows},null,2));console.log('LIBRARY PARITY',libraryCounts);

 }
 const failed=smokeRows.filter(r=>r.status==='fail');fs.writeFileSync(path.join(__dirname,'smoke-report.json'),JSON.stringify({total:smokeRows.length,passed:smokeRows.length-failed.length,failed:failed.length,rows:smokeRows},null,2));
 process.exit(failed.length?1:0)
})().catch(e=>{console.error(e);process.exit(1)});
