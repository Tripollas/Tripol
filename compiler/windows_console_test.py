"""Run inside a private Windows console created specifically for this test."""

from contextlib import contextmanager
import ctypes
from ctypes import wintypes
import json
import msvcrt
import os
from pathlib import Path
import subprocess
import sys
import traceback

from test_unicode import CONSOLE_TEXT, ERROR
from windows_pseudoconsole_test import transcript


class Coord(ctypes.Structure):
    _fields_ = [("x", ctypes.c_short), ("y", ctypes.c_short)]


class Rect(ctypes.Structure):
    _fields_ = [(name, ctypes.c_short) for name in ("left", "top", "right", "bottom")]


class BufferInfo(ctypes.Structure):
    _fields_ = [("size", Coord), ("cursor", Coord), ("attrs", wintypes.WORD),
                ("window", Rect), ("maximum", Coord)]


class KeyEvent(ctypes.Structure):
    _fields_ = [("down", wintypes.BOOL), ("repeat", wintypes.WORD), ("key", wintypes.WORD),
                ("scan", wintypes.WORD), ("character", wintypes.WORD), ("control", wintypes.DWORD)]


class InputRecord(ctypes.Structure):
    _fields_ = [("type", wintypes.WORD), ("key", KeyEvent)]


kernel = ctypes.WinDLL("kernel32", use_last_error=True)
dword_pointer = ctypes.POINTER(wintypes.DWORD)
bool_calls = {
    "GetConsoleMode": [wintypes.HANDLE, dword_pointer],
    "SetConsoleMode": [wintypes.HANDLE, wintypes.DWORD],
    "SetConsoleCP": [wintypes.UINT],
    "SetConsoleOutputCP": [wintypes.UINT],
    "IsValidCodePage": [wintypes.UINT],
    "FlushConsoleInputBuffer": [wintypes.HANDLE],
    "GetConsoleScreenBufferInfo": [wintypes.HANDLE, ctypes.POINTER(BufferInfo)],
    "SetConsoleCursorPosition": [wintypes.HANDLE, Coord],
    "ReadConsoleOutputCharacterW": [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD, Coord, dword_pointer],
    "FillConsoleOutputCharacterW": [wintypes.HANDLE, wintypes.WCHAR, wintypes.DWORD, Coord, dword_pointer],
    "WriteConsoleInputW": [wintypes.HANDLE, ctypes.POINTER(InputRecord), wintypes.DWORD, dword_pointer],
}
for name, types in bool_calls.items():
    function = getattr(kernel, name)
    function.argtypes = types
    function.restype = wintypes.BOOL
for name in ("GetConsoleCP", "GetConsoleOutputCP"):
    function = getattr(kernel, name)
    function.argtypes = []
    function.restype = wintypes.UINT
kernel.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                               wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
kernel.CreateFileW.restype = wintypes.HANDLE


def win(name, *args):
    if not getattr(kernel, name)(*args):
        raise OSError(f"{name} failed with Windows error {ctypes.get_last_error()}")


def console_mode(handle):
    mode = wintypes.DWORD()
    win("GetConsoleMode", handle, ctypes.byref(mode))
    return mode.value


@contextmanager
def open_console(device):
    handle = kernel.CreateFileW(device, 0xC0000000, 3, None, 3, 0, None)
    if handle == wintypes.HANDLE(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    descriptor = msvcrt.open_osfhandle(handle, os.O_RDWR | os.O_BINARY)
    try:
        yield descriptor, handle
    finally:
        os.close(descriptor)


def write_input(handle, text):
    data = text.encode("utf-16-le")
    units = [int.from_bytes(data[i:i+2], "little") for i in range(0, len(data), 2)]
    events = (InputRecord * len(units))(*(InputRecord(1, KeyEvent(True, 1, 13 if unit == 13 else 0xE7,
                                                                  0, unit, 0)) for unit in units))
    actual = wintypes.DWORD()
    win("WriteConsoleInputW", handle, events, len(events), ctypes.byref(actual))
    assert actual.value == len(events)


def screen_text(handle, count):
    cells = (ctypes.c_uint16 * count)()
    actual = wintypes.DWORD()
    win("ReadConsoleOutputCharacterW", handle, cells, count, Coord(0, 0), ctypes.byref(actual))
    return bytes(cells)[:actual.value*2].decode("utf-16-le", errors="replace").replace("\0", "")


def main(writer, reader, error):
    observed = []
    with open_console("CONIN$") as (stdin, ih), open_console("CONOUT$") as (console, oh):
        mode = console_mode(ih)
        console_mode(oh)
        win("SetConsoleMode", ih, (mode | 0x2) & ~0x4)  # Line input, no echo in the fixture.
        info = BufferInfo()
        win("GetConsoleScreenBufferInfo", oh, ctypes.byref(info))
        count = info.size.x * min(info.size.y, 12)
        for page in (437, 850, 1252, 65001):
            if page == 1252 and not kernel.IsValidCodePage(page):
                continue
            win("SetConsoleCP", page)
            win("SetConsoleOutputCP", page)
            win("FlushConsoleInputBuffer", ih)
            written = wintypes.DWORD()
            win("FillConsoleOutputCharacterW", oh, " ", count, Coord(0, 0), ctypes.byref(written))
            win("SetConsoleCursorPosition", oh, Coord(0, 0))
            assert subprocess.run([writer], stdin=stdin, stdout=console, stderr=console,
                                  timeout=8).returncode == 0
            assert subprocess.run([error], stdin=stdin, stdout=console, stderr=console,
                                  timeout=8).returncode == 12
            rendered = screen_text(oh, count)
            for phrase in ("¡Hola, TRIPOL!", "Español, niño, corazón", "你", "好", ERROR.split(" 🚀")[0]):
                assert phrase in rendered, (page, phrase, rendered.rstrip())
            # Redirect the reply to a pipe to verify exact UTF-8 from real
            # console input, independently of font or screen-cell layout.
            write_input(ih, CONSOLE_TEXT + "\rPortuguês\r")
            echo = subprocess.run([reader], stdin=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=8)
            expected = (CONSOLE_TEXT + "\nPortuguês\n").encode("utf-8")
            assert echo.returncode == 0 and echo.stdout == expected and not echo.stderr, (page, echo)
            assert kernel.GetConsoleCP() == page and kernel.GetConsoleOutputCP() == page
            observed.append({"code_page": page, "stdout_and_stderr_console": True, "utf8_input_bytes": len(expected),
                             "rocket_in_console_cells": "🚀" in rendered})
    terminal = transcript(writer, 0)
    diagnostic = transcript(error, 12)
    assert "¡Hola, TRIPOL!".encode() in terminal and "🚀".encode() in terminal, terminal
    assert ERROR.encode() in diagnostic, diagnostic
    return {"code_pages": observed, "conpty_stdout_and_stderr_non_bmp": True}


if __name__ == "__main__":
    destination = Path(sys.argv[4])
    try:
        evidence = main(*sys.argv[1:4])
    except Exception:
        destination.write_text(json.dumps({"error": traceback.format_exc()}), encoding="utf-8")
        raise
    destination.write_text(json.dumps(evidence), encoding="utf-8")
