# Vergleicht zwei Bilder Pixel fuer Pixel; optional Rechtecke auslassen (x0,y0,x1,y1).
import sys
from PIL import Image, ImageChops
a = Image.open(sys.argv[1]).convert('RGB'); b = Image.open(sys.argv[2]).convert('RGB')
skip = [tuple(map(int, r.split(','))) for r in sys.argv[4:]]
w, h = a.size
pa, pb = a.load(), b.load()
diff = Image.new('RGB', a.size); pd = diff.load()
n = 0; maxd = 0; box = [w, h, 0, 0]
for y in range(h):
    for x in range(w):
        if any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in skip):
            continue
        ca, cb = pa[x, y], pb[x, y]
        if ca != cb:
            d = max(abs(ca[i] - cb[i]) for i in range(3)); maxd = max(maxd, d); n += 1
            pd[x, y] = (255, 0, 0)
            box = [min(box[0], x), min(box[1], y), max(box[2], x), max(box[3], y)]
        else:
            g = sum(ca) // 6; pd[x, y] = (g, g, g)
diff.save(sys.argv[3])
print(f'{n} Pixel anders ({100.0*n/(w*h):.3f} %), groesste Abweichung {maxd}, Bereich {box if n else "-"}')
