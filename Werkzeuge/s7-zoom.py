"""Schritt 7: Ausschnitt um die festen Pixel >Schwelle: A | B | Maske (rot >Schwelle, gruen Staerke), vergroessert, als PNG.
  python s7-zoom.py <a.bmp> <b.bmp> <aus.png> [schwelle=8] [breite=120] [hoehe=70] [faktor=5] [nr=0 (welche Haeufung)]"""
import sys, struct, subprocess, numpy as np
sys.path.insert(0, __file__.rsplit('\\',1)[0] if '\\' in __file__ else '.'); from bmp_lesen import bmp
A, B, out = sys.argv[1:4]; thr = int(sys.argv[4]) if len(sys.argv) > 4 else 8
W = int(sys.argv[5]) if len(sys.argv) > 5 else 120; H = int(sys.argv[6]) if len(sys.argv) > 6 else 70; F = int(sys.argv[7]) if len(sys.argv) > 7 else 5
a, b = bmp(A), bmp(B); d = np.abs(a - b).max(axis=2); ys, xs = np.nonzero(d > thr)
if not len(ys): print('keine Pixel ueber', thr); sys.exit()
# dichteste Stelle: Fenster mit den meisten Pixeln
best = max(range(len(ys)), key=lambda i: ((abs(xs - xs[i]) < W // 2) & (abs(ys - ys[i]) < H // 2)).sum())
x0 = int(np.clip(xs[best] - W // 2, 0, a.shape[1] - W)); y0 = int(np.clip(ys[best] - H // 2, 0, a.shape[0] - H))
s = (slice(y0, y0 + H), slice(x0, x0 + W)); m = np.zeros((H, W, 3), int); m[..., 2] = np.where(d[s] > thr, 255, 0); m[..., 1] = np.minimum(d[s] * 30, 255)
z = np.concatenate([a[s], b[s], m], axis=1).repeat(F, 0).repeat(F, 1).astype(np.uint8)
h, w, _ = z.shape; row = (w * 3 + 3) & ~3; data = b''.join(z[y].tobytes() + b'\0' * (row - w * 3) for y in range(h - 1, -1, -1))
tmp = out[:-4] + '.bmp'; open(tmp, 'wb').write(b'BM' + struct.pack('<IHHI', 54 + len(data), 0, 0, 54) + struct.pack('<IiiHHIIiiII', 40, w, h, 1, 24, 0, len(data), 2835, 2835, 0, 0) + data)
subprocess.run(['powershell', '-c', f"Add-Type -AssemblyName System.Drawing; $b=[Drawing.Bitmap]::new('{tmp}'); $b.Save('{out}',[Drawing.Imaging.ImageFormat]::Png); $b.Dispose()"])
print(f'Ausschnitt x {x0}..{x0+W} y {y0}..{y0+H}, Pixel >{thr} darin {int((d[s] > thr).sum())} von {len(ys)}')
