"""Vergleicht zwei BMP (24/32 Bit) Pixel fuer Pixel, ohne Zusatzpakete: Anzahl, groesste Abweichung, Bereich."""
import sys
def lies(p):
    d = open(p, 'rb').read()
    off = int.from_bytes(d[10:14], 'little'); w = int.from_bytes(d[18:22], 'little')
    h = int.from_bytes(d[22:26], 'little', signed=True); bpp = int.from_bytes(d[28:30], 'little') // 8
    row = (w * bpp + 3) & ~3
    return d, off, w, abs(h), bpp, row, h > 0
a = lies(sys.argv[1]); b = lies(sys.argv[2])
d1, o1, w, h, bpp, row, unten = a; d2, o2 = b[0], b[1]
assert (w, h, bpp) == b[2:5]
n = 0; maxd = 0; box = [w, h, -1, -1]
for y in range(h):
    r1 = d1[o1 + y * row:o1 + y * row + w * bpp]; r2 = d2[o2 + y * row:o2 + y * row + w * bpp]
    if r1 == r2:
        continue
    yy = h - 1 - y if unten else y
    for x in range(w):
        p1 = r1[x * bpp:x * bpp + 3]; p2 = r2[x * bpp:x * bpp + 3]
        if p1 != p2:
            n += 1; maxd = max(maxd, max(abs(p1[i] - p2[i]) for i in range(3)))
            box = [min(box[0], x), min(box[1], yy), max(box[2], x), max(box[3], yy)]
print(f'{n} Pixel anders ({100.0 * n / (w * h):.3f} %), groesste Abweichung {maxd}, Bereich {box if n else "-"}')
