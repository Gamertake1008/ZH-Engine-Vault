"""x64-Fassung von dump-stapel.py. Minidump ohne Debugger auswerten: Ausnahme (Code, Adresse), Module, und alle Werte im Stapel des
abgestuerzten Threads, die in die exe zeigen, mit Funktion und Zeile aus der passenden .pdb (DbgHelp).
Heuristik wie "possible code address" im Absturzbericht: nicht jeder Treffer ist eine Ruecksprungadresse.
   python dump-stapel.py <dump.dmp> <exe-mit-pdb> [max]"""
import ctypes, ctypes.wintypes as W, struct, sys
dump, exe = sys.argv[1], sys.argv[2]
maxn = int(sys.argv[3]) if len(sys.argv) > 3 else 60
d = open(dump, 'rb').read()
sig, ver, nstreams, rva = struct.unpack_from('<IIII', d, 0)
streams = {}
for i in range(nstreams):
    t, size, r = struct.unpack_from('<III', d, rva + 12 * i)
    streams[t] = (size, r)
# ModuleListStream (4)
n, = struct.unpack_from('<I', d, streams[4][1])
mods = []
for i in range(n):
    o = streams[4][1] + 4 + 108 * i
    base, size = struct.unpack_from('<QI', d, o)
    namerva, = struct.unpack_from('<I', d, o + 20)
    ln, = struct.unpack_from('<I', d, namerva)
    name = d[namerva + 4:namerva + 4 + ln].decode('utf-16-le')
    mods.append((base, size, name))
def modof(a):
    for b, s, nme in mods:
        if b <= a < b + s:
            return nme.split('\\')[-1], a - b
    return None, None
# ExceptionStream (6)
o = streams[6][1]
tid, = struct.unpack_from('<I', d, o)
code, flags, rec, addr = struct.unpack_from('<IIQQ', d, o + 8)
nparam, = struct.unpack_from('<I', d, o + 8 + 24)
params = struct.unpack_from('<15Q', d, o + 8 + 32)
ctxsize, ctxrva = struct.unpack_from('<II', d, o + 8 + 152 + 0)
print(f'Ausnahme 0x{code:08X} bei 0x{addr:08X} {modof(addr)} Thread {tid} Parameter {[hex(p) for p in params[:nparam]]}')
ctx = d[ctxrva:ctxrva + ctxsize]
# x64-CONTEXT: Rsp bei 0x98, Rip bei 0xF8
esp = struct.unpack_from('<Q', ctx, 0x98)[0]; eip = struct.unpack_from('<Q', ctx, 0xF8)[0]
print(f'Rip 0x{eip:016X} Rsp 0x{esp:016X}')
# Stapelspeicher des Threads aus ThreadListStream (3)
n, = struct.unpack_from('<I', d, streams[3][1])
stack = None
for i in range(n):
    o = streams[3][1] + 4 + 48 * i
    t, = struct.unpack_from('<I', d, o)
    if t == tid:
        start, = struct.unpack_from('<Q', d, o + 24)
        sz, r = struct.unpack_from('<II', d, o + 32)
        stack = (start, d[r:r + sz])
exebase = next(b for b, s, nme in mods if nme.lower().endswith('.exe'))
dbg = ctypes.WinDLL('dbghelp')
h = W.HANDLE(0x1234)
dbg.SymSetOptions(0x2 | 0x10)  # UNDNAME | LOAD_LINES
dbg.SymInitialize(h, None, False)
dbg.SymLoadModuleEx.restype = ctypes.c_uint64
dbg.SymLoadModuleEx(h, None, exe.encode(), None, ctypes.c_uint64(0x140000000), 0, None, 0)
class SYM(ctypes.Structure):
    _fields_ = [('SizeOfStruct', W.ULONG), ('TypeIndex', W.ULONG), ('Reserved', ctypes.c_uint64 * 2), ('Index', W.ULONG), ('Size', W.ULONG),
                ('ModBase', ctypes.c_uint64), ('Flags', W.ULONG), ('Value', ctypes.c_uint64), ('Address', ctypes.c_uint64), ('Register', W.ULONG),
                ('Scope', W.ULONG), ('Tag', W.ULONG), ('NameLen', W.ULONG), ('MaxNameLen', W.ULONG), ('Name', ctypes.c_char * 512)]
class LINE(ctypes.Structure):
    _fields_ = [('SizeOfStruct', W.DWORD), ('Key', ctypes.c_void_p), ('LineNumber', W.DWORD), ('FileName', ctypes.c_char_p), ('Address', ctypes.c_uint64)]
def name(a):
    m, off = modof(a)
    if m is None or not m.lower().endswith('.exe'):
        return f'{m}+0x{off:X}' if m else None
    va = 0x140000000 + off
    s = SYM(); s.SizeOfStruct = ctypes.sizeof(SYM) - 512; s.MaxNameLen = 511
    disp = ctypes.c_uint64()
    out = f'exe+0x{off:X}'
    if dbg.SymFromAddr(h, ctypes.c_uint64(va), ctypes.byref(disp), ctypes.byref(s)):
        out += f' {s.Name.decode()}+0x{disp.value:X}'
    ln = LINE(); ln.SizeOfStruct = ctypes.sizeof(LINE); d32 = W.DWORD()
    if dbg.SymGetLineFromAddr64(h, ctypes.c_uint64(va), ctypes.byref(d32), ctypes.byref(ln)):
        out += f'  {ln.FileName.decode().split(chr(92))[-1]}:{ln.LineNumber}'
    return out
print('Absturzstelle:', name(eip))
if stack:
    start, mem = stack
    k = 0
    for i in range(max(0, esp - start) & ~7, len(mem) - 7, 8):
        v, = struct.unpack_from('<Q', mem, i)
        nm = name(v)
        if nm and nm.startswith('exe+'):
            print(f'  [esp+0x{start + i - esp:X}] {nm}')
            k += 1
            if k >= maxn:
                break
