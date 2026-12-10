import sys, os, struct
# Vergleicht den Block CHUNK_GameLogic zweier Spielstaende Objekt fuer Objekt und Modul fuer Modul
# (Format wie GameLogic::xfer und Object::xfer). objdiff.py A.sav B.sav [max Zeilen]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from savediff import blocks

def parse(path):
    d = dict(blocks(path))['CHUNK_GameLogic']; i = 0
    ver = d[i]; i += 1
    frame = struct.unpack_from('<I', d, i)[0]; i += 4
    i += 1; ntoc = struct.unpack_from('<I', d, i)[0]; i += 4; toc = {}
    for _ in range(ntoc):
        n = d[i]; name = d[i+1:i+1+n].decode('latin1'); i += 1 + n
        toc[struct.unpack_from('<H', d, i)[0]] = name; i += 2
    nobj = struct.unpack_from('<I', d, i)[0]; i += 4
    objs = {}; order = []
    for _ in range(nobj):
        tid = struct.unpack_from('<H', d, i)[0]; i += 2
        size = struct.unpack_from('<i', d, i)[0]; i += 4
        od = d[i:i+size]; i += size
        oid = struct.unpack_from('<I', od, 1)[0]
        objs[oid] = (toc[tid], split(od)); order.append(oid)
    return dict(ver=ver, frame=frame, objs=objs, order=order, rest=d[i:])

def split(od):
    # Modulteil suchen: u16 Anzahl, dann [len][name][i32 Groesse][Daten] ...
    k = od.find(b'ModuleTag')
    while k >= 0:
        p = k - 3; ok = True
        if p >= 0:
            cnt = struct.unpack_from('<H', od, p)[0]; j = p + 2; mods = []
            try:
                for _ in range(cnt):
                    n = od[j]; name = od[j+1:j+1+n].decode('latin1'); j += 1 + n
                    sz = struct.unpack_from('<i', od, j)[0]; j += 4
                    if sz < 0 or j + sz > len(od): raise ValueError
                    mods.append((name, od[j:j+sz])); j += sz
                if cnt and mods:
                    return [('kopf', od[:p])] + mods + [('ende', od[j:])]
            except (ValueError, IndexError, struct.error):
                pass
        k = od.find(b'ModuleTag', k + 1)
    return [('ganz', od)]

def first(a, b):
    return next((k for k in range(min(len(a), len(b))) if a[k] != b[k]), min(len(a), len(b)))

if __name__ == '__main__':
    A = parse(sys.argv[1]); B = parse(sys.argv[2]); lim = int(sys.argv[3]) if len(sys.argv) > 3 else 400
    print('Version', A['ver'], B['ver'], 'Frame', A['frame'], B['frame'], 'Objekte', len(A['objs']), len(B['objs']))
    if A['order'] != B['order']: print('Reihenfolge der Objekte anders')
    lines = 0; summary = {}
    for oid in sorted(set(A['objs']) | set(B['objs'])):
        a = A['objs'].get(oid); b = B['objs'].get(oid)
        if a is None or b is None:
            print('Objekt', oid, 'nur in', 'B' if a is None else 'A', (a or b)[0]); continue
        ma = dict(a[1]); mb = dict(b[1])
        for name in list(ma) + [n for n in mb if n not in ma]:
            x = ma.get(name); y = mb.get(name)
            if x == y: continue
            key = (a[0] if name in ('kopf', 'ende', 'ganz') else '') + ':' + name
            summary[key] = summary.get(key, 0) + 1
            if lines < lim:
                if x is None or y is None:
                    print('%5d %-28s %-18s nur in %s' % (oid, a[0][:28], name, 'B' if x is None else 'A'))
                else:
                    f = first(x, y)
                    print('%5d %-28s %-18s A %5d B %5d ab %4d  A %s | B %s' % (oid, a[0][:28], name, len(x), len(y), f, x[f:f+12].hex(), y[f:f+12].hex()))
                lines += 1
    if A['rest'] != B['rest']:
        print('Rest nach den Objekten: A %d B %d ab %d' % (len(A['rest']), len(B['rest']), first(A['rest'], B['rest'])))
    print('--- Zusammenfassung (Teil: Anzahl Objekte)')
    for k, v in sorted(summary.items(), key=lambda t: -t[1]): print('%4d %s' % (v, k))
