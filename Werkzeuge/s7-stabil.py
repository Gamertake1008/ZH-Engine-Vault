"""Schritt 7: Welche Pixel ueber der Schwelle sind ein fester Unterschied DX8 gegen DX11 und welche nur Zeitrauschen?
Braucht zwei Laeufe je exe (Aufbau <ordner>/<lauf>/<karte>/frame_*.bmp, wie all-maps.py/s7-parallel.py).
Ein Pixel zaehlt als fest, wenn er in allen vier Paarungen (a1/a2 gegen b1/b2) ueber der Schwelle liegt.
Der Rest ist Rauschen (mindestens ein Lauf gleicht der anderen Seite).
  python s7-stabil.py <ordner> [a1=dx8] [a2=dx8-2] [b1=dx11] [b2=dx11-2] [schwelle=8] [--ohne karte1,karte2]
Ausgabe je Bild mit festen Pixeln: Anzahl fest, groesste Abweichung, Kasten; dazu Rauschen je Lauf (a1 gegen a2, b1 gegen b2)."""
import sys, os, numpy as np
from PIL import Image
args = [x for x in sys.argv[1:]]
ohne = set()
if '--ohne' in args:
    i = args.index('--ohne'); ohne = {m.strip() for m in args[i + 1].split(',')}; del args[i:i + 2]
root = args[0]
a1, a2, b1, b2 = (args[1:5] + ['dx8', 'dx8-2', 'dx11', 'dx11-2'][len(args[1:5]):])[:4]
thr = int(args[5]) if len(args) > 5 else 8
def img(lauf, k, f): return np.asarray(Image.open(os.path.join(root, lauf, k, f)).convert('RGB')).astype(int)
def dif(x, y): return np.abs(x - y).max(axis=2)
n = 0; fest_bilder = 0; fest_sum = 0; rausch_a = 0; rausch_b = 0; karten_fest = set()
for k in sorted(os.listdir(os.path.join(root, a1))):
    if k in ohne or not os.path.isdir(os.path.join(root, a1, k)): continue
    for f in sorted(x for x in os.listdir(os.path.join(root, a1, k)) if x.endswith('.bmp')):
        A1, A2, B1, B2 = (img(l, k, f) for l in (a1, a2, b1, b2)); n += 1
        ra = int((dif(A1, A2) > 0).sum()); rb = int((dif(B1, B2) > 0).sum())
        rausch_a += ra > 0; rausch_b += rb > 0
        d11 = dif(A1, B1)
        fest = (d11 > thr) & (dif(A1, B2) > thr) & (dif(A2, B1) > thr) & (dif(A2, B2) > thr)
        roh = int((d11 > thr).sum()); nf = int(fest.sum())
        if roh or nf:
            ys, xs = np.nonzero(fest)
            box = (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if nf else None
            mx = int(d11[fest].max()) if nf else 0
            print(f'{k:28s} {f[6:12]} >{thr} roh {roh:5d} fest {nf:5d} max {mx:3d} Kasten {box}  Rauschen {a1}/{a2} {ra} {b1}/{b2} {rb}')
        if nf: fest_bilder += 1; fest_sum += nf; karten_fest.add(k)
print(f'{n} Bilder; Bilder mit festen Pixeln >{thr}: {fest_bilder} ({fest_sum} Pixel) auf {len(karten_fest)} Karten: {",".join(sorted(karten_fest))}')
print(f'Bilder mit Rauschen: {a1}/{a2} {rausch_a}, {b1}/{b2} {rausch_b}')
