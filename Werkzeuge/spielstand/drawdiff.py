import sys, os, struct
# Vergleicht CHUNK_GameClient zweier Spielstaende (Format wie GameClient::xfer): Drawable fuer Drawable,
# zugeordnet ueber die Objekt-ID (Drawables ohne Objekt ueber Vorlage und Reihenfolge).
#   drawdiff.py A.sav B.sav [max Zeilen]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from savediff import blocks

def rstr(d, i):
    n = d[i]; return d[i + 1:i + 1 + n].decode('latin1'), i + 1 + n

def parse(path):
    d = dict(blocks(path))['CHUNK_GameClient']; i = 0
    ver = d[i]; i += 1
    frame = struct.unpack_from('<I', d, i)[0]; i += 4
    i += 1  # TOC-Version
    tocn = struct.unpack_from('<I', d, i)[0]; i += 4
    toc = {}
    for _ in range(tocn):
        name, i = rstr(d, i); tid = struct.unpack_from('<H', d, i)[0]; i += 2; toc[tid] = name
    n = struct.unpack_from('<H', d, i)[0]; i += 2
    draws = []
    for _ in range(n):
        tid = struct.unpack_from('<H', d, i)[0]; i += 2
        size = struct.unpack_from('<i', d, i)[0]; i += 4
        oid = struct.unpack_from('<I', d, i)[0]
        draws.append((toc[tid], oid, d[i + 4:i + size])); i += size
    brief = struct.unpack_from('<i', d, i)[0] if ver >= 2 else 0
    return frame, draws, brief, d[i:]

if __name__ == '__main__':
    fa, da, ba, ra = parse(sys.argv[1]); fb, db, bb, rb = parse(sys.argv[2]); lim = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    print('Client-Frame A', fa, 'B', fb, '| Drawables A', len(da), 'B', len(db), '| Briefing A', ba, 'B', bb, '| Rest gleich' if ra == rb else '| Rest anders')
    def key(lst):
        out = {}; seen = {}
        for name, oid, data in lst:
            if oid: out[('obj', oid)] = (name, data)
            else:
                k = seen.get(name, 0); seen[name] = k + 1; out[('frei', name, k)] = (name, data)
        return out
    ka, kb = key(da), key(db)
    print('nur in A:', [k for k in ka if k not in kb][:lim])
    print('nur in B:', [k for k in kb if k not in ka][:lim])
    diff = [k for k in ka if k in kb and ka[k][1] != kb[k][1]]
    print('anders:', len(diff), 'von', len([k for k in ka if k in kb]))
    order = [x[1] for x in da if x[1]] == [x[1] for x in db if x[1]]
    print('Reihenfolge der Objekt-Drawables gleich:', order)
    for k in diff[:lim]:
        a, b = ka[k][1], kb[k][1]
        j = next((x for x in range(min(len(a), len(b))) if a[x] != b[x]), min(len(a), len(b)))
        print('  %-40s %-22s len %d/%d erste@%d  A %s  B %s' % (ka[k][0][:40], k, len(a), len(b), j, a[j:j+12].hex(), b[j:j+12].hex()))
