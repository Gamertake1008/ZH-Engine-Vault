"""Aufgabe 39: materialtest --scene mipround auswerten. Je Quadrat (Liste aus --list) der Anteil der Pixel, die Stufe k+1 zeigen.
  python mipround-auswertung.py <liste.txt> <a.bmp> [b.bmp ...]"""
import sys, re, numpy as np
sys.path.insert(0, 'D:/ZH-Messung/werkzeuge'); from bmp_lesen import bmp
rows = [tuple(map(float, m.groups())) for m in re.finditer(r'k (\d+)\s+(\d+)\s+LOD ([\d.]+)\s+Groesse ([\d.]+)\s+x ([\d.]+) y ([\d.]+)', open(sys.argv[1]).read())]
ims = [bmp(p) for p in sys.argv[2:]]
for k in range(4):
    print(f'k {k}: Anteil Stufe {k+1} je LOD (' + ' / '.join(sys.argv[2:]) + ')')
    for kk, i, lod, size, x, y in rows:
        if kk != k: continue
        x0, y0, x1, y1 = int(np.ceil(x)) + 1, int(np.ceil(y)) + 1, int(x + size) - 1, int(y + size) - 1
        vals = []
        for a in ims:
            t = a[y0:y1, x0:x1, 1]; white = (t > 128).mean()
            frac = white if (k + 1) % 2 == 1 else 1 - white   # Stufe k+1 ungerade = weiss
            vals.append(frac)
        print(f'  LOD {lod:.3f}  ' + '  '.join(f'{v:5.2f}' for v in vals))
