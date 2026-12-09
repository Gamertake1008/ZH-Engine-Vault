"""Anteil der Abweichungen a!=b, die in der Maske m1!=m2 liegen: python maske-anteil.py a b m1 m2"""
import sys, struct
def load(f):
    d = open(f, 'rb').read(); off = struct.unpack_from('<I', d, 10)[0]; w, h = struct.unpack_from('<ii', d, 18)
    bp = struct.unpack_from('<H', d, 28)[0] // 8; st = (w * bp + 3) & ~3
    return d, off, w, abs(h), bp, st
A, B, M1, M2 = [load(f) for f in sys.argv[1:5]]
d, off, w, h, bp, st = A
cnt = {'in': [0, 0], 'out': [0, 0]}
for y in range(h):
    base = off + y * st
    ra = A[0][base:base + w * bp]; rb = B[0][base:base + w * bp]
    if ra == rb: continue
    m1 = M1[0][base:base + w * bp]; m2 = M2[0][base:base + w * bp]
    for x in range(0, w * bp, bp):
        if ra[x:x+3] != rb[x:x+3]:
            big = max(abs(ra[x+i] - rb[x+i]) for i in range(3)) > 8
            k = 'in' if m1[x:x+3] != m2[x:x+3] else 'out'
            cnt[k][1 if big else 0] += 1
print('Baum: %d (<=8) %d (>8)   sonst: %d (<=8) %d (>8)' % (cnt['in'][0], cnt['in'][1], cnt['out'][0], cnt['out'][1]))
