# FILES R2 — Referencia nativa / Native reference

**47 functions · 33 methods · 80 API entries.** The five original functions remain unchanged. This API is included in native releases from 0.32.0 onward, including 0.33.0; it is not part of the historical 0.31.0 package.

**47 funciones · 33 métodos.** Las cinco funciones anteriores mantienen sus firmas. Esta API está incluida en las versiones nativas desde 0.32.0, incluida 0.33.0.
## Quick start / Inicio rápido

```tripol
import tripol.files

dir = files.directory("Backups")
if dir.create() {
    file = dir.file("notes.txt")
    file.write("Hello")
    file.append("\nTRIPOL")
    show file.read()
    show file.info().size
}
```

## Reading and writing / Lectura y escritura

- `func create_text(path:string,content:string)->bool`
- `func read_or(path:string,fallback:string="")->string`
- `func first_line(path:string)->string`
- `func line_count(path:string)->int`
- `func contains_text(path:string,needle:string)->bool`
- `func read(path:string) -> string`
- `func write(path:string, content:string) -> int`
- `func append(path:string, content:string) -> int`
- `func write_line(path:string, content:string) -> int`
- `func append_line(path:string, content:string) -> int`
- `func read_lines(path:string)->string_list`
- `func write_lines(path:string,lines:string_list)->int`
- `func append_lines(path:string,lines:string_list)->int`


Text lengths are UTF-8 bytes. Whole-file operations retain the original text limit. Line writes use LF; reads recognize LF, CR and CRLF without an extra trailing empty line. / La longitud se mide en bytes UTF-8. Se conservan los límites originales. Escritura LF; lectura LF, CR y CRLF.

## File management / Gestión de archivos

- `func create(path:string)->bool`
- `func clear(path:string)->bool`
- `func delete(path:string)->bool`
- `func copy(source:string,destination:string,replace=false)->int`
- `func move(source:string,destination:string,replace=false)->int`
- `func rename(path:string,name:string,replace=false)->int`


Creation is exclusive. Copy is limited to 65,536 bytes; move and rename are same-directory only. Copy/move/rename never overwrite by default. They return the publication status below. / Creación exclusiva, copia de hasta 65.536 bytes, movimiento dentro del mismo directorio. No se sobrescribe por defecto.

```tripol
import tripol.files
if files.is_file("notes.txt") {
    show files.copy("notes.txt", "backup.txt")
}
```

## Directories / Directorios

- `func entry_count(path:string)->int`
- `func is_empty_dir(path:string)->bool`
- `func find_prefix(path:string,prefix:string)->string_list`
- `func find_suffix(path:string,suffix:string)->string_list`
- `func list_info(path:string)->list[FileInfo]`
- `func mkdir(path:string)->bool`
- `func ensure_dir(path:string)->bool`
- `func rmdir(path:string)->bool`
- `func entries(path:string)->string_list`
- `func list_files(path:string)->string_list`
- `func list_dirs(path:string)->string_list`
- `func find_extension(path:string,extension:string)->string_list`


Creation is single-level, removal requires an empty directory; entries are names in OS order. The extension filter is case-sensitive. Missing/non-directory paths return empty lists. / Creación de un nivel, eliminación de carpetas vacías, nombres en orden del sistema. Filtro de extensión sensible a mayúsculas.

## Metadata / Metadatos

- `func is_empty(path:string)->bool`
- `func kind(path:string)->int`
- `func exists(path:string)->bool`
- `func is_file(path:string)->bool`
- `func is_dir(path:string)->bool`
- `func is_special(path:string)->bool`
- `func size(path:string)->int`
- `func info(path:string)->FileInfo`


Size is an int64 count from OS metadata without reading content, or -1 if unavailable/not a regular file. Kind: 0 missing/inaccessible, 1 directory, 2 regular file, 3 other, 4 Windows directory reparse point. FileInfo fields: path, name, extension, kind, size, exists, is_file, is_dir. / Tamaño int64 sin leer contenido; -1 si no está disponible. kind identifica el tipo. 

## Binary files / Archivos binarios

- `func read_binary(path:string,limit=65536)->ints`
- `func write_binary(path:string,data:ints)->int`
- `func create_binary(path:string,data:ints)->bool`


Byte arrays contain values 0–255, maximum 65,536 bytes; reading rejects oversized files. / Arreglos de bytes de hasta 65.536 bytes; no se trunca la lectura.

## Atomic publication / Escritura atómica

- `func write_lines_atomic(path:string,lines:string_list,replace=true)->int`
- `func write_binary_atomic(path:string,data:ints,replace=true)->int`
- `func write_atomic(path:string,content:string,replace=true)->int`


Exclusive sibling staging, flush and native rename. Status 0 = not published; 1 = published/flushed; 2 = published with directory sync failure. Atomic replacement can change permissions and metadata. / Archivo temporal exclusivo, sincronización y publicación nativa. 0 = no publicado; 1 = publicado y sincronizado; 2 = publicado con fallo de sincronización del directorio.

## File objects / Objetos de archivo

- `func File.create_text(self:File,content:string)->bool`
- `func File.read_or(self:File,fallback:string="")->string`
- `func File.first_line(self:File)->string`
- `func File.line_count(self:File)->int`
- `func File.contains_text(self:File,needle:string)->bool`
- `func File.is_empty(self:File)->bool`
- `func File.append_lines(self:File,lines:string_list)->int`
- `func file(path:string)->File`
- `func File.read(self:File)->string`
- `func File.write(self:File,content:string)->int`
- `func File.append(self:File,content:string)->int`
- `func File.read_lines(self:File)->string_list`
- `func File.write_lines(self:File,lines:string_list)->int`
- `func File.read_binary(self:File,limit=65536)->ints`
- `func File.write_binary(self:File,data:ints)->int`
- `func File.write_atomic(self:File,content:string,replace=true)->int`
- `func File.create(self:File)->bool`
- `func File.exists(self:File)->bool`
- `func File.size(self:File)->int`
- `func File.info(self:File)->FileInfo`
- `func File.clear(self:File)->bool`
- `func File.delete(self:File)->bool`
- `func File.copy_to(self:File,destination:string,replace=false)->int`
- `func File.move_to(self:File,destination:string,replace=false)->int`


File is a path reference, not a persistent OS handle; no close required. move_to updates the path after publication. / Referencia a una ruta, no un descriptor abierto.

## Directory objects / Objetos de directorio

- `func Directory.count(self:Directory)->int`
- `func Directory.info(self:Directory)->list[FileInfo]`
- `func directory(path:string)->Directory`
- `func Directory.exists(self:Directory)->bool`
- `func Directory.create(self:Directory)->bool`
- `func Directory.entries(self:Directory)->string_list`
- `func Directory.files(self:Directory)->string_list`
- `func Directory.directories(self:Directory)->string_list`
- `func Directory.find(self:Directory,extension:string)->string_list`
- `func Directory.remove(self:Directory)->bool`
- `func Directory.file(self:Directory,name:string)->File`



## Additional queries / Consultas adicionales

```tripol
import tripol.files

folder=files.directory("Backups")
if folder.exists() {
    show folder.count()
    rows=folder.info()
    for row in rows {
        show row.name, row.size
    }
}
```

`read_or` supplies a fallback only for nonregular/unavailable paths; it does not catch all I/O failures. `first_line` and `line_count` still use bounded whole-file reads. Directory queries are nonrecursive, return names in OS order, use case-sensitive filters, and `entry_count` returns -1 for non-directory paths. `list_info` returns typed metadata snapshots for direct entries, including special nodes, without reading contents.

`read_or` ofrece un valor alternativo para rutas no regulares/no disponibles; no intercepta todos los errores de E/S. Las consultas de líneas conservan los límites de lectura. Las consultas de directorios no son recursivas; el recuento devuelve -1 si no es directorio y los filtros distinguen mayúsculas. `list_info` devuelve metadatos tipados.

## Limits and validation / Límites y validación

Legacy native I/O failures can terminate the process; filesystem preflight checks are not a sandbox or race-free path protection. Final special nodes are excluded by metadata and destructive helpers, but parent paths must be trusted. Windows inherits existing ANSI/code-page path handling; full Unicode path parity is not yet established. A failed legacy staging write can leave a temporary file. No persistent handles, streaming for multi-GB copies, recursive walking, timestamp/permission manipulation, watcher or genuinely asynchronous filesystem I/O yet.

Las comprobaciones previas no sustituyen una frontera de seguridad. Los fallos de E/S heredados pueden finalizar el proceso. Las rutas de Windows mantienen las limitaciones de la API ANSI. Quedan pendientes handles persistentes, streaming, operaciones recursivas, fechas/permisos, vigilancia y E/S asíncrona.

The new CI fixture exercises both native platforms and all four profiles, including metadata for a sparse 5 GiB file, no-overwrite publication and Linux symlink rejection. The released website/catalog stays on the published API until validation and release.
