"""a46-auswertung.py <dir> <n> [<n> ...]: je Schnitt N fest ueber 8 (kleinste Abweichung ueber alle Paare
DX8 gegen DX11, je 2 Laeufe), Rauschen je Seite, und die neuen festen Pixel gegen den vorigen Schnitt."""
import sys, numpy as np
sys.path.insert(0, 'D:/ZH-Messung/werkzeuge'); from bmp_lesen import bmp
d = sys.argv[1]; prev = None; f = 'frame_000300.bmp'
for n in sys.argv[2:]:
    a = [bmp(f'{d}/n{n}-dx8-{i}/{f}').astype(int) for i in (1, 2)]
    b = [bmp(f'{d}/n{n}-dx11-{i}/{f}').astype(int) for i in (1, 2)]
    m = np.min([np.abs(x - y).max(2) for x in a for y in b], axis=0)
    s8 = int((np.abs(a[0] - a[1]).max(2) > 8).sum()); s11 = int((np.abs(b[0] - b[1]).max(2) > 8).sum())
    fix = m > 8
    neu = int((fix & ~prev).sum()) if prev is not None else int(fix.sum())
    print(f'N={n:>4}: fest>8 {int(fix.sum()):5d} (max {int(m.max()):3d}), fest>0 {int((m>0).sum()):6d}, neu {neu:5d} | Rauschen>8 DX8 {s8} DX11 {s11}')
    prev = fix
