"""Aufgabe 41: je Kartenbild neu gegen neu2 (Eigenrauschen), alt gegen neu, und fest >8 gegen DX8 (beide DX8-Laeufe, beide neu-Laeufe).
  python a41-auswertung.py <a41-ordner>/<karten|kampagne> <s7b-ordner>/<karten|kampagne>"""
import sys, os, glob, numpy as np
sys.path.insert(0, 'D:/ZH-Messung/werkzeuge'); from bmp_lesen import bmp
o, ref = sys.argv[1:3]
def L(*p):
    q = os.path.join(*p); return bmp(q).astype(np.int16) if os.path.exists(q) else None
nn_b = an_b = fest_n = fest_a = 0; an_stabil = an_tot = 0; zeilen = []
for p in sorted(glob.glob(os.path.join(o, 'neu', '*', 'frame_*.bmp'))):
    k, f = p.split(os.sep)[-2], os.path.basename(p)
    n1, n2, a = L(p), L(o, 'neu2', k, f), L(o, 'alt', k, f)
    d1, d2 = L(ref, 'dx8', k, f), L(ref, 'dx8-2', k, f)
    if n2 is None or a is None: zeilen.append(f'{k}/{f} fehlt'); continue
    nn = np.abs(n1 - n2).max(2) > 0; an = np.abs(a - n1).max(2) > 0
    if nn.any(): nn_b += 1
    if an.any():
        an_b += 1; an_tot += int(an.sum()); an_stabil += int((an & ~nn).sum())
    fn = fa = 0
    if d1 is not None and d2 is not None:
        g8 = lambda x, y: np.abs(x - y).max(2) > 8
        dd = ~(np.abs(d1 - d2).max(2) > 0)
        fn = int((g8(n1, d1) & g8(n2, d1) & dd).sum()); fa = int((g8(a, d1) & dd).sum())
        fest_n += fn; fest_a += fa
    if nn.any() or an.any():
        zeilen.append(f'{k}/{f}: neu-neu2 {int(nn.sum())}, alt-neu {int(an.sum())} (davon neu stabil {int((an & ~nn).sum())}), fest>8 alt {fa} neu {fn}')
print('\n'.join(zeilen))
print(f'Bilder neu!=neu2: {nn_b}; alt!=neu: {an_b} ({an_tot} Pixel, davon neu stabil {an_stabil}); fest >8 gegen DX8: alt {fest_a}, neu {fest_n}')
