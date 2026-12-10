import sys, os, struct
# Liest den Block CHUNK_TeamFactory (Format wie TeamFactory/TeamPrototype/Team::xfer in Team.cpp)
# und schreibt je Team eine Zeile. teamdump.py A.sav [B.sav] -> bei zwei Dateien nur die Unterschiede.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from savediff import blocks

class R:
    def __init__(s, d): s.d = d; s.i = 0
    def u8(s): v = s.d[s.i]; s.i += 1; return v
    def u16(s): v = struct.unpack_from('<H', s.d, s.i)[0]; s.i += 2; return v
    def i32(s): v = struct.unpack_from('<i', s.d, s.i)[0]; s.i += 4; return v
    def u32(s): v = struct.unpack_from('<I', s.d, s.i)[0]; s.i += 4; return v
    def astr(s): n = s.u8(); v = s.d[s.i:s.i+n].decode('latin1'); s.i += n; return v

def relmap(r):
    r.u8(); n = r.u16(); return tuple((r.u32(), r.i32()) for _ in range(n))

def teams(path):
    r = R(dict(blocks(path))['CHUNK_TeamFactory'])
    r.u8(); counter = r.u32(); nproto = r.u16(); out = {}; order = []
    for _ in range(nproto):
        pid = r.u32(); ver = r.u8(); owner = r.i32()
        attack = r.astr() if ver >= 2 else ''
        r.u8(); r.u8(); prio = r.i32(); ninst = r.u16()
        for _ in range(ninst):
            tid = r.u32(); r.u8(); assert r.u32() == tid
            members = [r.u32() for _ in range(r.u16())]
            state = r.astr(); flags = bytes(r.u8() for _ in range(7))
            thr = r.i32(); cur = r.i32(); wp = r.u32()
            ng = r.u16(); gen = bytes(r.u8() for _ in range(ng))
            rec = (r.u8(), r.u8()); target = r.u32()
            trel = relmap(r); prel = relmap(r)
            out[tid] = dict(proto=pid, owner=owner, members=members, state=state, flags=flags.hex(),
                            thr=thr, cur=cur, wp=wp, gen=gen.hex(), rec=rec, target=target, trel=trel, prel=prel)
            order.append(tid)
    assert r.i == len(r.d), (r.i, len(r.d))
    return counter, out, order

if __name__ == '__main__':
    ca, ta, oa = teams(sys.argv[1])
    if len(sys.argv) == 2:
        print('Zaehler', ca)
        for t in oa: print(t, ta[t])
        sys.exit()
    cb, tb, ob = teams(sys.argv[2])
    print('Zaehler A', ca, 'B', cb, '| Teams A', len(ta), 'B', len(tb))
    for t in sorted(set(ta) | set(tb)):
        a, b = ta.get(t), tb.get(t)
        if a is None: print('nur B', t, b); continue
        if b is None: print('nur A', t, a); continue
        for k in a:
            if a[k] != b[k]:
                same_set = k == 'members' and sorted(a[k]) == sorted(b[k])
                print('Team %d Proto %d %s: A %s | B %s%s' % (t, a['proto'], k, a[k], b[k], '  (nur Reihenfolge)' if same_set else ''))
    if [t for t in oa if t in tb] != [t for t in ob if t in ta]:
        print('Reihenfolge der Teams anders')
