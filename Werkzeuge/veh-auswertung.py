"""Adressen aus veh-test.py (exe+0x...) mit DbgHelp in Funktion und Zeile aufloesen.
  python veh-auswertung.py <veh.txt> <exe-mit-pdb daneben>"""
import sys, re, ctypes, ctypes.wintypes as W
txt, exe = sys.argv[1], sys.argv[2]
dbg = ctypes.WinDLL('dbghelp'); h = W.HANDLE(0x4321)
dbg.SymSetOptions(0x2 | 0x10); dbg.SymInitialize(h, None, False)
dbg.SymLoadModuleEx.restype = ctypes.c_uint64
B = 0x140000000
dbg.SymLoadModuleEx(h, None, exe.encode(), None, ctypes.c_uint64(B), 0, None, 0)
class SYM(ctypes.Structure):
    _fields_ = [('SizeOfStruct', W.ULONG), ('TypeIndex', W.ULONG), ('Reserved', ctypes.c_uint64 * 2), ('Index', W.ULONG), ('Size', W.ULONG),
                ('ModBase', ctypes.c_uint64), ('Flags', W.ULONG), ('Value', ctypes.c_uint64), ('Address', ctypes.c_uint64), ('Register', W.ULONG),
                ('Scope', W.ULONG), ('Tag', W.ULONG), ('NameLen', W.ULONG), ('MaxNameLen', W.ULONG), ('Name', ctypes.c_char * 512)]
class LINE(ctypes.Structure):
    _fields_ = [('SizeOfStruct', W.DWORD), ('Key', ctypes.c_void_p), ('LineNumber', W.DWORD), ('FileName', ctypes.c_char_p), ('Address', ctypes.c_uint64)]
for l in open(txt):
    m = re.search(r'\.exe\+0x([0-9A-F]+)', l)
    if not m:
        print(l.rstrip()); continue
    va = B + int(m.group(1), 16)
    s = SYM(); s.SizeOfStruct = ctypes.sizeof(SYM) - 512; s.MaxNameLen = 511; disp = ctypes.c_uint64()
    out = l.rstrip()
    if dbg.SymFromAddr(h, ctypes.c_uint64(va), ctypes.byref(disp), ctypes.byref(s)):
        out += f'  {s.Name.decode()}+0x{disp.value:X}'
    ln = LINE(); ln.SizeOfStruct = ctypes.sizeof(LINE); d32 = W.DWORD()
    if dbg.SymGetLineFromAddr64(h, ctypes.c_uint64(va), ctypes.byref(d32), ctypes.byref(ln)):
        out += f'  {ln.FileName.decode().split(chr(92))[-1]}:{ln.LineNumber}'
    print(out)
