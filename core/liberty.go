package core

// Liberty R1: native scalar floats and immutable, process-lifetime UTF-8 text.
// The generated program uses only OS services; no C runtime is linked.
func (c *compiler) builtin(e *expr) (string, bool) {
	a := c.a
	if t,ok:=c.randomBuiltin(e);ok{return t,true}
	if typedListElement(e.s)!="" { return c.listCreate(e),true }
	if t, ok := c.graphicsBuiltin(e); ok {return t,true}
	if t, ok := c.quantumNative(e); ok {return t,true}
	if t, ok := c.atomicBuiltin(e); ok {return t,true}
	if t, ok := c.nexusGatewayBuiltin(e); ok {
		return t, true
	}
	if t, ok := c.eclipseBuiltin(e); ok {
		return t, true
	}
	if t, ok := c.omegaBuiltin(e); ok {
		return t, true
	}
	if t, ok := c.nexusBuiltin(e); ok {
		return t, true
	}
	switch e.s {
	case "discord_await_delivery":
		return c.discordAwaitDelivery(e),true
	case "task_step":
		if len(e.args)!=0 {c.err("task_step() takes no arguments")}
		a.call("task_step")
		return "bool",true
	case "task_limit":
		if len(e.args)!=1 {c.err("task_limit() needs a pending-task limit")}
		c.require(c.expression(e.args[0]),"int")
		a.call("task_limit")
		return "bool",true
	case "arena_used", "arena_committed", "array_fill", "array_fill_range", "game_open", "game_running", "game_present", "game_key", "game_close":
		return c.quantumBuiltin(e), true
	case "ui_form", "https_get":
		return c.sentinelBuiltin(e), true
	case "ui_dialog":
		return c.uiBuiltin(e), true
	case "find_bytes":
		if len(e.args) != 2 {
			c.err("find_bytes expects two strings")
		}
		c.require(c.expression(e.args[0]), "string")
		a.emit(0x50)
		c.require(c.expression(e.args[1]), "string")
		a.emit(0x48, 0x89, 0xc1, 0x58)
		a.call("find_bytes")
		return "int", true
	case "tcp_exchange":
		return c.networkBuiltin(e), true
	case "platform_name", "compiler_version", "monotonic_ms", "monotonic_ns", "unix_seconds", "sleep_ms", "has_prefix", "has_suffix":
		return c.ecosystemBuiltin(e), true
	case "utf8_char":
		if len(e.args) != 1 { c.err("utf8_char expects one int") }
		c.require(c.expression(e.args[0]), "int")
		a.call("utf8_char")
		return "string", true
	case "json_quote":
		if len(e.args) != 1 { c.err("json_quote expects one string") }
		c.require(c.expression(e.args[0]), "string")
		a.call("json_quote")
		return "string", true
	case "byte_at":
		return c.byteAt(e), true
	case "list", "string_list", "bool_list", "float_list":
		return c.listCreate(e), true
	case "ints":
		if len(e.args) != 1 {
			c.err("ints expects one length")
		}
		c.require(c.expression(e.args[0]), "int")
		a.call("ints_alloc")
		return "ints", true
	case "text":
		if len(e.args) != 1 {
			c.err("text expects one integer")
		}
		c.require(c.expression(e.args[0]), "int")
		a.call("int_text")
		return "string", true
	case "slice":
		if len(e.args) != 3 {
			c.err("slice expects text, start, end")
		}
		c.require(c.expression(e.args[0]), "string")
		a.emit(0x50)
		c.require(c.expression(e.args[1]), "int")
		a.emit(0x50)
		c.require(c.expression(e.args[2]), "int")
		a.emit(0x48, 0x89, 0xc2, 0x59, 0x58)
		a.call("text_slice")
		return "string", true
	case "read_bytes", "write_bytes", "write_new_bytes":
		return c.byteFileBuiltin(e), true
	case "native_append_hex":
		if len(e.args) != 2 {
			c.err("native_append_hex expects an integer list and hexadecimal text")
		}
		c.require(c.expression(e.args[0]), "list")
		a.emit(0x50)
		c.require(c.expression(e.args[1]), "string")
		a.emit(0x48, 0x89, 0xc1, 0x58)
		a.call("append_hex")
		return "int", true
	case "native_source_line_end":
		if len(e.args) != 2 { c.err("native_source_line_end expects source text and a byte offset") }
		c.require(c.expression(e.args[0]), "string")
		a.emit(0x50)
		c.require(c.expression(e.args[1]), "int")
		a.emit(0x48, 0x89, 0xc1, 0x58)
		a.call("source_line_end")
		return "int", true
	case "native_source_chunks":
        if len(e.args) != 1 { c.err("native_source_chunks expects source text") }
        c.require(c.expression(e.args[0]), "string")
        a.call("source_chunks")
        return "string_list", true
    case "native_source_path", "native_read_source":
        if len(e.args) != 1 { c.err(e.s + " expects a path") }
        c.require(c.expression(e.args[0]), "string")
        if e.s == "native_source_path" { a.call("source_path") } else { a.call("source_read") }
        return "string", true
    case "native_utf8_error":
        if len(e.args) != 1 { c.err("native_utf8_error expects source text") }
        c.require(c.expression(e.args[0]), "string")
        a.call("source_utf8_error")
        return "int", true
    case "native_file_kind":
        if len(e.args) != 1 { c.err("native_file_kind expects a path") }
        c.require(c.expression(e.args[0]), "string")
        a.call("file_kind")
        return "int", true
    case "native_file_size", "native_directory_entries", "native_delete_file", "native_create_dir", "native_remove_dir":
        if len(e.args)!=1 {c.err(e.s+" expects a path")}
        c.require(c.expression(e.args[0]),"string")
        spec:=map[string][2]string{"native_file_size":{"file_size","int"},"native_directory_entries":{"directory_entries","string_list"},"native_delete_file":{"delete_file","bool"},"native_create_dir":{"create_dir","bool"},"native_remove_dir":{"remove_dir","bool"}}
        a.call(spec[e.s][0])
        return spec[e.s][1],true
    case "native_vault_publish":
        if len(e.args)!=4 {c.err("native_vault_publish expects source, destination, replace and parent")}
        for i,typ:=range []string{"string","string","bool","string"} {
            c.require(c.expression(e.args[i]),typ)
            if i!=3 {a.emit(0x50)}
        }
        a.emit(0x49,0x89,0xc0,0x5a,0x59,0x58)
        a.call("vault_publish")
        return "int",true
    case "read_text", "write_text", "append_text":
		return c.fileBuiltin(e), true
	case "len":
		if len(e.args) != 1 {
			c.err("len expects one argument")
		}
		if a.opt && e.args[0].op == "string" {
			a.imm(int64(len(e.args[0].s)))
			return "int", true
		}
		if e.args[0].op == "var" {
			if v, ok := c.lookup(e.args[0].s); ok && len(v.typ) >= 6 && v.typ[:6] == "array:" {
				a.imm(int64(arrayLen(v)))
				return "int", true
			}
		}
		t := c.expression(e.args[0])
		if isList(t) { a.emit(0x48,0x8b,0x40,0x08); t = "ints" }
        if isDictionary(t){a.imm(int64(len(dictionaryFields(t))));return "int",true}
		if t == "ints" {
			a.emit(0x48, 0x8b, 0x00)
			return "int", true
		}
		c.require(t, "string")
		a.call("strlen")
		return "int", true
	case "input":
		c.inputPrompt(e)
		a.call("input")
		return "string", true
	case "parse_int":
		if len(e.args) != 1 {
			c.err("parse_int expects one argument")
		}
		c.require(c.expression(e.args[0]), "string")
		a.call("parseint")
		return "int", true
	case "convert_trunc_int":
  if c.source!="tripol.convert" || len(e.args)!=1 {c.err("decimal-to-integer conversion is a private convert operation")}
  c.require(c.expression(e.args[0]),"float")
  // The library checks finite values and int64 bounds before CVTTSD2SI.
  a.emit(0x66,0x48,0x0f,0x6e,0xc0,0xf2,0x48,0x0f,0x2c,0xc0)
  return "int",true
 case "float_bits", "float_from_bits":
		if (c.source!="tripol.json" && c.source!="tripol.math") || len(e.args)!=1 { c.err("decimal bit conversion is an internal JSON operation") }
		if e.s=="float_bits" {
			c.require(c.expression(e.args[0]),"float")
			return "int",true
		}
		c.require(c.expression(e.args[0]),"int")
		return "float",true
	case "float":
		if len(e.args) != 1 {
			c.err("float expects one argument")
		}
		c.require(c.expression(e.args[0]), "int")
		a.emit(0xf2, 0x48, 0x0f, 0x2a, 0xc0, 0x66, 0x48, 0x0f, 0x7e, 0xc0)
		return "float", true
	case "sqrt":
		if len(e.args) != 1 {
			c.err("sqrt expects one argument")
		}
		c.require(c.expression(e.args[0]), "float")
		a.emit(0x66, 0x48, 0x0f, 0x6e, 0xc0, 0xf2, 0x0f, 0x51, 0xc0, 0x66, 0x48, 0x0f, 0x7e, 0xc0)
		return "float", true
	}
	return "", false
}
func (c *compiler) floatOp(op string) string {
	a := c.a
	a.emit(0x66, 0x48, 0x0f, 0x6e, 0xc0, 0x66, 0x48, 0x0f, 0x6e, 0xc9) // movq xmm0,rax; xmm1,rcx
	if code, ok := map[string]byte{"+": 0x58, "-": 0x5c, "*": 0x59, "/": 0x5e}[op]; ok {
		a.emit(0xf2, 0x0f, code, 0xc1, 0x66, 0x48, 0x0f, 0x7e, 0xc0)
		return "float"
	}
	if code, ok := map[string]byte{"==": 0x94, "!=": 0x95, "<": 0x92, "<=": 0x96, ">": 0x97, ">=": 0x93}[op]; ok {
		a.emit(0x66, 0x0f, 0x2e, 0xc1, 0x0f, code, 0xc0) // ucomisd / setcc
		if op == "!=" {
			a.emit(0x0f, 0x9a, 0xc2, 0x08, 0xd0)
		} else {
			a.emit(0x0f, 0x9b, 0xc2, 0x20, 0xd0)
		}
		a.emit(0x0f, 0xb6, 0xc0)
		return "bool"
	}
	c.err("unsupported float operator " + op)
	return ""
}

// Runtime sections contain hand-written x86-64, with relocations resolved by Forge.
// Ordered dependency closure keeps unused helpers out of tiny binaries.
func (a *asm) libertyRuntime() {
	order := []string{"task_await", "task_step", "task_recycle_job", "task_checkpoint", "task_submit", "task_check_slot", "task_limit", "task_timeout", "task_cancel", "task_scope", "gw_host_start", "gw_host_poll", "gw_host_stop", "gw_open", "gw_send", "gw_receive", "gw_worker", "gw_close", "game_open", "game_running", "game_present", "game_key", "game_close", "game_error", "arena_used", "arena_committed", "array_fill", "array_fill_range", "array_equal", "array_copy", "array_copy_into", "array_find", "vector_fill", "cpu_has_avx2", "bot_slot_set", "bot_slot_get", "ui_form", "ui_form_proc", "discord_callback", "discord_edit", "discord_request", "discord_rest", "http_exchange", "gw_host_available", "discord_pipe", "discord_pipe_prepare", "discord_pipe_io", "discord_pipe_handle", "gw_abort", "env_get", "discord_error", "https_get", "https_error", "tcp_exchange", "net_connect", "net_send", "net_shutdown", "net_recv", "net_close", "net_error", "find_bytes", "clock_ms", "clock_ns", "clock_unix", "sleep_ms", "has_prefix", "has_suffix", "raw_bool", "raw_int", "raw_float", "raw_string", "print:float", "input", "source_path", "file_kind", "file_size", "directory_entries", "directory_add", "delete_file", "create_dir", "remove_dir", "vault_publish", "vault_sync_dir", "concat", "parseint", "append_hex", "source_line_end", "source_chunks", "list_new", "list_add", "list_remove", "list_sort", "bytes_read", "bytes_write", "source_read", "file_read", "file_read_limit", "file_write", "file_append", "file_write_common", "file_open", "file_chunk_read", "file_chunk_write", "file_close", "file_error", "int_text", "text_slice", "json_quote", "utf8_char", "ints_alloc", "strlen", "alloc", "osalloc", "oscommit", "readbyte", "console_read_line", "source_utf8_error", "text_error", "float_error"}
	for _, name := range order {
		switch name {
		case "discord_request", "env_get":
			if a.target == "linux" && !a.needed(name) {
				continue
			}
		}

		if (name == "ui_form_proc" || name == "gw_worker") && a.target != "windows" {
			continue
		}
		if !a.needed(name) {
			continue
		}
		key := name
		if name == "input" && a.target == "windows" { key = "input:windows" }
		if name == "discord_pipe_prepare" || name == "discord_pipe_io" || name == "gw_open" || name == "gw_send" || name == "gw_receive" || name == "gw_close" || name == "discord_request" || name == "discord_callback" || name == "discord_edit" || name == "discord_rest" || name == "env_get" || name == "oscommit" || name == "game_open" || name == "game_running" || name == "game_present" || name == "game_key" || name == "game_close" || name == "ui_form" || name == "https_get" || name == "net_connect" || name == "net_send" || name == "net_shutdown" || name == "net_recv" || name == "net_close" || name == "clock_ms" || name == "clock_ns" || name == "clock_unix" || name == "sleep_ms" || name == "osalloc" || name == "readbyte" || name == "file_open" || name == "file_chunk_read" || name == "file_chunk_write" || name == "file_close" || name == "source_path" || name == "file_kind" || name == "file_size" || name == "directory_entries" || name == "delete_file" || name == "create_dir" || name == "remove_dir" || name == "vault_publish" || name == "vault_sync_dir" {
			key += ":" + a.target
		}
		a.emitLibertyTemplate(name, key)
	}
}

func (a *asm) emitLibertyTemplate(name, key string) {
	t, ok := libertyCode[key]
	if !ok {
		die("missing runtime %s", key)
	}
	a.label(name)
	if name == "game_close" && a.needed("gl_state") {
		a.call("gl_close")
	}
	base := len(a.b)
	a.b = append(a.b, t.code...)
	for _, r := range t.reloc {
		a.addFix(fix{base + r.at, r.label})
	}
}

type nativeTemplate struct {
	code  []byte
	reloc []fix
}
