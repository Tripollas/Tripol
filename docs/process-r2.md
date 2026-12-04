# PROCESS R2 — native development candidate / Candidata nativa

The published `stdlib/process.tri` keeps the original three signatures. The extended candidate lives at `compiler/process-r2/process.tri`, to avoid exposing compiler-only intrinsics to the Go bootstrap or the released WebAssembly reference. It is not installed as part of the public standard library. / La API publicada mantiene las tres firmas originales; la candidata no forma parte todavía de la biblioteca instalada.

## Execution / Ejecución
```tripol
import tripol.process
result=process.run("./worker",timeout=5000)
show result.output,result.exit_code,result.success
```
Candidate functions: `run`, `capture`, `run_inherited`, `start`, `command`. Explicit trusted executable paths only. No shell, no PATH search, no child argv yet.

## Process management and output / Gestión y salida
```tripol
app=process.start("./worker")
while app.running() {
    show app.read()
    sleep_ms(10)
}
result=app.wait()
show result.exit_code
```
`ChildProcess.running()`, `read()`, `elapsed()`, `exit_code()`, `close()`, `result()`, `wait()`. Only one live child slot per parent; starting a second returns code -3. Read is nonblocking and consumes combined stdout/stderr; accumulated text is bounded to 65535 bytes. Close releases the slot and requests termination of the direct child if still running; it is not a process-tree kill or a confirmed graceful shutdown. Always call wait or close. Timeout is enforced by wait, not by a background timer. Result codes: -1 timeout, -2 still pending, -3 invalid/start/wait failure, -4 closed before completion. No binary capture (NUL bytes are replaced by the native reader).

## Current process / Proceso actual
`id`, `platform`, `exit`, `supported`, `is_windows`, `is_linux`, `executable`, `cwd`, `argc`, `arg`, `args`, `env`. Arguments exclude argv[0], use zero-based indices and existing native Windows encoding. Missing environment values return empty text.

## Configuration / Configuración
```tripol
cmd=process.command("./worker")
cmd.directory(".")
cmd.timeout(5000)
result=cmd.run()
show result.output
```
Methods: `directory`, `timeout`, `start`, `run`. No custom environment or child argument configuration yet.

## Validation / Validación
Compile a new native tripc from the same revision, then run `python compiler/test_process_r2.py PATH_TO_TRIPC` on Windows and Linux. The test overlays a temporary standard library and covers four native profiles. The released API and its documentation remain unchanged; this candidate must pass native and reference/bootstrapping integration before promotion.

## Target 60-entry inventory (proposal, not implemented API)
| Section | Proposed API |
|---|---|
| Process execution (8) | run, start, command, capture, run_inherited, find_executable, exists_executable, shell (explicit opt-in only) |
| Process management (10) | running, wait, terminate, kill, exit_code, children, close, result, wait_for, detach |
| Input & output (8) | read, read_line, read_error, write, close_stdin, on_output, on_error, redirect |
| Process information (10) | id, platform, executable, cwd, argc, arg, args, list, find, info |
| Environment & configuration (8) | env, set_env, unset_env, directory, timeout, command args, command env, inherit_env |
| Asynchronous execution (8) | run_async, start_async, wait_async, cancel, join, join_all, race, done |
| Process monitoring (8) | cpu, memory, children_count, elapsed, started_at, sample, watch, snapshot |

Remaining work requires a real multi-handle native backend, safe argv construction on both platforms, independent pipes, environment blocks, OS enumeration and monitoring, cancellation and scheduler integration. The proposed APIs are not claimed to exist. Keep native-only examples out of the browser runtime.
