"""Compile a C shared library and call it from the standalone TRIPOL compiler."""

import argparse
import json
import os
from pathlib import Path
import platform
import subprocess
import tempfile

from bootstrap import invoke, run


LIBRARY = r'''
#include <stdint.h>
#include <stdbool.h>
#include <string.h>

#ifdef _WIN32
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#define API __declspec(dllexport)
#else
#include <pthread.h>
#define API __attribute__((visibility("default")))
#endif

static int64_t counter;

API double mixed(int32_t a, double b, int8_t c, float d, uint16_t e,
                 double f, uint32_t g, float h, int64_t i, double j,
                 uint64_t k, double l, int16_t m, double n,
                 uint8_t o, double p, float q) {
    return a + b * 2 + c * 3 + d * 4 + e * 5 + f * 6 + g * 7 + h * 8 +
           i * 9 + j * 10 + k * 11 + l * 12 + m * 13 + n * 14 +
           o * 15 + p * 16 + q * 17;
}
API float fraction(double x, int16_t y) { return (float) (x + y); }
API bool unicode_text(const char* name) { return strcmp(name, "Ni\xc3\xb1o") == 0; }
static const uint16_t utf16_greeting[] = { 0x004e, 0x0069, 0x00f1, 0x006f, 0x6771, 0xd83d, 0xde80, 0 };
static const uint16_t utf16_invalid[] = { 0xd83d, 0x41, 0 };
API bool check_utf16(const uint16_t* value) {
    return memcmp(value, utf16_greeting, sizeof utf16_greeting) == 0;
}
API const uint16_t* greeting(void) { return utf16_greeting; }
API const uint16_t* broken_utf16(void) { return utf16_invalid; }
API void store(int64_t n) { counter = n; }
API int64_t read_counter(void) { return counter; }
API int8_t negative(void) { return -9; }
API uint32_t wide(void) { return UINT32_C(4000000000); }
API void* handle(void) { return &counter; }
API int64_t read_pointer(const int64_t* p) { return *p; }
struct Point { int32_t x; double y; };
static struct Point point = { 4, 6.5 };
API const struct Point* point_handle(void) { return &point; }
API double point_sum(const struct Point* p) { return p->x + p->y; }

typedef int64_t (*Unary)(int64_t);
typedef int64_t (*Binary)(intptr_t, int64_t);
typedef float (*MixedCallback)(int32_t, float, int64_t, double, int16_t, float, uint8_t);
API float callback_mixed(MixedCallback fn) { return fn(-3, 1.5f, 5, 2.75, -7, 3.25f, 11); }
API int64_t callback_twice(Unary fn) {
    int64_t first = fn(3);
    return first * 10 + fn(4);
}
API int64_t callback_nested(Binary fn, intptr_t symbol) { return fn(symbol, 7); }
API int64_t increment(int64_t value) { return value + 1; }

struct Worker { Unary fn; int64_t result; };
#ifdef _WIN32
static DWORD WINAPI foreign_call(void* context) {
#else
static void* foreign_call(void* context) {
#endif
    struct Worker* worker = context;
    worker->result = worker->fn(3);
    return 0;
}
API int64_t callback_other_thread(Unary fn) {
    struct Worker worker = { fn, -1 };
#ifdef _WIN32
    HANDLE thread = CreateThread(NULL, 0, foreign_call, &worker, 0, NULL);
    if (!thread) return -2;
    WaitForSingleObject(thread, INFINITE);
    CloseHandle(thread);
#else
    pthread_t thread;
    if (pthread_create(&thread, NULL, foreign_call, &worker) != 0) return -2;
    pthread_join(thread, NULL);
#endif
    return worker.result;
}
'''


def verify(compiler, cc):
    host = platform.system().lower()
    suffix = ".dll" if host == "windows" else ".so"
    extension = ".exe" if host == "windows" else ""
    with tempfile.TemporaryDirectory(prefix="tripol-ffi-") as folder:
        directory = Path(folder).resolve()
        source = directory / "native.c"
        library = directory / ("c-bibliotéca" + suffix)
        # MinGW's GCC accepts the runner's code page in paths. Rename the
        # finished library separately and exercise UTF-8 in the FFI loader.
        scratch = directory / ("native" + suffix)
        source.write_text(LIBRARY, encoding="ascii")
        flags = [] if host == "windows" else ["-fPIC", "-fvisibility=hidden", "-pthread"]
        tool_env = dict(os.environ)
        if host == "windows" and Path(cc).is_absolute():
            # GCC runs compiler and linker subprocesses that import UCRT64
            # DLLs. The generated TRIPOL executable is tested separately.
            tool_env["PATH"] = str(Path(cc).parent) + os.pathsep + tool_env.get("PATH", "")
        subprocess.run([cc, "-shared", "-O2", *flags, source, "-o", scratch], check=True, timeout=30, env=tool_env)
        scratch.rename(library)
        program = directory / "calls.tri"
        program.write_text(f'''
func mixed_callback(a:int,b:float,c:int,d:float,e:int,f:float,g:int)->float {{
    return float(a+c+e+g)+b*2.0+d*4.0+f*6.0
}}
func twice(n:int)->int {{return n*2}}
func fails(n:int)->int {{if n>0 {{throw 173}};return n}}
func nested(symbol:int,n:int)->int {{return ffi_call(symbol,"i64(i64)",n)*2}}
assert ffi_open("native{suffix}")==0,"relative path"
assert ffi_open({json.dumps(str(scratch))})==0,"load error"
lib=ffi_open({json.dumps(str(library), ensure_ascii=False)})
assert lib!=0,"absolute UTF-8 library path"
assert ffi_symbol(lib,"missing")==0,"symbol error"
mix=ffi_symbol(lib,"mixed")
value=ffi_call(mix,"f64(i32, f64,i8,f32,u16,f64,u32,f32,i64,f64,u64,f64,i16,f64,u8,f64,f32)", -1,2.5,-3,4.25,5,6.5,7,8.25,9,10.5,11,12.5,-13,14.5,15,16.5,17.25)
show value
assert ffi_call(ffi_symbol(lib,"fraction"),"f32(f64,i16)",12.25,-5)==7.25,"C float"
assert ffi_call(ffi_symbol(lib,"unicode_text"),"bool(utf8)","Niño"),"UTF-8 parameter"
assert ffi_call(ffi_symbol(lib,"check_utf16"),"bool(utf16)","Niño東🚀"),"UTF-16 argument"
greeting=ffi_call(ffi_symbol(lib,"greeting"),"ptr()")
assert ffi_read_utf16(greeting,7)=="Niño東🚀","UTF-16 reply"
assert ffi_read_utf16(0,0)=="","empty UTF-16 buffer"
invalid=ffi_call(ffi_symbol(lib,"broken_utf16"),"ptr()")
try {{show ffi_read_utf16(invalid,2);assert false}} catch code {{assert code==130}}
try {{show ffi_read_utf16(greeting,6);assert false}} catch code {{assert code==130}}
try {{show ffi_read_utf16(greeting,8);assert false}} catch code {{assert code==130}}
try {{show ffi_read_utf16(0,1);assert false}} catch code {{assert code==130}}
ffi_call(ffi_symbol(lib,"store"),"void(i64)",71)
assert ffi_call(ffi_symbol(lib,"read_counter"),"i64()")==71,"void and nullary"
assert ffi_call(ffi_symbol(lib,"negative"),"i8()")==-9,"signed result"
assert ffi_call(ffi_symbol(lib,"wide"),"u32()")==4000000000,"unsigned result"
ptr=ffi_call(ffi_symbol(lib,"handle"),"ptr()")
assert ffi_call(ffi_symbol(lib,"read_pointer"),"i64(ptr)",ptr)==71,"pointer roundtrip"
point=ffi_call(ffi_symbol(lib,"point_handle"),"ptr()")
assert ffi_call(ffi_symbol(lib,"point_sum"),"f64(ptr)",point)==10.5,"opaque C struct by reference"
mixed_cb=ffi_callback(&mixed_callback,"f32(i32,f32,i64,f64,i16,f32,u8)")
assert ffi_call(ffi_symbol(lib,"callback_mixed"),"f32(ptr)",mixed_cb)==39.5,"mixed C callback"
binary_cb=ffi_callback(&nested,"i64(ptr,i64)")
assert ffi_call(ffi_symbol(lib,"callback_nested"),"i64(ptr,ptr)",binary_cb,ffi_symbol(lib,"increment"))==16,"nested foreign call"
loop=ffi_symbol(lib,"callback_twice")
fail_cb=ffi_callback(&fails,"i64(i64)")
try {{show ffi_call(loop,"i64(ptr)",fail_cb);assert false}} catch code {{assert code==173,"callback exception"}}
unary_cb=ffi_callback(&twice,"i64(i64)")
assert ffi_call(loop,"i64(ptr)",unary_cb)==68,"callback after exception"
assert ffi_call(ffi_symbol(lib,"callback_other_thread"),"i64(ptr)",fail_cb)==0,"foreign-thread callback rejected"
try {{show ffi_call(0,"i64()");assert false}} catch code {{assert code==129}}
assert ffi_close(lib),"release"
assert not ffi_close(0),"zero handle"
show "C ABI verified"
''', encoding="utf-8")
        # Build the same source to each object format. Execute the host image
        # without a shell, a dynamic helper process or a PATH lookup.
        sizes = {}
        for target in ("linux", "windows"):
            image = directory / f"calls-{target}{'.exe' if target == 'windows' else ''}"
            run([compiler, "build", program, "--target", target, "-o", image],
                cwd=directory, isolated=True)
            data = image.read_bytes()
            if target == "linux":
                assert data.startswith(b"\x7fELF") and b"libc.so.6\0" in data
            else:
                assert data.startswith(b"MZ") and b"LoadLibraryExW\0" in data and b"GetProcAddress\0" in data
            if target == host:
                expected = sum(value * i for i, value in enumerate(
                    [-1, 2.5, -3, 4.25, 5, 6.5, 7, 8.25, 9, 10.5, 11, 12.5, -13, 14.5, 15, 16.5, 17.25], 1))
                assert run([image], cwd=directory, isolated=True) == f"{expected:.6f}\nC ABI verified\n"
            sizes[target] = len(data)

        invalid = directory / "invalid.tri"
        for text, expected in (
            ('label="i64()";show ffi_call(0,label)', "must be a string literal"),
            ('show ffi_call(0,"CRecord(i32)",1)', "Unsupported C return type"),
            ('show ffi_call(0,"i64(i32,i16)",1)', "Missing argument"),
            ('show ffi_call(0,"i64(i32)",2.5)', "Expected"),
            ('show ffi_call(0,"i64(i32,)",1)', "Unsupported C parameter"),
            ('show ffi_callback(func(n:int){n+1},"i64(i64)")', "named function"),
            ('show ffi_call(0,"utf16()")', "ffi_read_utf16"),
        ):
            invalid.write_text(text + "\n", encoding="utf-8")
            measured = invoke([compiler, "check", invalid], cwd=directory, isolated=True)
            assert measured.returncode != 0 and expected.lower() in measured.stdout.lower(), measured
        plain = directory / "plain.tri"
        plain.write_text('show "Hello, TRIPOL!"\n', encoding="utf-8")
        image = directory / ("plain" + extension)
        run([compiler, "build", plain, "--profile", "compact", "-o", image], cwd=directory, isolated=True)
        data = image.read_bytes()
        assert b"libc.so.6\0" not in data and b"LoadLibraryExW\0" not in data
        return {"platform": host, "ffi_image_bytes": sizes, "plain_image_bytes": len(data), "abi": True,
                "mixed_arguments": 17, "signature_rejections": 7, "path_empty": True, "bounded_utf16": True,
                "callbacks": True, "nested_ffi": True, "callback_errors": True, "foreign_thread_rejected": True}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("compiler", type=Path)
    parser.add_argument("--cc", default=os.environ.get("TRIPOL_TEST_CC", "cc"))
    options = parser.parse_args()
    print(json.dumps(verify(options.compiler.resolve(), options.cc)))
