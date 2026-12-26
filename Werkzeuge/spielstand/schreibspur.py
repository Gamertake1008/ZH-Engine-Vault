"""Siehe schreibspur-apply.py: python schreibspur.py <Spur> <exe> <A.sav> <B.sav> [Bloecke, sonst GameLogic und Players]"""
import collections, os, struct, sys
hier = os.path.dirname(os.path.abspath(__file__)); q = open(os.path.join(hier, '..', 'stapelprobe.py'), encoding='utf-8').read(); exec(q[:q.index('drin, spitze')])
class LN(C.Structure): _fields_ = [('size', W.DWORD), ('key', C.c_void_p), ('nr', W.DWORD), ('datei', C.c_char_p), ('adr', C.c_uint64)]
d.SymSetOptions(0x10); d.SymGetLineFromAddr64.argtypes = [W.HANDLE, C.c_uint64, C.POINTER(W.DWORD), C.POINTER(LN)]
def zeile(a):
    l = LN(); l.size = C.sizeof(LN); o = W.DWORD(); return f'{os.path.basename(l.datei.decode())}:{l.nr}' if d.SymGetLineFromAddr64(h, B + a - 1, C.byref(o), C.byref(l)) else ''
def orte(p):
    d = open(p, 'rb').read(); i = 0; o = {}
    while i < len(d):
        n = d[i]; na = d[i + 1:i + 1 + n].decode('latin1'); i += 1 + n
        if na == 'SG_EOF': break
        z = struct.unpack_from('<i', d, i)[0]; i += 4; o[na] = (i, d[i:i + z]); i += z
    return o
a, b = orte(sys.argv[3]), orte(sys.argv[4]); soll = {}
for bl in sys.argv[5:] or ['CHUNK_GameLogic', 'CHUNK_Players']:
    (i, x), (_, y) = a[bl], b[bl]
    if len(x) != len(y): print(bl, 'verschieden lang'); continue
    for k in range(len(x)):
        if x[k] != y[k]: soll[i + k] = (x[k], y[k])
ges = collections.Counter()
for z in open(sys.argv[1]):
    t = z.split(); o, n = int(t[0]), int(t[1])
    if any(o + k in soll for k in range(min(n, 4096))) if n < 5000 else False:
        ges[f'{n} Byte: ' + ' < '.join(name(int(x, 16)) + ' ' + zeile(int(x, 16)) for x in t[2:7])] += 1
for k, v in ges.most_common(): print(v, k)
