package core

import (
	"strconv"
	"strings"
)

func startsAwaitOperand(t token) bool {
	return t.k == "id" && t.s != "and" && t.s != "or" || t.s == "("
}

func (p *parser) asyncBlock(body []stmt, line, col int, result string, inferred bool) *expr {
	name := p.lambdaPrefix + "task" + strconv.Itoa(len(p.anonymous)+1)
	e := &expr{op: "async", s: name, line: line, col: col}
	if len(body) == 1 && body[0].op == "expr" {
		e.args = []*expr{copyTaskExpression(body[0].e)}
	}
	if inferred {
		result = ""
	}
	if result != "void" {
		implicitTailReturn(body)
	}
	if inferred {
		if result == "" && !taskReturnsValue(body) {
			result = "void"
			inferred = false
		}
	}
	p.anonymous = append(p.anonymous, fn{name: name, anonymous: true, ret: result, inferRet: inferred, body: body, line: line, col: col})
	return e
}

func copyTaskExpression(e *expr) *expr {
	copy := *e
	if len(e.args) != 0 {
		copy.args = make([]*expr, len(e.args))
		for i, child := range e.args {
			copy.args[i] = copyTaskExpression(child)
		}
	}
	return &copy
}

func taskReturnsValue(body []stmt) bool {
	for _, s := range body {
		if s.op == "return" || taskReturnsValue(s.yes) || taskReturnsValue(s.no) {
			return true
		}
	}
	return false
}

func (r *simpleResolver) taskMethod(result, member string, args []*expr, scope simpleScope) string {
	if member == "await" {
		return result
	}
	for _, arg := range args {
		r.expression(arg, "int", scope)
	}
	return "bool"
}

func (r *simpleResolver) asyncExpression(e *expr, scope simpleScope) string {
	if e.op == "async" {
		f := r.functions[e.s]
		if f == nil {
			r.failure(scope, e, "missing async body")
		}
		ref := &expr{op: "function-ref", s: f.name, line: e.line, col: e.col}
		r.reference(ref, f, "", scope)
		if len(e.args) > 0 {
			inner := e.args[0]
			start := r.asyncOperation(inner, scope)
			if start == nil {
				typ := r.expression(inner, "", scope)
				key := methodName(typ, "start")
				if r.functions[key] != nil || len(r.overloads[key]) > 0 {
					start = &expr{op: "method", s: "start", args: []*expr{inner}, line: e.line, col: e.col}
				}
			}
			if start != nil {
				typ := r.expression(start, "", scope)
				if r.final {
					wait := methodName(typ, "await")
					if r.functions[wait] == nil && len(r.overloads[wait]) == 0 {
						r.failure(scope, e, "start() must return a task with await()")
					}
					*e = *start
				}
				return typ
			}
		}
		if f.ret == "" {
			return ""
		}
		typ := "task[" + f.ret + "]"
		if r.final {
			e.op, e.s, e.args = "local-task", typ, []*expr{ref}
		}
		return typ
	}
	inner := e.args[0]
	if start := r.asyncOperation(inner, scope); start != nil {
		inner = start
	}
	typ := r.expression(inner, "", scope)
	if result := taskResult(typ); result != "" {
		if r.final {
			e.op, e.args = "task-await", []*expr{inner}
		}
		return result
	}
	if item := listElement(typ); taskResult(item) != "" {
		value := taskResult(item)
		if value == "void" {
			r.failure(scope, e, "await a group of tasks that return a value")
		}
		if r.final {
			e.op, e.args = "task-group", []*expr{inner}
		}
		return listType(value)
	}
	await := &expr{op: "method", s: "await", args: []*expr{inner}, line: e.line, col: e.col}
	result := r.method(await, typ, "await", 1, scope)
	if r.final {
		if result == "" {
			r.failure(scope, e, "await needs a native task or an operation with await()")
		}
		*e = *await
	}
	return result
}

func (r *simpleResolver) asyncOperation(value *expr, scope simpleScope) *expr {
	var receiver *expr
	switch value.op {
	case "call":
		root, member, qualified := strings.Cut(value.s, ".")
		if !qualified {
			return nil
		}
		if _, local := scope.locals[root]; !local && (root == "http" || root == "https" || root == "web") {
			receiverName := webQualified(root + ".request")
			functionName := webQualified(value.s)
			method := map[string]string{"get": "GET", "head": "HEAD", "delete": "DELETE", "options": "OPTIONS"}[member]
			declared := r.functions[functionName] != nil || len(r.overloads[functionName]) != 0
			if declared && method != "" && len(value.args) == 1 && (value.args[0].op != "named" || value.args[0].s == "url") && r.functions[receiverName] != nil {
				receiver = &expr{op: "call", s: receiverName, args: []*expr{
					{op: "string", s: method}, argumentValue(value.args[0]),
				}, line: value.line, col: value.col}
			}
		} else if member == "send" && len(value.args) == 0 {
			if binding, found := scope.locals[root]; found && binding.typ == "web.Request" {
				receiver = &expr{op: "var", s: root, line: value.line, col: value.col}
			}
		}
	case "method":
		if value.s == "send" && len(value.args) == 1 && r.expression(value.args[0], "", scope) == "web.Request" {
			receiver = value.args[0]
		}
	}
	if receiver == nil {
		return nil
	}
	return &expr{op: "method", s: "start", args: []*expr{receiver}, line: value.line, col: value.col}
}
