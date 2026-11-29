package core

// normalizeCompilerArgs keeps historical command and profile spellings working.
// Only the CLI surface changes; internal profile IDs and cache keys are stable.
func normalizeCompilerArgs(args []string) []string {
 if len(args)==0 { return args }
 out:=append([]string(nil),args...)
 switch out[0] {
 case "self":
  out[0]="genesis"
 case "bench":
  if len(out)>1 && out[1]=="--compare" { out=append([]string{"arena"},out[2:]...) }
 case "pkg":
  if len(out)>1 {
   switch out[1] {
   case "add","remove","verify": out=out[1:]
   case "list": out=append([]string{"packages"},out[2:]...)
   }
  }
 }
 switch out[0] {
 case "build","run","check","bench","bench-build","arena","compile-report":
  for i:=1;i+1<len(out);i++ {
   if out[i]!="--profile" { continue }
   switch out[i+1] {
   case "compact": out[i+1]="nano"
   case "fast": out[i+1]="turbo"
   }
   i++
  }
 }
 return out
}
