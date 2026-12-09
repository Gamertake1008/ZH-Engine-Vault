"""Aufgabe 24: materialtest --scene sixteenbit auswerten, je Zeile (y 8, 32, ... 488, je 20 Pixel hoch).
   python sechzehn-auswertung.py a.bmp b.bmp [ref-in-a]
Je Zeile: Pixel anders, Hoechstabstand, b heller/dunkler. Mit ref-in-a zusaetzlich: jede Zeile von b
gegen die A8R8G8B8-Zeile von a mit demselben Modus (Bit-Wiederholung als Sollwert, nur R5G6B5-Zeilen)."""
import struct, sys

W, H = 1280, 720
NAMES = []
for f in ['R5G6B5', 'A1R5G5B5', 'A4R4G4B4', 'A8R8G8B8']:
    for e in ([''] if f == 'A8R8G8B8' else ['', ' Ersatz']):
        for m in ['direkt', 'mal 0x80', 'mal 0xB4']:
            NAMES.append(f'{f} {m}{e}')


def load(p):
    d = open(p, 'rb').read()
    off = struct.unpack_from('<I', d, 10)[0]
    w, h = struct.unpack_from('<ii', d, 18)
    bp = struct.unpack_from('<H', d, 28)[0] // 8
    stride = (w * bp + 3) & ~3
    def px(x, y):
        row = (abs(h) - 1 - y) if h > 0 else y
        i = off + row * stride + x * bp
        return d[i + 2], d[i + 1], d[i]
    return px


def compare(a, b, ya, yb):
    cnt = hell = dunkel = mx = 0
    for dy in range(20):
        for x in range(16, 16 + 1024):
            pa, pb = a(x, ya + dy), b(x, yb + dy)
            if pa != pb:
                cnt += 1
                mx = max(mx, max(abs(u - v) for u, v in zip(pa, pb)))
                s = sum(pb) - sum(pa)
                hell += s > 0
                dunkel += s < 0
    return cnt, mx, hell, dunkel


a, b = load(sys.argv[1]), load(sys.argv[2])
for i, n in enumerate(NAMES):
    y = 8 + 24 * i
    cnt, mx, hell, dunkel = compare(a, b, y, y)
    print(f'{n:32s} {cnt:6d} Pixel anders, hoechstens {mx}, b heller {hell}, dunkler {dunkel}')
if len(sys.argv) > 3:
    print('-- gegen die A8R8G8B8-Zeile von a (Bit-Wiederholung):')
    for i, n in enumerate(NAMES):
        if not n.startswith('R5G6B5'):
            continue
        mode = i % 3
        cnt, mx, hell, dunkel = compare(a, b, 8 + 24 * (18 + mode), 8 + 24 * i)
        print(f'{n:32s} {cnt:6d} Pixel anders, hoechstens {mx}, b heller {hell}, dunkler {dunkel}')
