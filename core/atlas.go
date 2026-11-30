package core

import (
	"fmt"
	"strings"
	"tripol/stdlib"
)

var standardSources = stdlib.Sources

var standardNames = []string{"arrays", "atomic", "audio", "binary", "bits", "cli", "collections", "colors", "compression", "console", "convert", "crypto", "csv", "discord", "encoding", "env", "errors", "events", "files", "geometry", "image", "io", "json", "math", "memory", "network", "path", "process", "profiler", "random", "regex", "sequences", "simd", "stats", "stream", "system", "testing", "text", "thread", "time", "ui", "validate", "web"}

// Deprecated imports remain available during the v0.31 migration but are not advertised.
var standardCompatibilityNames = []string{"bitset", "buffer", "checksum", "datetime", "dictionary", "heap", "http", "https", "matrix", "queue", "search", "sort", "stack", "utf8", "vector"}
// Set only by repository regression tests for the retired graphics fixtures.
var standardTestSources = map[string]string{}

func isKnownStandardName(name string) bool {
 for _, n := range standardNames { if n == name { return true } }
 for _, n := range standardCompatibilityNames { if n == name { return true } }
 _, ok := standardTestSources[name]
 return ok
}

type stdLoader struct {
	state     map[string]int
	functions []fn
	cache     *moduleCache
}

func standardLoader() *stdLoader { return &stdLoader{state: map[string]int{}} }
func standardSource(name string) string {
	if fixture, ok := standardTestSources[name]; ok { return fixture }
	if !isKnownStandardName(name) { die("unknown standard library %s; try tripol libs", name) }
	b, err := standardSources.ReadFile(name + ".tri")
	if err != nil {
		die("standard library %s: %v", name, err)
	}
	return string(b)
}
func (l *stdLoader) add(name string) {
	if l.state[name] == 1 {
		die("cyclic standard import %s", name)
	}
	if l.state[name] == 2 {
		return
	}
	l.state[name] = 1
	imports, fs, ss := l.cache.parse([]byte(standardSource(name)), "tripol."+name)
	if len(ss) != 0 {
		die("standard library cannot have executable top-level statements")
	}
	for _, dep := range imports {
		if !strings.HasPrefix(dep, "@std:") {
			die("standard library must import standard modules")
		}
		l.add(strings.TrimPrefix(dep, "@std:"))
	}
	l.qualify(name, fs)
	l.state[name] = 2
}
func (l *stdLoader) qualify(name string, fs []fn) {
	names := map[string]string{}
	records := map[string]string{}
	for _, f := range fs {
		if f.record {
			records[f.name] = name + "." + f.name
		}
	}
	var qualifyType func(string) string
	qualifyType = func(typ string) string {
		if result := taskResult(typ); result != "" {
			return "task[" + qualifyType(result) + "]"
		}
		if element := optionalElement(typ); element != "" {
			return optionalType(qualifyType(element))
		}
		if element := typedListElement(typ); element != "" {
			return listType(qualifyType(element))
		}
		if args, ret, ok := callbackParts(typ); ok {
			for i, arg := range args {
				args[i] = qualifyType(arg)
			}
			return callbackType(args, qualifyType(ret))
		}
		if qualified, ok := records[typ]; ok {
			return qualified
		}
		return typ
	}
	for _, f := range fs {
		if receiver, method, ok := splitMethodName(f.name); ok {
			names[f.name] = methodName(qualifyType(receiver), method)
		} else {
			names[f.name] = name + "." + f.name
		}
	}
	// Resolve library-local functions and intrinsic calls independently of user symbols.
	var callbackParams map[string]bool
	var exprWalk func(*expr)
	exprWalk = func(e *expr) {
		if e == nil {
			return
		}
		if e.op == "call" && !strings.Contains(e.s, ".") && !callbackParams[e.s] {
			if qualified, ok := names[e.s]; ok {
				e.s = qualified
			} else {
				e.s = "@builtin:" + e.s
			}
		}
		if e.op == "function-ref" || e.op == "async" {
			if qualified, ok := names[e.s]; ok {
				e.s = qualified
			}
		}
		for _, a := range e.args {
			exprWalk(a)
		}
	}
	var stmtWalk func([]stmt)
	stmtWalk = func(ss []stmt) {
		for i := range ss {
			s := &ss[i]
			s.typ = qualifyType(s.typ)
			exprWalk(s.e)
			exprWalk(s.bound)
			stmtWalk(s.yes)
			stmtWalk(s.no)
			stmtWalk(s.final)
		}
	}
	for _, f := range fs {
		f.name = names[f.name]
		f.ret = qualifyType(f.ret)
		callbackParams = nil
		for i := range f.args {
			f.args[i].typ = qualifyType(f.args[i].typ)
			if i < len(f.defaults) && f.defaults[i] != nil && f.defaults[i].op == "none" {
				f.defaults[i].s = f.args[i].typ
			}
			if strings.HasPrefix(f.args[i].typ, callbackPrefix) {
				if callbackParams == nil {
					callbackParams = make(map[string]bool)
				}
				callbackParams[f.args[i].name] = true
			}
		}
		stmtWalk(f.body)
		l.functions = append(l.functions, f)
	}
}
func isStandardFunction(name string) bool {
	prefix, _, ok := strings.Cut(name, ".")
	if !ok {
		return false
	}
	return isKnownStandardName(prefix)
}
func listLibraries() {
	fmt.Println("TRIPOL Core — built-in standard libraries")
	for _, name := range standardNames {
		_, fs, _ := parseUnit(standardSource(name))
		functions := make(map[string]struct{})
		for _, f := range fs {
			if !f.record && !strings.HasPrefix(f.name, methodPrefix) && !strings.HasPrefix(f.name, "__") {
				functions[f.name] = struct{}{}
			}
		}
		fmt.Printf("tripol.%s (%d functions)\n", name, len(functions))
	}
	fmt.Println("Example: import tripol.math\n         show math.square(7)\nDetails: tripol docs math")
}
func libraryDocs(name string) {
	name = strings.TrimPrefix(name, "tripol.")
	fmt.Printf("import tripol.%s\n\n", name)
	// Source is the exact offline implementation, including signatures.
	fmt.Print(standardSource(name))
}

// Fixed stack arrays have a reserved length slot, so read-only standard-library
// calls can borrow the stack data. Official routines never return or retain this
// input reference; returning array routines allocate a new dynamic array.
func (c *compiler) promoteFixed(e *expr) bool {
	if e.op != "var" {
		return false
	}
	v, ok := c.lookup(e.s)
	if !ok || !strings.HasPrefix(v.typ, "array:") {
		return false
	}
	a := c.a
	a.imm(int64(arrayLen(v)))
	a.store(v.off - 8)
	a.emit(0x48, 0x8d, 0x85)
	a.u32(v.off - 8)
	return true
}
