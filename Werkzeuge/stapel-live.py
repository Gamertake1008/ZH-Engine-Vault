"""Aufrufstapel des Haupt-Threads eines laufenden (z. B. haengenden) x64-Spiels, mehrmals hintereinander, ohne Debugger.
   python stapel-live.py <pid> <pdb-Ordner> [Proben=3]      Nur fuer selbst gestartete Prozesse."""
import ctypes, ctypes.wintypes as W, struct, sys, time
pid, ordner, proben = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3
k = ctypes.WinDLL('kernel32', use_last_error=True); dbg = ctypes.WinDLL('dbghelp', use_last_error=True); u64 = ctypes.c_uint64
k.OpenProcess.restype = k.OpenThread.restype = k.CreateToolhelp32Snapshot.restype = W.HANDLE
for f in (k.Thread32First, k.Thread32Next, k.SuspendThread, k.ResumeThread, k.CloseHandle): f.argtypes = [W.HANDLE] + ([ctypes.c_void_p] if f.__name__.startswith('Thread32') else [])
k.GetThreadContext.argtypes = [W.HANDLE, ctypes.c_void_p]; k.GetThreadTimes.argtypes = [W.HANDLE] + [ctypes.c_void_p] * 4
class TE(ctypes.Structure): _fields_ = [('dwSize', W.DWORD), ('u', W.DWORD), ('tid', W.DWORD), ('pid', W.DWORD), ('p', W.LONG), ('d', W.LONG), ('f', W.DWORD)]
snap = k.CreateToolhelp32Snapshot(4, 0); te = TE(); te.dwSize = ctypes.sizeof(TE); tids = []
ok = k.Thread32First(snap, ctypes.byref(te))
while ok:
    if te.pid == pid: tids.append(te.tid)
    ok = k.Thread32Next(snap, ctypes.byref(te))
h = k.OpenProcess(0x1F0FFF, False, pid); assert h, ctypes.get_last_error(); h = W.HANDLE(h)
dbg.SymSetOptions(0x2 | 0x10); assert dbg.SymInitialize(h, ordner.encode(), True), ctypes.get_last_error()
class SYM(ctypes.Structure):
    _fields_ = [('SizeOfStruct', W.ULONG), ('TypeIndex', W.ULONG), ('Reserved', u64 * 2), ('Index', W.ULONG), ('Size', W.ULONG), ('ModBase', u64), ('Flags', W.ULONG), ('Value', u64),
                ('Address', u64), ('Register', W.ULONG), ('Scope', W.ULONG), ('Tag', W.ULONG), ('NameLen', W.ULONG), ('MaxNameLen', W.ULONG), ('Name', ctypes.c_char * 512)]
class LINE(ctypes.Structure): _fields_ = [('SizeOfStruct', W.DWORD), ('Key', ctypes.c_void_p), ('LineNumber', W.DWORD), ('FileName', ctypes.c_char_p), ('Address', u64)]
class ADDR(ctypes.Structure): _fields_ = [('Offset', u64), ('Segment', W.WORD), ('Mode', ctypes.c_int)]
class FRAME(ctypes.Structure): _fields_ = [('PC', ADDR), ('Return', ADDR), ('Frame', ADDR), ('Stack', ADDR), ('BStore', ADDR), ('rest', ctypes.c_ubyte * 256)]
def name(a):
    s = SYM(); s.SizeOfStruct = 88; s.MaxNameLen = 511; d = u64(); out = hex(a)
    if dbg.SymFromAddr(h, u64(a), ctypes.byref(d), ctypes.byref(s)): out = s.Name.decode()
    l = LINE(); l.SizeOfStruct = ctypes.sizeof(LINE); e = W.DWORD()
    if dbg.SymGetLineFromAddr64(h, u64(a), ctypes.byref(e), ctypes.byref(l)): out += f'  {l.FileName.decode(errors="replace").split(chr(92))[-1]}:{l.LineNumber}'
    return out
def zeit(t):
    a = [u64() for _ in range(4)]; k.GetThreadTimes(t, *[ctypes.byref(x) for x in a]); return a[2].value + a[3].value
griffe = {t: W.HANDLE(k.OpenThread(0x1FFFFF, False, t)) for t in tids}; haupt = max(griffe, key=lambda t: zeit(griffe[t]))
print(len(tids), 'Threads, meiste Rechenzeit:', haupt)
for p in range(proben):
    t = griffe[haupt]; roh = (ctypes.c_ubyte * (1232 + 16))(); ctx = ctypes.addressof(roh) + (-ctypes.addressof(roh) % 16)
    ctypes.c_uint32.from_address(ctx + 0x30).value = 0x10000B
    k.SuspendThread(t)
    try:
        assert k.GetThreadContext(t, ctx), ctypes.get_last_error()
        f = FRAME()
        for feld, ab in (('PC', 0xF8), ('Frame', 0xA0), ('Stack', 0x98)): getattr(f, feld).Offset = u64.from_address(ctx + ab).value; getattr(f, feld).Mode = 3
        orte = []
        while len(orte) < 40 and dbg.StackWalk64(W.DWORD(0x8664), h, t, ctypes.byref(f), ctypes.c_void_p(ctx), None, ctypes.cast(dbg.SymFunctionTableAccess64, ctypes.c_void_p), ctypes.cast(dbg.SymGetModuleBase64, ctypes.c_void_p), None) and f.PC.Offset: orte.append(f.PC.Offset)
    finally: k.ResumeThread(t)
    print(f'--- Probe {p + 1}, Rechenzeit {zeit(t) / 1e7:.1f} s'); print('\n'.join('  ' + name(a) for a in orte)); time.sleep(1)
