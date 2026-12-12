"""a47-kurve.py: Aufloesekurve des D3D8 auf NVIDIA bei Kantenglaettung messen. Sucht Pixelpaare, die mit Glaettung
genau halb-halb gemischt sind: ohne Glaettung (a40/dx8) Farbe fg im einen, bg im Nachbarpixel, mit Glaettung beide
Pixel gleich, und DX11 (sRGB-Aufloesen) = sRGB-Mischung von fg und bg (+-1). Gibt je Kanal (fg, bg, DX8, DX11) aus."""
import sys, numpy as np, collections
sys.path.insert(0, 'D:/ZH-Messung/werkzeuge'); from bmp_lesen import bmp
def dec(c): c = c / 255.0; return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def enc(l): return 255 * np.where(l <= 0.0031308, l * 12.92, 1.055 * np.maximum(l, 0) ** (1 / 2.4) - 0.055)
B = 'D:/ZH-Messung/'
sets = [('messung1', f) for f in (300, 900, 1800, 3600)] + [('messung-wasser', f) for f in (2400, 3600)] + [('lights-out', f) for f in (300, 2400)]
rows = []
for rep, fr in sets:
    f = f'frame_{fr:06d}.bmp'
    N = bmp(f'{B}a40/dx8/{rep}/{f}').astype(int)
    for run in ('a44/lauf1', 'a44/s4-1', 'a44/s2-1'):
        A = bmp(f'{B}{run}/{rep}/dx8-1/{f}').astype(int); G = bmp(f'{B}{run}/{rep}/dx11-1/{f}').astype(int)
        for ax in (0, 1):
            sl0 = (slice(None, -1), slice(None)) if ax == 0 else (slice(None), slice(None, -1))
            sl1 = (slice(1, None), slice(None)) if ax == 0 else (slice(None), slice(1, None))
            fg, bg = N[sl0], N[sl1]; a0, a1 = A[sl0], A[sl1]; g0, g1 = G[sl0], G[sl1]
            mix = enc(0.5 * dec(fg) + 0.5 * dec(bg))
            ok = (np.abs(fg - bg).max(2) > 40) & (a0 == a1).all(2) & (g0 == g1).all(2) & (np.abs(g0 - mix) <= 1).all(2)
            for c in range(3):
                for x, y, d8, d11 in zip(fg[..., c][ok], bg[..., c][ok], a0[..., c][ok], g0[..., c][ok]): rows.append((x, y, d8, d11))
print('Paare (je Kanal):', len(rows))
cnt = collections.Counter(rows)
for (x, y, d8, d11), n in sorted(cnt.items(), key=lambda t: -t[1])[:40]: print(f'fg {x:3d} bg {y:3d}: DX8 {d8:3d}  DX11 {d11:3d}  lin {(x+y)/2:6.1f}  ({n}x)')
np.save(B + 'a46/kurve.npy', np.array(rows))
