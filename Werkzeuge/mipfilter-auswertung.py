"""Aufgabe 20: materialtest --scene mipfilter auswerten.
   python mipfilter-auswertung.py a.bmp b.bmp
1) Mess-Kacheln (Stufen einfarbig schwarz/weiss, Groessen 64..17): Grauwert in der Kachelmitte je Bild,
   LOD = log2(64/Groesse), dazu der lineare Sollwert (Bruchteil * 255 bzw. (1-Bruchteil) * 255).
2) Format-Zeilen (A8R8G8B8, R5G6B5, A1R5G5B5, L8): Pixel, die zwischen a und b abweichen, je Zeile,
   mit Hoechstabstand und wie oft b heller / dunkler ist."""
import math, struct, sys

W, H = 1280, 720


def load(p):
    d = open(p, 'rb').read()
    off = struct.unpack_from('<I', d, 10)[0]
    w, h = struct.unpack_from('<ii', d, 18)
    bpp = struct.unpack_from('<H', d, 28)[0]
    assert (w, abs(h)) == (W, H), (w, h)
    bp = bpp // 8
    stride = (w * bp + 3) & ~3
    def px(x, y):
        row = (abs(h) - 1 - y) if h > 0 else y
        i = off + row * stride + x * bp
        return d[i + 2], d[i + 1], d[i]   # r g b
    return px


a, b = load(sys.argv[1]), load(sys.argv[2])

# 1) Mess-Kacheln, Lage wie buildMipFilterScene
print('Mess-Kacheln: Groesse LOD Soll  a  b')
y, x = 16.0 + 4 * 90.0, 16.0
diff_tiles = 0
for size in range(64, 16, -1):
    if x + size > W - 16.0:
        x, y = 16.0, y + 72.0
    cx, cy = int(x + size / 2), int(y + size / 2)
    lod = math.log2(64.0 / size)
    frac = lod - math.floor(lod)
    soll = frac * 255 if math.floor(lod) == 0 else (1 - frac) * 255
    va, vb = a(cx, cy)[0], b(cx, cy)[0]
    if va != vb:
        diff_tiles += 1
    print(f'{size:3d} {lod:6.3f} {soll:6.1f} {va:4d} {vb:4d}' + ('' if va == vb else '   <-'))
    x += size + 6.0
print('Mess-Kacheln mit Unterschied:', diff_tiles, 'von 48')

# 2) Format-Zeilen
names = ['A8R8G8B8', 'R5G6B5', 'A1R5G5B5', 'L8']
for i, n in enumerate(names):
    y0 = 16 + i * 90
    cnt = heller = dunkler = mx = 0
    for yy in range(y0, y0 + 64):
        for xx in range(W):
            pa, pb = a(xx, yy), b(xx, yy)
            if pa != pb:
                cnt += 1
                d = max(abs(u - v) for u, v in zip(pa, pb))
                mx = max(mx, d)
                s = sum(pb) - sum(pa)
                heller += s > 0
                dunkler += s < 0
    print(f'Zeile {n}: {cnt} Pixel anders, hoechstens {mx}, b heller {heller}, b dunkler {dunkler}')
