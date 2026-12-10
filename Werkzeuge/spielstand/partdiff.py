import sys, os, struct
# Vergleicht CHUNK_Partition zweier Spielstaende (Format wie PartitionManager::xfer, PartitionCell::xfer,
# SightingInfo::xfer): Zellen (Sicht-Stufen je Spieler) und die Warteschlange der zurueckzunehmenden Aufdeckungen.
#   partdiff.py A.sav B.sav [max Zeilen]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from savediff import blocks

PLAYERS = 16

def parse(path):
    d = dict(blocks(path))['CHUNK_Partition']; i = 0
    ver = d[i]; i += 1
    size = struct.unpack_from('<f', d, i)[0]; i += 4
    n = struct.unpack_from('<i', d, i)[0]; i += 4
    cells = []
    for _ in range(n):
        i += 1
        cells.append(struct.unpack_from('<%dh' % (2 * PLAYERS), d, i)); i += 4 * PLAYERS
    queue = []
    if ver >= 2:
        q = struct.unpack_from('<i', d, i)[0]; i += 4
        for _ in range(q):
            i += 1
            x, y, z, far = struct.unpack_from('<4f', d, i); i += 16
            who = struct.unpack_from('<H', d, i)[0]; i += 2
            data = struct.unpack_from('<I', d, i)[0]; i += 4
            queue.append((round(x, 2), round(y, 2), round(z, 2), round(far, 2), hex(who), data))
    assert i == len(d), (i, len(d))
    return size, cells, queue

if __name__ == '__main__':
    sa, ca, qa = parse(sys.argv[1]); sb, cb, qb = parse(sys.argv[2]); lim = int(sys.argv[3]) if len(sys.argv) > 3 else 30
    print('Zellen', len(ca), len(cb), '| Warteschlange A', len(qa), 'B', len(qb))
    diff = [k for k in range(len(ca)) if ca[k] != cb[k]]
    print('Zellen anders:', len(diff))
    for k in diff[:lim]:
        pl = [p for p in range(PLAYERS) if ca[k][2*p:2*p+2] != cb[k][2*p:2*p+2]]
        print('  Zelle %d: ' % k + ', '.join('Spieler %d A %s B %s' % (p, ca[k][2*p:2*p+2], cb[k][2*p:2*p+2]) for p in pl))
    sa_, sb_ = list(qa), list(qb)
    for e in qa:
        if e in sb_: sb_.remove(e); sa_.remove(e)
    print('Warteschlange nur in A:', sa_)
    print('Warteschlange nur in B:', sb_)
    if not sa_ and not sb_ and qa != qb: print('Warteschlange: gleiche Eintraege, andere Reihenfolge')
