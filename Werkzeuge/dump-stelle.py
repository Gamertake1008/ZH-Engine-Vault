"""Absturzstelle aus einem Minidump: Ausnahme-Adresse und (heuristisch) Rücksprungadressen vom Stack,
mit Symbolen aus der PDB über dbghelp.dll.  python -I dump-stelle.py <dump> <exe> <pdb-ordner>"""
import struct, sys, ctypes
from ctypes import wintypes
dump, exe, pdbdir = sys.argv[1:4]
d = open(dump, 'rb').read()
sig, ver, n, dirrva = struct.unpack_from('<4sIII', d, 0)
streams = {}
for i in range(n):
    t, size, rva = struct.unpack_from('<III', d, dirrva + 12 * i)
    streams.setdefault(t, (size, rva))
def name_at(rva):
    ln = struct.unpack_from('<I', d, rva)[0]
    return d[rva + 4: rva + 4 + ln].decode('utf-16le')
mods = []
cnt = struct.unpack_from('<I', d, streams[4][1])[0]
for i in range(cnt):
    off = streams[4][1] + 4 + 108 * i
    base, size, _, _, namerva = struct.unpack_from('<QIIII', d, off)
    mods.append((base, size, name_at(namerva)))
er = streams[6][1]
tid = struct.unpack_from('<I', d, er)[0]
code, flags, rec, addr = struct.unpack_from('<IIQQ', d, er + 8)
nparams = struct.unpack_from('<I', d, er + 32)[0]
info = struct.unpack_from('<2Q', d, er + 40)
ctxsize, ctxrva = struct.unpack_from('<II', d, er + 8 + 152)
rsp = struct.unpack_from('<Q', d, ctxrva + 0x98)[0]
print(f'Ausnahme {code:#x} bei {addr:#x} Thread {tid} Parameter {[hex(x) for x in info[:nparams]]}')
game = [m for m in mods if m[2].lower().endswith(exe.lower().split('\\')[-1].split('/')[-1])]
gbase, gsize, gname = game[0]
dbg = ctypes.WinDLL(r'C:\Program Files (x86)\Windows Kits\10\Debuggers\x64\dbghelp.dll')
h = wintypes.HANDLE(0x1234)
dbg.SymSetOptions(0x2 | 0x10)  # UNDNAME | LOAD_LINES
dbg.SymInitializeW(h, ctypes.c_wchar_p(pdbdir), False)
dbg.SymLoadModuleExW.restype = ctypes.c_uint64
dbg.SymLoadModuleExW(h, None, ctypes.c_wchar_p(exe), None, ctypes.c_uint64(gbase), gsize, None, 0)
class SYM(ctypes.Structure):
    _fields_ = [('SizeOfStruct', ctypes.c_ulong), ('TypeIndex', ctypes.c_ulong), ('Reserved', ctypes.c_uint64 * 2),
                ('Index', ctypes.c_ulong), ('Size', ctypes.c_ulong), ('ModBase', ctypes.c_uint64), ('Flags', ctypes.c_ulong),
                ('Value', ctypes.c_uint64), ('Address', ctypes.c_uint64), ('Register', ctypes.c_ulong), ('Scope', ctypes.c_ulong),
                ('Tag', ctypes.c_ulong), ('NameLen', ctypes.c_ulong), ('MaxNameLen', ctypes.c_ulong), ('Name', ctypes.c_char * 512)]
class LINE(ctypes.Structure):
    _fields_ = [('SizeOfStruct', ctypes.c_ulong), ('Key', ctypes.c_void_p), ('LineNumber', ctypes.c_ulong), ('FileName', ctypes.c_char_p), ('Address', ctypes.c_uint64)]
def sym(a):
    for b, s, nm in mods:
        if b <= a < b + s and b != gbase:
            return nm.split('\\')[-1] + f'+{a - b:#x}'
    if not (gbase <= a < gbase + gsize):
        return None
    s = SYM(); s.SizeOfStruct = 88; s.MaxNameLen = 500
    disp = ctypes.c_uint64(0)
    if not dbg.SymFromAddr(h, ctypes.c_uint64(a), ctypes.byref(disp), ctypes.byref(s)):
        return f'generalszh+{a - gbase:#x}'
    ln = LINE(); ln.SizeOfStruct = ctypes.sizeof(LINE); d2 = ctypes.c_ulong(0)
    wo = ''
    if dbg.SymGetLineFromAddr64(h, ctypes.c_uint64(a), ctypes.byref(d2), ctypes.byref(ln)):
        wo = f'  {ln.FileName.decode().split(chr(92))[-1]}:{ln.LineNumber}'
    return f'{s.Name.decode()}+{disp.value:#x}{wo}'
print('Stelle:', sym(addr))
# Stack des Threads aus der Memory-Liste, Werte im Code-Bereich des Spiels
mem = []
if 5 in streams:
    c = struct.unpack_from('<I', d, streams[5][1])[0]
    for i in range(c):
        start, size, rva = struct.unpack_from('<QII', d, streams[5][1] + 4 + 16 * i)
        mem.append((start, size, rva))
gezeigt = 0
for start, size, rva in mem:
    if start <= rsp < start + size:
        for o in range(rsp - start, size - 7, 8):
            v = struct.unpack_from('<Q', d, rva + o)[0]
            if gbase <= v < gbase + gsize:
                s = sym(v)
                if s:
                    print('  ', s); gezeigt += 1
            if gezeigt >= 25:
                break
