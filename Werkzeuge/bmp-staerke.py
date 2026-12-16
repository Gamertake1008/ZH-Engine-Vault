"""Anteil der Pixel je Abweichungsstufe zwischen zwei BMP (ohne Zusatzpakete): bmp-staerke.py a.bmp b.bmp"""
import sys
def lies(p):
    d = open(p, 'rb').read()
    off = int.from_bytes(d[10:14], 'little'); w = int.from_bytes(d[18:22], 'little')
    h = int.from_bytes(d[22:26], 'little', signed=True); bpp = int.from_bytes(d[28:30], 'little') // 8
    return d, off, w, abs(h), bpp, (w * bpp + 3) & ~3
d1, o, w, h, bpp, row = lies(sys.argv[1]); d2 = lies(sys.argv[2])[0]
stufen = [1, 4, 8, 16, 32, 64]; z = [0] * len(stufen)
for y in range(h):
    a = d1[o + y * row:o + y * row + w * bpp]; b = d2[o + y * row:o + y * row + w * bpp]
    if a == b: continue
    for x in range(0, w * bpp, bpp):
        m = max(abs(a[x] - b[x]), abs(a[x+1] - b[x+1]), abs(a[x+2] - b[x+2]))
        for i, s in enumerate(stufen):
            if m >= s: z[i] += 1
print('  '.join(f'>={s}: {100.0*c/(w*h):.2f}%' for s, c in zip(stufen, z)))
