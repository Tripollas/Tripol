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
  {[]string{"run","main.tri","--profile","turbo"},[]string{"run","main.tri","--profile","turbo"}},
  {[]string{"bench","compare.tri"},[]string{"bench","compare.tri"}},
  {[]string{"genesis","direct"},[]string{"genesis","direct"}},
  {[]string{"arena","--profile","nano"},[]string{"arena","--profile","nano"}},
 }
 for _,c:=range cases {
  original:=append([]string(nil),c.in...)
  if got:=normalizeCompilerArgs(c.in);!reflect.DeepEqual(got,c.want){t.Fatalf("%v: got %v, want %v",c.in,got,c.want)}
  if !reflect.DeepEqual(c.in,original){t.Fatalf("mutated arguments: %v",c.in)}
 }
}
