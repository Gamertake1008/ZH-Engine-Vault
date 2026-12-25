"""Auswertung zu stapelprobe-apply.py:  python stapelprobe.py <Datei> <exe mit pdb daneben>"""
import collections, ctypes as C, ctypes.wintypes as W, os, sys
d = C.WinDLL('dbghelp'); h = W.HANDLE(1234)
class SY(C.Structure): _fields_ = [('size', W.ULONG), ('ti', W.ULONG), ('r', C.c_uint64 * 2), ('i', W.ULONG), ('sz', W.ULONG), ('mb', C.c_uint64), ('fl', W.ULONG), ('v', C.c_uint64), ('a', C.c_uint64), ('reg', W.ULONG), ('sc', W.ULONG), ('tag', W.ULONG), ('nl', W.ULONG), ('ml', W.ULONG), ('name', C.c_char * 600)]
d.SymInitialize.argtypes = [W.HANDLE, C.c_char_p, W.BOOL]; d.SymLoadModuleEx.argtypes = [W.HANDLE, W.HANDLE, C.c_char_p, C.c_char_p, C.c_uint64, W.DWORD, C.c_void_p, W.DWORD]; d.SymLoadModuleEx.restype = C.c_uint64
d.SymFromAddr.argtypes = [W.HANDLE, C.c_uint64, C.POINTER(C.c_uint64), C.POINTER(SY)]
d.SymInitialize(h, os.path.dirname(sys.argv[2]).encode(), False); B = 0x140000000; assert d.SymLoadModuleEx(h, None, sys.argv[2].encode(), None, B, os.path.getsize(sys.argv[2]), None, 0)
merk = {}
def name(a):
    if a not in merk:
        y = SY(); y.size = 88; y.ml = 500; o = C.c_uint64(); merk[a] = y.name.decode(errors='replace') if a < 1 << 30 and d.SymFromAddr(h, B + a, C.byref(o), C.byref(y)) else '(ausserhalb)'
    return merk[a]
drin, spitze, kette, wahl, n = collections.Counter(), collections.Counter(), collections.Counter(), collections.Counter(), 0
for z in open(sys.argv[1], errors='replace'):
    if z[0] == 'B' and ' S ' in z: continue
    if z[0] == 'B': p = z.split(' ', 3); wahl[p[3].strip() if len(p) > 3 else ''] += float(p[2]); continue
    if z[0] != 'S': continue
    try: s = [name(int(x, 16)) for x in z.split()[1:]]
    except ValueError: continue  # zwei Zeilen ineinander geschrieben
    if not s: continue
    n += 1; spitze[s[0]] += 1
    for x in set(s): drin[x] += 1
print(n, 'Proben (rund ms)\n-- enthalten in'); [print(f'{v * 100 / n:5.1f} % {k}') for k, v in drin.most_common(70)]
print('-- selbst'); [print(f'{v * 100 / n:5.1f} % {k}') for k, v in spitze.most_common(24)]
print('-- Auswahl in langsamen Bildern (ms gesamt)'); [print(f'{v:7.0f} {k[:230]}') for k, v in wahl.most_common(12)]
