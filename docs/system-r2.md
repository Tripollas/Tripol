# SYSTEM R2 · Referencia nativa / Native reference

Prepara el catálogo con `python compiler/development_stdlib.py /ruta/stdlib --modules system`. Compila con `tripc build ejemplo.tri --stdlib /ruta/stdlib`. / Stage the native catalog with the development library script and pass it to the native compiler with `--stdlib`.

Compila con la biblioteca `compiler/system-r2/extension.tri` como reemplazo en un árbol temporal de bibliotecas. Ejecuta con `tripol-net-run` de la misma revisión. La referencia pública v0.31 conserva su API. / Build with the native `compiler/system-r2/extension.tri` overlaid onto a temporary library tree. Run with the matching `tripol-net-run`. The public v0.31 reference retains its API.

Incluido por defecto en el paquete nativo desde 0.32.0, también en 0.33.0. Solo necesitas preparar el catálogo aparte si compilas desde el código fuente. / Bundled by default since native 0.32.0, including 0.33.0. Stage a separate catalog only when building from source.

## Identidad y directorios / Identity and directories

`os()` identifica la plataforma de ejecución. `identity()` devuelve el nombre del equipo, usuario, versión del sistema, directorio personal y temporal. Las funciones `hostname()`, `username()`, `os_version()`, `home_dir()` y `temp_dir()` exponen cada dato. `cwd()`, `executable()` y `env(name)` consultan el proceso actual. / `os()` identifies the runtime platform. `identity()` returns the hostname, user, OS version, home, and temporary directory. The corresponding functions expose each value. `cwd()`, `executable()`, and `env(name)` query the current process.

## Procesador y memoria / CPU and memory

```tripol
import tripol.system

show system.os(), system.hostname(), system.username()
cpu = system.cpu()
if cpu.valid() {
    show cpu.cores, cpu.usage
}
ram = system.ram()
if ram.valid() {
    show ram.total, ram.available
}
show system.uptime()
```

`cpu(sample_ms: 100)` calcula el porcentaje ocupado a partir de dos lecturas de los contadores del sistema. El intervalo admite 10–1.000 ms y la consulta espera esa duración. Windows usa el grupo de procesadores disponible en GetSystemTimes para medir la ocupación y cuenta todos los grupos para los procesadores lógicos. `ram()` devuelve bytes de memoria física del sistema, `used()` deriva los bytes ocupados y `usage()` devuelve el porcentaje. `uptime()` devuelve segundos desde el arranque. / `cpu(sample_ms: 100)` measures busy percentage across two OS counter reads. Sampling accepts 10–1,000 ms and blocks for that interval. Windows samples the processor group reported by GetSystemTimes and counts logical processors across all groups. `ram()` reports physical memory in bytes, `used()` derives busy bytes, and `usage()` reports percent. `uptime()` returns seconds since boot.

## Discos / Disks

```tripol
volumes = system.disks()
for disk in volumes {
    show disk.name, disk.mount, disk.total, disk.free
}
```

`disks()` devuelve una lista de `Disk` con sistema de archivos, capacidad, espacio libre y espacio disponible para el usuario. En Windows consulta volúmenes fijos locales. En Linux incluye el montaje raíz y los montajes bajo `/dev/`. Los valores faltantes se representan con texto vacío, lista vacía o `-1`. Los registros de CPU y RAM proporcionan `valid()`. / `disks()` returns a list of `Disk` records with filesystem, capacity, free, and user-available space. Windows queries local fixed volumes. Linux includes the root mount and mounts backed by `/dev/`. Missing values use empty text, an empty list, or `-1`. CPU and RAM records expose `valid()`.

## Inventario de hardware / Hardware inventory

`hardware()` expone el proveedor y modelo de CPU x86-64, núcleos lógicos, tamaño de página y disponibilidad de AES, SSE4.2 y AVX2. `memory_details()` añade datos del intercambio o límite de compromiso y memoria en caché según la plataforma. `disk_space(path)` mide la unidad o filesystem que contiene la ruta, con espacio disponible para el llamador. / `hardware()` provides the x86-64 CPU vendor, model, logical cores, page size, and enabled instruction sets. `memory_details()` adds platform-specific swap or commit data and caching information. `disk_space(path)` measures the volume that contains a path, including bytes available to the caller.

<!-- Generated development signatures -->

## Firmas públicas / Public signatures

- `func platform() -> string`
- `func architecture() -> string`
- `func compiler() -> string`
- `func is_windows() -> bool`
- `func is_linux() -> bool`
- `func os() ->string`
- `func env(name:string) ->string`
- `func cwd() ->string`
- `func executable() ->string`
- `func identity() ->Identity`
- `func hostname() ->string`
- `func username() ->string`
- `func os_version() ->string`
- `func temp_dir() ->string`
- `func home_dir() ->string`
- `func uptime() ->int`
- `func CpuInfo.valid(self:CpuInfo) ->bool`
- `func cpu(sample_ms=100) ->CpuInfo`
- `func RamInfo.valid(self:RamInfo) ->bool`
- `func RamInfo.used(self:RamInfo) ->int`
- `func RamInfo.usage(self:RamInfo) ->float`
- `func ram() ->RamInfo`
- `func Disk.used(self:Disk) ->int`
- `func disks() ->list[Disk]`
- `func hardware() ->Hardware`
- `func memory_details() ->MemoryDetails`
- `func disk_space(path:string) ->Disk`
