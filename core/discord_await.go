package core

import (
	"crypto/sha256"
	"fmt"
	"sort"
	"strings"
)

// The initial acknowledgement and the reply run in different Gateway turns.
// Only the HTTP job and the library-owned interaction receipt cross that
// boundary; native references from the dispatcher's scratch arena never do.
func lowerDiscordAwait(functions []fn, main []stmt) []fn {
	known := make(map[string]*fn)
	for i := range functions {
		f := &functions[i]
		known[f.name] = f
	}
	if known["discord.bot"] == nil {
		return functions
	}
	var stages []fn
	var body func([]stmt, map[string]bool)
	var expression func(*expr, map[string]bool)
	expression = func(e *expr, bots map[string]bool) {
		if e == nil {
			return
		}
		member := ""
		if e.op == "call" {
			root, name, qualified := strings.Cut(e.s, ".")
			if qualified && bots[root] {
				member = name
			}
		}
		if e.op == "method" && e.args[0].op == "call" && e.args[0].s == "discord.bot" {
			member = e.s
		}
		switch member {
		case "slash", "slash_with_options", "on_button", "on_select", "on_modal":
			for _, arg := range e.args {
				value := argumentValue(arg)
				if value.op != "function-ref" && value.op != "var" {
					continue
				}
				handler := known[value.s]
				if handler == nil || len(handler.args) != 1 {
					continue
				}
				if stage, ok := discordAwaitStage(handler); ok {
					stages = append(stages, stage)
				}
			}
		}
		for _, arg := range e.args {
			expression(arg, bots)
		}
	}
	body = func(ss []stmt, bots map[string]bool) {
		local := make(map[string]bool, len(bots))
		for name, known := range bots {
			local[name] = known
		}
		for _, s := range ss {
			expression(s.e, local)
			if s.op == "assign" || s.op == "decl" {
				local[s.name] = s.typ == "discord.Bot" || s.e != nil && s.e.op == "call" && s.e.s == "discord.bot"
			}
			body(s.yes, local)
			body(s.no, local)
			body(s.final, local)
		}
	}
	body(main, nil)
	for _, f := range functions {
		locals := make(map[string]bool)
		for _, arg := range f.args {
			if arg.typ == "discord.Bot" {
				locals[arg.name] = true
			}
		}
		body(f.body, locals)
	}
	return append(functions, stages...)
}

func discordAwaitStage(handler *fn) (fn, bool) {
	context := handler.args[0].name
	contextMethod := func(e *expr, member string) bool { return e != nil && e.op == "call" && e.s == context+"."+member }
	for i := 0; i+2 < len(handler.body); i++ {
		ack := handler.body[i]
		wait := handler.body[i+1]
		if ack.op != "expr" || !contextMethod(ack.e, "respond") || len(ack.e.args) != 1 ||
			(!contextMethod(ack.e.args[0], "defer") && !contextMethod(ack.e.args[0], "ack")) || (wait.op != "assign" && wait.op != "decl") ||
			wait.e == nil || wait.e.op != "await" {
			continue
		}
		last := handler.body[len(handler.body)-1]
		if (last.op != "expr" && last.op != "return") || !contextMethod(last.e, "edit_reply") || len(last.e.args) != 1 {
			continue
		}
		if last.e.args[0].op == "named" && last.e.args[0].s != "content" {
			continue
		}
		job := wait.e.args[0]
		var request *expr
		if job.op == "call" {
			module, member, key := strings.Cut(job.s, ".")
			if key && (module == "http" || module == "https" || module == "web") && member == "get" && len(job.args) == 1 && (job.args[0].op != "named" || job.args[0].s == "url") {
				request = &expr{op: "call", s: module + ".request", args: []*expr{{op: "string", s: "GET"}, job.args[0]}, line: job.line, col: job.col}
			} else if key && member == "send" && len(job.args) == 0 {
				request = &expr{op: "var", s: module, line: job.line, col: job.col}
			}
		}
		if job.op == "method" && job.s == "send" && len(job.args) == 1 {
			request = job.args[0]
		}
		if request == nil {
			continue
		}
		acknowledge := ack.e.args[0]
		update := contextMethod(acknowledge, "ack")
		if len(acknowledge.args) > 1 || update && len(acknowledge.args) != 0 {
			continue
		}
		ephemeral := &expr{op: "bool"}
		if len(acknowledge.args) == 1 {
			arg := acknowledge.args[0]
			if arg.op == "named" && arg.s != "ephemeral" {
				continue
			}
			ephemeral = argumentValue(arg)
		}

		digest := sha256.Sum256([]byte(handler.name))
		event := fmt.Sprintf("tr-await-%x", digest[:8])
		reply := fn{name: "@discord-async:" + event, discordEvent: event, ret: "bool",
			args: []param{{"@event", "discord.GatewayEvent"}}, line: last.line, source: handler.source}
		reply.body = append(reply.body, stmt{op: "decl", name: wait.name, typ: wait.typ, mut: true, line: wait.line,
			e: &expr{op: "call", s: "@event.http_response", line: wait.line}})
		reply.body = append(reply.body, handler.body[i+2:len(handler.body)-1]...)
		reply.body = append(reply.body, stmt{op: "return", line: last.line,
			e: &expr{op: "call", s: "@event.queue_http", args: []*expr{argumentValue(last.e.args[0])}, line: last.line}})
		method := context + ".defer_http"
		args := []*expr{request, {op: "string", s: event}}
		if update {
			method = context + ".defer_http_update"
		} else {
			args = append(args, ephemeral)
		}
		handler.body = append(append([]stmt(nil), handler.body[:i]...),
			stmt{op: "expr", line: ack.line, e: &expr{op: "call", s: method,
				args: args, line: ack.line}},
			stmt{op: "return", line: last.line, e: &expr{op: "string"}})
		return reply, true
	}
	return fn{}, false
}

const discordAwaitDispatcher = "discord.deliver_gateway_event"

func (c *compiler) discordAwaitDelivery(e *expr) string {
	if c.source != "tripol.discord" || len(e.args) != 1 {
		c.err("reserved Discord continuation dispatcher")
	}
	names := make([]string, 0)
	for name, f := range c.fs {
		if f.discordEvent != "" {
			names = append(names, name)
		}
	}
	c.require(c.expression(e.args[0]), "string")
	if len(names) == 0 {
		c.a.imm(0)
		return "bool"
	}
	sort.Strings(names)
	a := c.a
	a.emit(0x50)
	done := a.fresh()
	for _, name := range names {
		f := c.fs[name]
		a.emit(0x48, 0x8b, 0x04, 0x24, 0x50)
		a.str("TRIPOL_HTTP:" + f.discordEvent)
		a.emit(0x50)
		c.functionReference(name)
		a.emit(0x50)
		a.stackCall(discordAwaitDispatcher, 3)
		a.emit(0x48, 0x85, 0xc0)
		a.j(0x85, done)
	}
	a.imm(0)
	a.label(done)
	a.dropStack(1)
	return "bool"
}
