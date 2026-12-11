"""Schritt 7: Sind die festen Pixel ueber der Schwelle (s7-stabil.py) Kantenpixel? Ein Pixel gilt als Kante, wenn der
Wert der einen Seite (bis zur Schwelle genau) in der 3x3-Nachbarschaft der anderen vorkommt, in beide Richtungen.
  python s7-kanten.py <ordner> <stabil-ausgabe.txt> [a=dx8] [b=dx11] [schwelle=8]"""
import sys, os, re, numpy as np
from PIL import Image
root, txt = sys.argv[1], sys.argv[2]
A = sys.argv[3] if len(sys.argv) > 3 else 'dx8'; B = sys.argv[4] if len(sys.argv) > 4 else 'dx11'; thr = int(sys.argv[5]) if len(sys.argv) > 5 else 8
L = lambda p: np.asarray(Image.open(p).convert('RGB')).astype(int)
def nah(x, img, y0, x0):  # kommt x in der 3x3-Nachbarschaft von img(y0,x0) vor?
    h, w, _ = img.shape
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            y, xx = y0 + dy, x0 + dx
            if 0 <= y < h and 0 <= xx < w and np.abs(img[y, xx] - x).max() <= thr: return True
    return False
kante = 0; rest = []
for line in open(txt):
    m = re.match(r'(\S+)\s+(\d{6}) .* fest\s+(\d+)', line)
    if not m or m.group(3) == '0': continue
    k, fr = m.group(1), m.group(2); f = f'frame_{fr}.bmp'
    a = L(os.path.join(root, A, k, f)); b = L(os.path.join(root, B, k, f)); d = np.abs(a - b).max(axis=2)
    for y, x in zip(*np.nonzero(d > thr)):
        if nah(b[y, x], a, y, x) and nah(a[y, x], b, y, x): kante += 1
        else: rest.append((k, fr, int(x), int(y), int(d[y, x]), tuple(a[y, x]), tuple(b[y, x])))
print(f'Kantenpixel {kante}, keine Kante {len(rest)}')
for r in rest: print('  ', *r)
