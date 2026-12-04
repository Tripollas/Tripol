# PROCESS R2 — Development preview / Vista previa de desarrollo

Candidate for TRIPOL 0.32; the three original signatures remain unchanged. This is not part of the published 0.31.0 package. / Candidata a TRIPOL 0.32; las tres firmas originales se conservan.

## Current process / Proceso actual

```tripol
import tripol.process

show process.id()
show process.platform()
show process.executable()
show process.cwd()
```

- `id()->int`, `platform()->string`, `exit(code=0)->int` (existing API)
- `supported()->bool`, `is_windows()->bool`, `is_linux()->bool`
- `executable()->string`, `cwd()->string`

## Arguments and environment / Argumentos y entorno

```tripol
import tripol.process

name=process.arg(0,"world")
show "Hello, "+name
for value in process.args() {show value}
```

- `argc()->int`, `arg(index:int,fallback="")->string`, `args()->string_list`
- `env(name:string)->string`

Arguments are zero-based, exclude the program name and preserve empty arguments. Missing indices return the fallback. Windows arguments use the current native ANSI conversion; unsupported characters can be rejected. Environment lookup retains the existing empty/missing-value behavior. / Argumentos desde cero, sin el nombre del ejecutable. Se mantienen las limitaciones de codificación del runtime y de la consulta del entorno.

## Child execution / Ejecución de procesos hijos

```tripol
import tripol.process

code=process.run("./worker")
show code

result=process.capture("./worker",directory=".",timeout=5000)
if result.ok() {
    show result.output
} else if result.timed_out() {
    show "Timed out"
} else {
    show result.code
}
```

Use an explicit trusted native executable path (on Windows, e.g. `worker.exe`). No shell or PATH search is performed, and the child receives no extra arguments. `run` blocks, inherits standard handles and has no timeout. `capture` resolves the executable relative to the parent first, selects a child working directory, closes stdin, merges stdout/stderr and bounds retained output to 65,535 bytes. The timeout is in milliseconds (1–3,600,000); it supervises the direct child only, not its descendants. Output is text, not binary. Only one synchronous capture at a time is supported.

Usar rutas explícitas de ejecutables de confianza. No se ejecuta un intérprete de comandos, no se busca en PATH y no se pasan argumentos al hijo. `run` es bloqueante. `capture` combina stdout y stderr, cierra stdin, limita el texto a 65.535 bytes y supervisa únicamente al hijo directo. No es un entorno aislado ni un gestor de árboles de procesos.

- `run(path:string)->int`: OS exit status; native failure codes 125/126 can overlap with child exit codes.
- `capture(path:string,directory=".",timeout=10000)->ProcessResult`: code -1 for timeout, -3 for invalid input/start/wait failure, otherwise native exit status.
- `ProcessResult`: `code`, `output`, `truncated`, `duration_ms`; methods `ok()`, `timed_out()`, `failed()`.

## Scope / Alcance

14 public functions, 3 methods. Native Windows/Linux x86-64 candidate; no browser process launching. Argument vectors for child processes, separate stdout/stderr, streaming, parallel handles, environment mutation and process-tree termination are not implemented in this candidate. CI runs the native regression script on all four profiles; the development API is not a release claim.
