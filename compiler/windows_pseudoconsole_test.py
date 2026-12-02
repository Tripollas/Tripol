"""Capture the UTF-8 terminal stream emitted by Windows ConPTY."""

from contextlib import ExitStack
import ctypes
from ctypes import wintypes
import subprocess
import threading


class Coord(ctypes.Structure):
    _fields_ = [("x", ctypes.c_short), ("y", ctypes.c_short)]


class StartupInfo(ctypes.Structure):
    _fields_ = [
        ("size", wintypes.DWORD), ("reserved", wintypes.LPWSTR), ("desktop", wintypes.LPWSTR),
        ("title", wintypes.LPWSTR),
        *[(name, wintypes.DWORD) for name in ("x", "y", "width", "height", "chars_x", "chars_y", "fill", "flags")],
        ("show", wintypes.WORD), ("reserved_size", wintypes.WORD), ("reserved_bytes", ctypes.c_void_p),
        ("stdin", wintypes.HANDLE), ("stdout", wintypes.HANDLE), ("stderr", wintypes.HANDLE),
    ]


class StartupInfoEx(ctypes.Structure):
    _fields_ = [("startup", StartupInfo), ("attributes", ctypes.c_void_p)]


class ProcessInfo(ctypes.Structure):
    _fields_ = [("process", wintypes.HANDLE), ("thread", wintypes.HANDLE),
                ("process_id", wintypes.DWORD), ("thread_id", wintypes.DWORD)]


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
handle_ptr = ctypes.POINTER(wintypes.HANDLE)
dword_ptr = ctypes.POINTER(wintypes.DWORD)
size_ptr = ctypes.POINTER(ctypes.c_size_t)
apis = {
    "CreatePipe": (wintypes.BOOL, [handle_ptr, handle_ptr, ctypes.c_void_p, wintypes.DWORD]),
    "CloseHandle": (wintypes.BOOL, [wintypes.HANDLE]),
    "ReadFile": (wintypes.BOOL, [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, dword_ptr, ctypes.c_void_p]),
    "CreatePseudoConsole": (ctypes.c_long, [Coord, wintypes.HANDLE, wintypes.HANDLE, wintypes.DWORD, handle_ptr]),
    "ClosePseudoConsole": (None, [wintypes.HANDLE]),
    "InitializeProcThreadAttributeList": (wintypes.BOOL, [ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, size_ptr]),
    "UpdateProcThreadAttribute": (wintypes.BOOL, [ctypes.c_void_p, wintypes.DWORD, ctypes.c_size_t, ctypes.c_void_p,
                                                  ctypes.c_size_t, ctypes.c_void_p, size_ptr]),
    "DeleteProcThreadAttributeList": (None, [ctypes.c_void_p]),
    "CreateProcessW": (wintypes.BOOL, [wintypes.LPCWSTR, wintypes.LPWSTR, ctypes.c_void_p, ctypes.c_void_p, wintypes.BOOL,
                                       wintypes.DWORD, ctypes.c_void_p, wintypes.LPCWSTR,
                                       ctypes.POINTER(StartupInfoEx), ctypes.POINTER(ProcessInfo)]),
    "WaitForSingleObject": (wintypes.DWORD, [wintypes.HANDLE, wintypes.DWORD]),
    "TerminateProcess": (wintypes.BOOL, [wintypes.HANDLE, wintypes.UINT]),
    "GetExitCodeProcess": (wintypes.BOOL, [wintypes.HANDLE, dword_ptr]),
}
for name, (result, arguments) in apis.items():
    function = getattr(kernel, name)
    function.restype = result
    function.argtypes = arguments


def check(name, *args):
    if not getattr(kernel, name)(*args):
        raise OSError(f"{name} failed with Windows error {ctypes.get_last_error()}")


def pipe(read_end, write_end):
    reader, writer = wintypes.HANDLE(), wintypes.HANDLE()
    check("CreatePipe", ctypes.byref(reader), ctypes.byref(writer), None, 0)
    read_end.callback(kernel.CloseHandle, reader)
    write_end.callback(kernel.CloseHandle, writer)
    return reader, writer


def transcript(executable, expected_status):
    chunks = []
    errors = []
    with ExitStack() as resources, ExitStack() as adapters:
        input_read, _ = pipe(adapters, resources)
        output_read, output_write = pipe(resources, adapters)
        console = wintypes.HANDLE()
        result = kernel.CreatePseudoConsole(Coord(120, 30), input_read, output_write, 0, ctypes.byref(console))
        if result != 0:
            raise OSError(f"CreatePseudoConsole failed with HRESULT {result & 0xffffffff:#x}")
        adapters.close()

        def drain():
            buffer = ctypes.create_string_buffer(4096)
            size = wintypes.DWORD()
            while kernel.ReadFile(output_read, buffer, len(buffer), ctypes.byref(size), None):
                if not size.value:
                    return
                chunks.append(buffer.raw[:size.value])
            error = ctypes.get_last_error()
            if error not in (109, 232):  # Broken pipe or closed pipe.
                errors.append(error)

        reader = threading.Thread(target=drain, daemon=True)
        reader.start()
        try:
            size = ctypes.c_size_t()
            kernel.InitializeProcThreadAttributeList(None, 1, 0, ctypes.byref(size))
            buffer = ctypes.create_string_buffer(size.value)
            check("InitializeProcThreadAttributeList", buffer, 1, 0, ctypes.byref(size))
            resources.callback(kernel.DeleteProcThreadAttributeList, buffer)
            check("UpdateProcThreadAttribute", buffer, 0, 0x00020016, console, ctypes.sizeof(console), None, None)
            settings = StartupInfoEx()
            settings.startup.size = ctypes.sizeof(settings)
            settings.attributes = ctypes.addressof(buffer)
            process = ProcessInfo()
            command = ctypes.create_unicode_buffer(subprocess.list2cmdline([str(executable)]))
            check("CreateProcessW", None, command, None, None, False, 0x00080000, None, None,
                  ctypes.byref(settings), ctypes.byref(process))
            resources.callback(kernel.CloseHandle, process.thread)
            resources.callback(kernel.CloseHandle, process.process)
            if kernel.WaitForSingleObject(process.process, 8000) != 0:
                check("TerminateProcess", process.process, 1)
                raise TimeoutError("ConPTY test executable did not finish")
            status = wintypes.DWORD()
            check("GetExitCodeProcess", process.process, ctypes.byref(status))
            assert status.value == expected_status, status.value
        finally:
            kernel.ClosePseudoConsole(console)
            reader.join(8)
        assert not reader.is_alive() and not errors, errors
    return b"".join(chunks)
