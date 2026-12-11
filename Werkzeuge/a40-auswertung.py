"""Aufgabe 40/41: Bilder mehrerer Laeufe je Replay und Frame vergleichen.
  python a40-auswertung.py <ordner> <dx8-lauf> <alt-lauf> <neu-lauf> [<neu2-lauf>]
Je Bild: Pixel anders (Kanal-Max > 0) und > 8, fuer alt-neu, neu-neu2, dx8-alt, dx8-neu.
Wo alt und neu verschieden sind: liegt neu naeher an DX8 (Summe |neu-dx8| gegen |alt-dx8| auf den geaenderten Pixeln)?"""
import sys, os, glob
import numpy as np
sys.path.insert(0, 'D:/ZH-Messung/werkzeuge')
from bmp_lesen import bmp

root, d8, alt, neu = sys.argv[1:5]
neu2 = sys.argv[5] if len(sys.argv) > 5 else None

def lade(lauf, rep, f):
    p = os.path.join(root, lauf, rep, f)
    return bmp(p).astype(np.int16) if os.path.exists(p) else None

def zahl(a, b):
    if a is None or b is None:
        return 'fehlt'
    d = np.abs(a - b).max(axis=2)
    return f'{int((d > 0).sum())}/{int((d > 8).sum())}'

summe = {'alt-neu': 0, 'neu-neu2': 0}
print(f'{"Bild":40s} {"alt-neu":>10s} {"neu-neu2":>10s} {"dx8-alt":>12s} {"dx8-neu":>12s}  naeher')
for rep in sorted(os.listdir(os.path.join(root, neu))):
    if not os.path.isdir(os.path.join(root, neu, rep)):
        continue
    for f in sorted(os.path.basename(p) for p in glob.glob(os.path.join(root, neu, rep, 'frame_*.bmp'))):
        a8, aa, an = lade(d8, rep, f), lade(alt, rep, f), lade(neu, rep, f)
        an2 = lade(neu2, rep, f) if neu2 else None
        an_alt = zahl(aa, an)
        naeher = ''
        if aa is not None and an is not None and a8 is not None:
            m = np.abs(aa - an).max(axis=2) > 0
            if m.any():
                summe['alt-neu'] += 1
                ea = int(np.abs(aa - a8)[m].sum()); en = int(np.abs(an - a8)[m].sum())
                gleich_alt = int((np.abs(aa - a8).max(axis=2)[m] == 0).sum()); gleich_neu = int((np.abs(an - a8).max(axis=2)[m] == 0).sum())
                naeher = f'|alt-dx8| {ea} |neu-dx8| {en}; =dx8 alt {gleich_alt} neu {gleich_neu}'
        nn = zahl(an, an2) if neu2 else '-'
        if neu2 and an2 is not None and an is not None and (np.abs(an - an2).max() > 0):
            summe['neu-neu2'] += 1
        print(f'{rep + "/" + f:40s} {an_alt:>10s} {nn:>10s} {zahl(a8, aa):>12s} {zahl(a8, an):>12s}  {naeher}')
print('Bilder alt != neu:', summe['alt-neu'], ' neu != neu2:', summe['neu-neu2'])
