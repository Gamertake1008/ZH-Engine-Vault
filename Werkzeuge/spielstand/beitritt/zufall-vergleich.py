"""zufall-vergleich.py <Ordner mit a/ und b/> <exe mit pdb>: erste Zufallszahl, die anders ist, mit Stapel; dazu ki.log."""
import os, sys
o, exe = sys.argv[1:3]; hier = os.path.dirname(os.path.abspath(__file__)); q = open(os.path.join(hier, '..', '..', 'stapelprobe.py'), encoding='utf-8').read(); sys.argv[2] = exe; exec(q[:q.index('drin, spitze')])
class LN(C.Structure): _fields_ = [('size', W.DWORD), ('key', C.c_void_p), ('nr', W.DWORD), ('datei', C.c_char_p), ('adr', C.c_uint64)]
d.SymSetOptions(0x10); d.SymGetLineFromAddr64.argtypes = [W.HANDLE, C.c_uint64, C.POINTER(W.DWORD), C.POINTER(LN)]
def zeile(a):
    l = LN(); l.size = C.sizeof(LN); z = W.DWORD(); return f'{os.path.basename(l.datei.decode())}:{l.nr}' if d.SymGetLineFromAddr64(h, B + a - 1, C.byref(z), C.byref(l)) else ''
a, b = (open(os.path.join(o, x, 'ki.log')).read().split('\n') for x in 'ab'); a = {z.split()[0]: z for z in a if z}; b = {z.split()[0]: z for z in b if z}
for f in sorted(set(a) & set(b), key=int):
    if a[f] != b[f]: print('ki:', a[f], '\n   ', b[f]); break
else: print('ki.log gleich')
von = min(int(f[1:-4]) for f in os.listdir(os.path.join(o, 'a')) if f.startswith('f') and f.endswith('.txt'))
a, b = ([z for z in open(os.path.join(o, x, 'zufall.log')).read().split('\n') if z and int(z.split()[0]) >= von] for x in 'ab')
for i, (x, y) in enumerate(zip(a, b)):
    if x != y:
        for w, l in (('gemeinsam davor', a[max(0, i - 2):i]), ('a', a[i:i + 2]), ('b', b[i:i + 2])):
            for z in l: t = z.split(); print(w, ' '.join(t[:3])); [print('     ', name(int(s, 16)), zeile(int(s, 16))) for s in t[3:]]
        break
else: print('Zufall gleich,', len(a), len(b))
if os.path.exists(os.path.join(o, 'a', 'wege.log')):
    a, b = ([z for z in open(os.path.join(o, x, 'wege.log')).read().split('\n') if z and int(z.split()[0]) >= von - 1] for x in 'ab')
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            for w, l in (('Weg a', a[i:i + 2]), ('Weg b', b[i:i + 2])):
                for z in l: t = z.split(); print(w, ' '.join(t[:4])); [print('     ', name(int(s, 16)), zeile(int(s, 16))) for s in t[4:]]
            break
a, b = ([z for z in open(os.path.join(o, x, 'zustand.log')).read().split('\n') if z and int(z.split()[0]) >= von] for x in 'ab')
for i, (x, y) in enumerate(zip(a, b)):
    if x != y: print('Zustand a', *a[max(0, i - 1):i + 6], sep='\n   '); print('Zustand b', *b[max(0, i - 1):i + 6], sep='\n   '); break
else: print('Zustandswechsel gleich')
