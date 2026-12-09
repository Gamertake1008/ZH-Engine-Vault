"""zwei-ports.py base.bmp a.bmp b.bmp: Pixel, in denen a und b verschieden sind, gegen die Basis.
Gibt aus: anders (a != b), davon a==Basis, b==Basis, keiner; Pixel ueber 8 gegen Basis fuer a und b
(nur in den Pixeln mit a != b), und wie viele a != b selbst ueber 8 sind."""
import struct, sys


def bmp(p):
    d = open(p, 'rb').read()
    off = struct.unpack_from('<I', d, 10)[0]
    w, h = struct.unpack_from('<ii', d, 18)
    bp = struct.unpack_from('<H', d, 28)[0] // 8
    st = (w * bp + 3) & ~3
    rows = []
    for y in range(abs(h)):
        sy = h - 1 - y if h > 0 else y
        rows.append(d[off + sy * st: off + sy * st + w * bp])
    return w, abs(h), bp, rows


w, h, bp, B = bmp(sys.argv[1])
_, _, _, A = bmp(sys.argv[2])
_, _, _, C = bmp(sys.argv[3])
anders = a_gleich = b_gleich = keiner = a8 = b8 = ab8 = 0
for y in range(h):
    rb, ra, rc = B[y], A[y], C[y]
    if ra == rc:
        continue
    for x in range(0, w * bp, bp):
        pa, pc = ra[x:x + 3], rc[x:x + 3]
        if pa == pc:
            continue
        pb = rb[x:x + 3]
        anders += 1
        if pa == pb:
            a_gleich += 1
        elif pc == pb:
            b_gleich += 1
        else:
            keiner += 1
        if max(abs(i - j) for i, j in zip(pa, pb)) > 8:
            a8 += 1
        if max(abs(i - j) for i, j in zip(pc, pb)) > 8:
            b8 += 1
        if max(abs(i - j) for i, j in zip(pa, pc)) > 8:
            ab8 += 1
print(f'anders {anders} a=Basis {a_gleich} b=Basis {b_gleich} keiner {keiner} | ueber8: a {a8} b {b8} | a-b ueber8 {ab8}')
