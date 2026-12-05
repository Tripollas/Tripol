# PROCESS R2 · Referencia nativa / Native reference

Prepara el catálogo con `python compiler/development_stdlib.py /ruta/stdlib --modules process`. Compila con `tripc build ejemplo.tri --stdlib /ruta/stdlib`. / Stage the native catalog with the development library script and pass it to the native compiler with `--stdlib`.

La API publicada de v0.31 conserva `id`, `platform` y `exit`. La biblioteca se compila con el compilador y el lanzador nativos de la misma revisión usando el módulo de `compiler/process-r2` como reemplazo temporal en un árbol de bibliotecas. / The published v0.31 API retains `id`, `platform`, and `exit`. The module uses the matching native compiler and launcher and the module in `compiler/process-r2` as an overlay in a temporary library tree.

Incluido por defecto en el paquete nativo desde 0.32.0, también en 0.33.0. Solo necesitas preparar el catálogo aparte si compilas desde el código fuente. / Bundled by default since native 0.32.0, including 0.33.0. Stage a separate catalog only when building from source.

## Ejecución / Execution

```tripol
import tripol.process

result = process.run("git", args: list(["--version"]), timeout: 5000)
show result.output
show result.exit_code
show result.success
```

`run` espera el resultado. `start` inicia un proceso en segundo plano y devuelve su PID y un identificador administrado. `command` prepara argumentos, directorio, timeout y variables de entorno. Los nombres simples se buscan en entradas absolutas de PATH. Las rutas explícitas se resuelven desde el directorio del llamador. Los argumentos se pasan directamente, con el escapado de Windows cuando corresponde. / `run` waits for the result. `start` starts a background process and returns its PID and a managed handle. `command` configures arguments, working directory, timeout, and environment variables. Bare executable names use absolute PATH entries. Explicit paths resolve from the caller's directory. Arguments are passed directly, with Windows command-line quoting when applicable.

```tripol
cmd = process.command("git")
cmd.arguments(list(["status", "--short"]))
cmd.environment("GIT_OPTIONAL_LOCKS", "0")
cmd.directory(".")
cmd.timeout(3000)
app = cmd.start()
show app.pid
result = app.wait()
show result.stderr
```

## Salida y ciclo de vida / Streams and lifecycle

- `running`, `elapsed` y `exit_code` consultan el hijo directo. `read` y `read_error` extraen texto disponible de stdout y stderr. `wait` drena ambos canales y permite avanzar al planificador cooperativo de TRIPOL. / `running`, `elapsed`, and `exit_code` query the direct child. `read` and `read_error` consume available text from stdout and stderr. `wait` drains both streams and advances the cooperative TRIPOL scheduler.
- `terminate` solicita terminar al hijo y al árbol cuando se activó `tree()`. `close` libera el identificador y termina un hijo activo. Tanto `wait` como `close` permiten reutilizar la capacidad de 64 identificadores por lanzador. / `terminate` requests termination of the child and of its tree when `tree()` is enabled. `close` releases the handle and terminates a live child. Either `wait` or `close` reclaims one of the launcher's 64 handle slots.
- El resultado conserva hasta 65.535 bytes por canal, con `truncated` cuando se excede. El estado usa `-1` para timeout, `-2` durante ejecución, `-3` para errores de preparación o transporte y `-4` para terminación solicitada. / The result stores up to 65,535 bytes per stream and sets `truncated` when exceeded. Status is `-1` for timeouts, `-2` while running, `-3` for setup or transport errors, and `-4` for requested termination.
- Los plazos se aplican al consultar o esperar el proceso. Usa `write` o `write_hex` para enviar datos y `close_stdin()` para indicar el fin de la entrada. `sample()` consulta el tiempo de CPU y la memoria residente del hijo administrado. / Deadlines are enforced when polling or waiting. Use `write` or `write_hex` to send data, then `close_stdin()` to signal end of input. `sample()` reports CPU time and resident memory for the managed child.

## Proceso actual / Current process

`id`, `platform`, `exit`, `supported`, `is_windows`, `is_linux`, `executable`, `cwd`, `argc`, `arg`, `args` y `env`. Los argumentos excluyen argv[0]. / Arguments exclude argv[0]. `run_inherited` conserva la ejecución directa con los streams heredados y una ruta explícita. / `run_inherited` retains direct execution with inherited streams and an explicit executable path.

## Pruebas / Tests

```sh
python compiler/test_process_r2.py /path/to/tripc /path/to/tripol-net-run
```

La prueba incluye simultaneidad, argumentos y rutas Unicode, overrides de entorno, PATH, ambos canales, timeout, terminación y captura saturada en los cuatro perfiles. / The test covers concurrent execution, Unicode arguments and paths, environment overrides, PATH resolution, both streams, timeouts, termination, and bounded capture in all four profiles.

## Árboles, salida binaria y tareas / Process trees, binary output, and tasks

Activa `command.tree()` antes de iniciar para incluir a los descendientes al terminar el proceso. En Windows se usa un Job Object. En Linux se supervisa el grupo POSIX del proceso, del que un descendiente puede salir si crea su propia sesión o grupo. `run_async()` arranca el proceso y devuelve una tarea que se resuelve con `await`. / Use `command.tree()` to supervise descendants. Windows uses a Job Object. Linux supervises the process group and descendants can leave it by creating another group or session. `run_async()` starts the child and returns a task yielding the result.

`run_binary()` y `child.wait_binary()` conservan stdout y stderr como hexadecimal, incluidos los bytes NUL y los UTF-8 inválidos. El resultado indica si se truncó alguno de los flujos al alcanzar 32.767 bytes por flujo. `read_hex` y `read_error_hex` permiten leer por fragmentos. / Binary collection preserves stdout and stderr as hex, including NUL and invalid UTF-8. Capture reports truncation at 32,767 bytes per stream. Incremental hex readers return chunks.

<!-- Generated development signatures -->

## Firmas públicas / Public signatures

- `func id() ->int`
- `func platform() ->string`
- `func exit(code=0) ->int`
- `func supported() ->bool`
- `func is_windows() ->bool`
- `func is_linux() ->bool`
- `func executable() ->string`
- `func cwd() ->string`
- `func argc() ->int`
- `func arg(index:int,fallback="") ->string`
- `func args() ->string_list`
- `func env(name:string) ->string`
- `func run_inherited(path:string) ->int`
- `func ProcessResult.ok(self:ProcessResult) ->bool`
- `func ProcessResult.failed(self:ProcessResult) ->bool`
- `func ProcessResult.timed_out(self:ProcessResult) ->bool`
- `func ChildProcess.write_hex(self:ChildProcess,hex:string) ->ProcessWrite`
- `func ChildProcess.write(self:ChildProcess,value:string) ->ProcessWrite`
- `func ChildProcess.close_stdin(self:ChildProcess) ->bool`
- `func ChildProcess.read(self:ChildProcess) ->string`
- `func ChildProcess.read_error(self:ChildProcess) ->string`
- `func ChildProcess.running(self:ChildProcess) ->bool`
- `func ChildProcess.sample(self:ChildProcess) ->ProcessSample`
- `func ChildProcess.elapsed(self:ChildProcess) ->int`
- `func ChildProcess.exit_code(self:ChildProcess) ->int`
- `func ChildProcess.terminate(self:ChildProcess) ->bool`
- `func ChildProcess.close(self:ChildProcess) ->int`
- `func ChildProcess.result(self:ChildProcess) ->ProcessResult`
- `func ChildProcess.wait(self:ChildProcess) ->ProcessResult`
- `func command(path:string) ->ProcessCommand`
- `func ProcessCommand.directory(self:ProcessCommand,path:string) ->bool`
- `func ProcessCommand.timeout(self:ProcessCommand,milliseconds:int) ->bool`
- `func ProcessCommand.arguments(self:ProcessCommand,values:string_list) ->bool`
- `func ProcessCommand.environment(self:ProcessCommand,name:string,value:string) ->bool`
- `func ProcessCommand.inherit_environment(self:ProcessCommand,enabled=true) ->bool`
- `func ProcessCommand.tree(self:ProcessCommand,enabled=true) ->bool`
- `func ProcessCommand.start(self:ProcessCommand) ->ChildProcess`
- `func ProcessCommand.run(self:ProcessCommand) ->ProcessResult`
- `func start(path:string,args:string_list,directory=".",timeout=10000) ->ChildProcess`
- `func start(path:string,directory=".",timeout=10000) ->ChildProcess`
- `func run(path:string,args:string_list,directory=".",timeout=10000) ->ProcessResult`
- `func run(path:string,directory=".",timeout=10000) ->ProcessResult`
- `func capture(path:string,directory=".",timeout=10000) ->ProcessResult`
- `func ProcessCommand.run_async(self:ProcessCommand) ->task[ProcessResult]`
- `func BinaryProcessResult.ok(self:BinaryProcessResult) ->bool`
- `func ChildProcess.read_hex(self:ChildProcess) ->string`
- `func ChildProcess.read_error_hex(self:ChildProcess) ->string`
- `func ChildProcess.wait_binary(self:ChildProcess) ->BinaryProcessResult`
- `func ProcessCommand.run_binary(self:ProcessCommand) ->BinaryProcessResult`
