package core

import (
 "reflect"
 "testing"
)

func TestCompilerNamingAliases(t *testing.T) {
 cases:=[]struct{in,want []string}{
  {[]string{"self","direct","main.tri","-o","out"},[]string{"genesis","direct","main.tri","-o","out"}},
  {[]string{"bench","--compare","--profile","fast"},[]string{"arena","--profile","turbo"}},
  {[]string{"build","main.tri","--profile","compact"},[]string{"build","main.tri","--profile","nano"}},
  {[]string{"compile-report","main.tri","--profile","fast"},[]string{"compile-report","main.tri","--profile","turbo"}},
  {[]string{"pkg","list"},[]string{"packages"}},
  {[]string{"pkg","add","test","file.tri","--version","1.0.0"},[]string{"add","test","file.tri","--version","1.0.0"}},
  {[]string{"bench","compare.tri"},[]string{"bench","compare.tri"}},
 }
 for _,c:=range cases {
  original:=append([]string(nil),c.in...)
  if got:=normalizeCompilerArgs(c.in);!reflect.DeepEqual(got,c.want){t.Fatalf("%v: got %v, want %v",c.in,got,c.want)}
  if !reflect.DeepEqual(c.in,original){t.Fatalf("mutated arguments: %v",c.in)}
 }
}

func TestCompilerRejectsOldNames(t *testing.T) {
 cases:=[][]string{{"genesis","direct"},{"arena"},{"packages"},{"add","x"},{"remove","x"},{"verify"},{"build","main.tri","--profile","nano"},{"run","main.tri","--profile","turbo"},{"bench","--compare","--profile","turbo"}}
 for _,args:=range cases {t.Run(args[0],func(t *testing.T){defer func(){if recover()==nil{t.Fatal("obsolete command accepted")}}();normalizeCompilerArgs(args)})}
}
