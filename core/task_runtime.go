package core

import "strings"

func taskResult(typ string) string {
	if strings.HasPrefix(typ, "task[") && strings.HasSuffix(typ, "]") {
		return typ[5 : len(typ)-1]
	}
	return ""
}

func taskProgram(fs []fn, main []stmt, live map[string]bool, opt bool) bool {
	var expression func(*expr) bool
	expression = func(e *expr) bool {
		if e == nil {
			return false
		}
		if e.op == "local-task" || (e.op == "task-await" || e.op == "task-group") || e.op == "call" && (e.s == "task_step" || e.s == "task_limit") {
			return true
		}
		for _, arg := range e.args {
			if expression(arg) {
				return true
			}
		}
		return false
	}
	var body func([]stmt) bool
	body = func(ss []stmt) bool {
		for _, s := range ss {
			if expression(s.e) || expression(s.bound) || body(s.yes) || body(s.no) || body(s.final) {
				return true
			}
		}
		return false
	}
	if body(main) {
		return true
	}
	for _, f := range fs {
		if (!opt || live[f.name]) && (f.aggregateCapture || body(f.body)) {
			return true
		}
	}
	return false
}

func (c *compiler) emitTaskMethod(result, member string, args []*expr) string {
	a := c.a
	switch member {
	case "await":
		if len(args) != 0 {
			c.err("await() takes no arguments")
		}
		a.call("task_await")
		return result
	case "ready":
		if len(args) != 0 {
			c.err("ready() takes no arguments")
		}
		a.emit(0x48, 0x83, 0x38, 2, 0x0f, 0x93, 0xc0, 0x48, 0x0f, 0xb6, 0xc0)
	case "cancel":
		if len(args) != 0 {
			c.err("cancel() takes no arguments")
		}
		a.call("task_cancel")
	case "timeout":
		if len(args) != 1 {
			c.err("timeout() needs milliseconds")
		}
		a.emit(0x50)
		c.require(c.expression(args[0]), "int")
		a.emit(0x48, 0x89, 0xc1, 0x58)
		a.call("task_timeout")
	default:
		c.err("unknown task method " + member + "; try await(), ready(), cancel() or timeout(ms)")
	}
	return "bool"
}

// Keep the guard record in this frame. A callback may await another task,
// which installs its own guard before calling into TRIPOL.
func (a *asm) taskInvoke() {
	a.label("task_invoke")
	a.emit(0x55, 0x48, 0x89, 0xe5, 0x48, 0x83, 0xec, 48, 0x48, 0x89, 0x45, 0xf8)
	failed := a.fresh()
	a.installHandler(-48, failed)
	a.emit(0x48, 0x8b, 0x45, 0xf8, 0x48, 0x8b, 0x40, 8)
	plain := a.fresh()
	a.emit(0x31, 0xc9, 0xa8, 1)
	a.j(0x84, plain)
	a.emit(0x48, 0x8d, 0x48, 7, 0x48, 0x8b, 0x40, 0xff)
	a.label(plain)
	a.emit(0x51, 0xff, 0xd0, 0x59)
	a.removeHandler(-48)
	a.emit(0x48, 0x8b, 0x4d, 0xf8, 0x48, 0x8b, 0x49, 16, 0x48, 0x89, 0x41, 8, 0x48, 0xc7, 0x01, 2, 0, 0, 0, 0xc9, 0xc3)
	a.label(failed)
	a.emit(0x48, 0x8b, 0x4d, 0xf8, 0x48, 0x8b, 0x49, 16, 0x48, 0x89, 0x41, 8, 0x48, 0xc7, 0x01, 3, 0, 0, 0, 0xc9, 0xc3)
}

// Snapshot handles before invoking any member. A running task may mutate the
// caller's original list, but the group's membership remains fixed.
func (c *compiler) emitTaskGroup(input *expr) string {
	a := c.a
	typ := c.expression(input)
	result := taskResult(listElement(typ))
	if result == "" || result == "void" {
		c.err("await needs a group of tasks with results")
	}
	a.emit(0x48, 0x8b, 0x40, 8)
	a.call("array_copy")
	a.emit(0x50, 0x48, 0x8b, 0)
	a.call("list_new")
	a.emit(0x50, 0x6a, 0)
	loop, end := a.fresh(), a.fresh()
	a.label(loop)
	a.emit(0x48, 0x8b, 0x0c, 0x24, 0x48, 0x8b, 0x54, 0x24, 16, 0x48, 0x3b, 0x0a)
	a.j(0x83, end)
	a.emit(0x48, 0x8b, 0x44, 0xca, 8)
	a.call("task_await")
	a.emit(0x48, 0x89, 0xc1, 0x48, 0x8b, 0x44, 0x24, 8)
	a.call("list_add")
	a.emit(0x48, 0xff, 0x04, 0x24)
	a.jmp(loop)
	a.label(end)
	a.emit(0x48, 0x8b, 0x44, 0x24, 8, 0x48, 0x83, 0xc4, 24)
	return listType(result)
}
