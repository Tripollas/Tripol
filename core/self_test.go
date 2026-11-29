package core

import (
	"bytes"
	"context"
	"crypto/sha256"
	elfcheck "debug/elf"
	pecheck "debug/pe"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"runtime"
	"strings"
	"testing"
	"time"
)

func TestSelfNativeDifferential(t *testing.T) {
	if runtime.GOARCH != "amd64" || (runtime.GOOS != "linux" && runtime.GOOS != "windows") {
		t.Skip("requires a native x86-64 host")
	}
	dir := t.TempDir()
	stage := filepath.Join(dir, "self.exe")
	fs, ss, _ := loadProject("compiler/self.tri")
	if err := os.WriteFile(stage, compileParsed(fs, ss, runtime.GOOS, "turbo"), 0755); err != nil {
		t.Fatal(err)
	}
	run := func(prog, input string) ([]byte, error) {
		ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
		defer cancel()
		cmd := exec.CommandContext(ctx, prog)
		cmd.Stdin = strings.NewReader(input)
		out, err := cmd.CombinedOutput()
		if ctx.Err() != nil {
			t.Fatalf("%s hung: %v (%s)", prog, ctx.Err(), out)
		}
		return out, err
	}
	emit := func(t *testing.T, input, output, target string) []byte {
		t.Helper()
		log, err := run(stage, target+"\n"+input+"\n"+output+"\n")
		if err != nil {
			t.Fatalf("self: %v (%s)", err, log)
		}
		result, err := os.ReadFile(output)
		if err != nil {
			t.Fatal(err)
		}
		return result
	}
	cases := []struct {
		name string
		code string
	}{
		{"types and evaluation order", `show later(7)
func later(n:int) {
	let yes:bool=n>4
	if yes {"Résumé — \"ok\""} else {"no"}
}
func log(n:int)->int {show n;return n}
func add(a:int,b:int)->int {return a+b}
const word="needle"
show word=="needle",word!="hay",len("ñ"),add(log(1),log(2))
show false and (2/0==0),true or (2/0==0)
show -9223372036854775807-1
i=0
repeat 3 {let local:int=i;i+=1}
show i
`},
		{"overloads named arguments and defaults", `func log(n:int)->int {show n;return n}
func serve(a:int,b=7,c:int=12)->int {return a*100+b*10+c}
func serve(a:float)->float {return a*4.0}
func serve(a:string)->string {return a}
func toast(name="TRIPOL")->void {show name}
toast()
show serve(1), serve(2,b:3),serve(c:log(4),a:log(5)),serve(2.0),serve("ok")
`},
		{"arrays exceptions and cleanup", `func log(n:int)->int {show n;return n}
a=[log(1),log(2),log(3)]
a[log(1)]+=log(5)
a[log(0)]=a[1]
show len(a),a[0],a[1]
try {
	try {a[-1]=log(90)} catch first {show first;throw 241}
	finally {show "finally"}
} catch second {show second}
try {show 9223372036854775807+log(1)} catch overflow {show overflow}
try {x=-9223372036854775807-1;show x/log(-1)} catch division {show division}
try {assert false,"caught"} catch check {show check}
try {throw 7} catch normalized {show normalized}
`},
	}
	cases = append(cases, struct{ name, code string }{"binary64 arithmetic and comparison", `func calculate(x:float,y:float)->float {return -x * y + 01.25}
show calculate(float(2),3.5),1.6/2.0, 0.1+0.2 > 0.3
not_a_number=0.0/0.0
show not_a_number==not_a_number, not_a_number!=not_a_number, not_a_number<=0.0
`})

	var large strings.Builder
	for i := 0; i < 160; i++ {
		fmt.Fprintf(&large, "func function_%d_with_a_name_beyond_32_bytes(value:int)->int {return value+%d}\n", i, i)
	}
	for i := 0; i < 160; i++ {
		fmt.Fprintf(&large, "local_%d=function_%d_with_a_name_beyond_32_bytes(%d)\n", i, i, i)
	}
	large.WriteString("show local_0,local_159\nshow 0" + strings.Repeat("+1", 520) + "\n")
	cases = append(cases, struct{ name, code string }{"large symbol tables and expression AST", large.String()})
	large.Reset()
	for i := 0; i < 1500; i++ {
		fmt.Fprintf(&large, "func calc_%d(n:int)->int {return n+%d}\n", i, i)
	}
	large.WriteString("total=0\n")
	for i := 0; i < 1500; i++ {
		fmt.Fprintf(&large, "total+=calc_%d(%d)\n", i, i)
	}
	large.WriteString("show total\n")
	cases = append(cases, struct{ name, code string }{"source and native output both above 64 KiB", large.String()})

	for _, test := range cases {
		t.Run(test.name, func(t *testing.T) {
			files := t.TempDir()
			source := filepath.Join(files, "input.tri")
			if err := os.WriteFile(source, []byte(test.code), 0600); err != nil {
				t.Fatal(err)
			}
			log, err := run(stage, "check\n"+source+"\n")
			if err != nil || strings.TrimSpace(string(log)) != "OK" {
				t.Fatalf("self check: %v (%s)", err, log)
			}
			gotExe := filepath.Join(files, "self-produced.exe")
			gotImage := emit(t, source, gotExe, runtime.GOOS)
			again := emit(t, source, filepath.Join(files, "same.exe"), runtime.GOOS)
			if sha256.Sum256(gotImage) != sha256.Sum256(again) {
				t.Fatal("self build is not deterministic")
			}
			if err := os.Chmod(gotExe, 0755); err != nil {
				t.Fatal(err)
			}
			goExe := filepath.Join(files, "go-produced.exe")
			if err := os.WriteFile(goExe, compileProfile(test.code, runtime.GOOS, "turbo"), 0755); err != nil {
				t.Fatal(err)
			}
			want, err := run(goExe, "")
			got, selfErr := run(gotExe, "")
			if err != nil || selfErr != nil || !bytes.Equal(got, want) {
				t.Fatalf("self: %q (%v)\nGo: %q (%v)", got, selfErr, want, err)
			}
			if runtime.GOOS == "linux" {
				image := emit(t, source, filepath.Join(files, "cross.exe"), "windows")
				header, err := pecheck.NewFile(bytes.NewReader(image))
				if err != nil || header.Machine != pecheck.IMAGE_FILE_MACHINE_AMD64 {
					t.Fatalf("invalid PE32+: %v", err)
				}
				header.Close()
			} else {
				image := emit(t, source, filepath.Join(files, "cross.elf"), "linux")
				header, err := elfcheck.NewFile(bytes.NewReader(image))
				if err != nil || header.Machine != elfcheck.EM_X86_64 || header.Class != elfcheck.ELFCLASS64 {
					t.Fatalf("invalid ELF64: %v", err)
				}
				header.Close()
			}
		})
	}
	t.Run("local modules", func(t *testing.T) {
		project := filepath.Join(t.TempDir(), "project")
		if err := os.MkdirAll(filepath.Join(project, "sub"), 0700); err != nil {
			t.Fatal(err)
		}
		root := filepath.Join(project, "main.tri")
		nested := filepath.Join(project, "sub", "math.tri")
		shared := filepath.Join(project, "base.tri")
		for path, source := range map[string]string{
			root: `import "sub/math.tri"
import "./base.tri"
show value(5), double(4)
`,
			nested: `import "../base.tri"
func value(n:int) {double(n)+1}
`,
			shared: `func double(n:int)->int {return n*2}`,
		} {
			if err := os.WriteFile(path, []byte(source), 0600); err != nil {
				t.Fatal(err)
			}
		}
		exe := filepath.Join(project, "module.exe")
		emit(t, root, exe, runtime.GOOS)
		if err := os.Chmod(exe, 0755); err != nil {
			t.Fatal(err)
		}
		out, err := run(exe, "")
		if err != nil || strings.TrimSpace(string(out)) != "11 8" {
			t.Fatalf("%v (%s)", err, out)
		}
		outside := filepath.Join(filepath.Dir(project), "outside.tri")
		if err := os.WriteFile(outside, []byte("func escape()->int {return 1}"), 0600); err != nil {
			t.Fatal(err)
		}
		invalid := []struct{ where, program, diagnostic string }{
			{shared, "import \"main.tri\"", "Cyclic import"},
			{shared, "show 1", "Imported modules may contain functions only"},
			{shared, "func double(n:int)->int {return false}", "base.tri:1:26: Expected int, found bool"},
			{shared, "import \"../outside.tri\"", "Module resolves outside the project directory"},
		}
		if err := os.Symlink(outside, filepath.Join(project, "alias.tri")); err == nil {
			invalid = append(invalid, struct{ where, program, diagnostic string }{shared, "import \"alias.tri\"", "Module resolves outside the project directory"})
		}
		for _, test := range invalid {
			if err := os.WriteFile(test.where, []byte(test.program), 0600); err != nil {
				t.Fatal(err)
			}
			out, err := run(stage, "check\n"+root+"\n")
			if err == nil || !strings.Contains(string(out), test.diagnostic) {
				t.Fatalf("%v (%s), wanted %s", err, out, test.diagnostic)
			}
		}
	})

	for _, bad := range []struct{ source, diagnostic string }{
		{"show 1\nshow @", ":2:6: Unexpected source character"},
		{"show 1\nshow (2", ":2:8: Expected )"},
		{"func f(n:int)->int {return n}\nshow f(false)", ":2:8: Expected int, found bool"},
		{"show unknown", ":1:6: Unknown variable unknown"},
		{"func a(n:int) {n};func a(x:int)->int {return x};show 1", "Duplicate overload for a"},
		{"func a(x:int,y=1) {x+y};func a(x:int) {x};show a(3)", "Ambiguous overload for a"},
		{"const a=[1]\na[0]=2", ":2:1: Expected a mutable fixed array"},
		{"func f(n:int) {f(n)}\nshow f(0)", ":1:16: Recursive function f needs an explicit result type"},
	} {
		t.Run(bad.diagnostic, func(t *testing.T) {
			source := filepath.Join(t.TempDir(), "invalid.tri")
			if err := os.WriteFile(source, []byte(bad.source), 0600); err != nil {
				t.Fatal(err)
			}
			dest := source + ".out"
			log, err := run(stage, runtime.GOOS+"\n"+source+"\n"+dest+"\n")
			if err == nil || !strings.Contains(string(log), bad.diagnostic) {
				t.Fatalf("unexpected diagnostic: %v (%s)", err, log)
			}
			if _, err := os.Stat(dest); !os.IsNotExist(err) {
				t.Fatal("invalid source left an executable")
			}
		})
	}
}
