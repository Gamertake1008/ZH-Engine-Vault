"""Schritt 7: Ausschnitt um die groesste Haeufung abweichender Pixel (>Schwelle) als PNG: DX8 | DX11 | Abweichung x8, je 4fach vergroessert.
  python s7-ausschnitt.py <OutDir> <replay> <frame> <ziel.png> [schwelle=8] [groesse=64]"""
import sys, os, numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def bmp(p):
    return np.asarray(Image.open(p).convert('RGB')).astype(int)
root, rep, fr, out = sys.argv[1:5]; thr = int(sys.argv[5]) if len(sys.argv)>5 else 8; S = int(sys.argv[6]) if len(sys.argv)>6 else 64
f = 'frame_%06d.bmp' % int(fr)
pa, pb = (os.path.join(root, rep, 'dx8-1', f), os.path.join(root, rep, 'dx11-1', f)) if os.path.isdir(os.path.join(root, rep, 'dx8-1')) else (os.path.join(root, 'dx8', rep, f), os.path.join(root, 'dx11', rep, f))  # dx8-dx11-compare.ps1 or all-maps.py layout
a = bmp(pa); b = bmp(pb); d = np.abs(a-b).max(axis=2)
m = (d > thr).astype(int); H, W = m.shape
ii = m.cumsum(0).cumsum(1); best = (-1, 0, 0)
for y in range(0, H-S, 8):
    for x in range(0, W-S, 8):
        s = ii[y+S-1, x+S-1] - (ii[y-1, x+S-1] if y else 0) - (ii[y+S-1, x-1] if x else 0) + (ii[y-1, x-1] if x and y else 0)
        if s > best[0]: best = (s, y, x)
_, y, x = best
crop = lambda img: img[y:y+S, x:x+S]
dd = np.clip(np.repeat(crop(d)[:, :, None], 3, 2) * 8, 0, 255)
row = np.concatenate([crop(a), np.full((S, 2, 3), 255), crop(b), np.full((S, 2, 3), 255), dd], 1).astype(np.uint8)
Image.fromarray(row).resize((row.shape[1]*4, row.shape[0]*4), Image.NEAREST).save(out)
print('Ausschnitt x', x, 'y', y, 'Pixel >', thr, ':', best[0], '| im ganzen Bild', int((d > thr).sum()))
