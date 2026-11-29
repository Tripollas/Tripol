package core

// normalizeCompilerArgs translates the public command names into private dispatcher IDs.
// Obsolete public spellings are rejected; internal cache keys remain stable.
func normalizeCompilerArgs(args []string) []string {
 if len(args)==0 { return args }
 out:=append([]string(nil),args...)
 switch out[0] {
 case "genesis": die("unknown command genesis; use self")
 case "arena": die("unknown command arena; use bench --compare")
 case "add","remove","verify","packages": die("use pkg add, pkg remove, pkg verify or pkg list")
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
   case "nano","turbo": die("unknown profile %s; use compact or fast",out[i+1])
   case "compact": out[i+1]="nano"
   case "fast": out[i+1]="turbo"
   }
   i++
  }
 }
 return out
}

// publicProfile converts internal profile IDs when launching another CLI process.
func publicProfile(profile string) string {
 switch profile {case "nano":return "compact";case "turbo":return "fast"}
 return profile
}
