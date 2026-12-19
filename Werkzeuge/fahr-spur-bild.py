# Kollege 2026-12-19: Spurdatei der Pruefszene (fahr-spur-apply.py) -> SVG-Bild + Kennzahlen.
#   python -I fahr-spur-bild.py <spur.txt> <ausgabe.svg> [titel]
# Kennzahlen je Fahrzeug (nur Proben, in denen es sich > 1 Einheit bewegt):
#   weg      gefahrene Strecke
#   dreh     Summe der Richtungsaenderungen in Grad je 100 Einheiten Strecke (Zickzack-Mass)
#   knicke   Richtungswechsel ueber 45 Grad zwischen zwei Proben (5 Bilder)
#   steht    Proben ohne Bewegung zwischen zwei Fahrabschnitten (Stocken)
#   wege     neue Wege
import sys, math, collections
spur, out = sys.argv[1], sys.argv[2]
titel = sys.argv[3] if len(sys.argv) > 3 else spur
grid = {}
pos = collections.defaultdict(list)
gruppe = {}
wege = collections.defaultdict(list)
for line in open(spur):
    t = line.rstrip('\n').split(',')
    if t[0] == 'G':
        grid[int(t[1])] = t[2]
    elif t[0] == 'P':
        i = int(t[2]); pos[i].append((int(t[1]), float(t[4]), float(t[5]))); gruppe[i] = int(t[3])
    elif t[0] == 'W':
        i = int(t[2]); v = list(map(float, t[3:])); wege[i].append((int(t[1]), list(zip(v[0::2], v[1::2]))))

def kennzahlen(ps):
    weg = dreh = 0.0; knicke = steht = 0; lastdir = None; still = 0
    for (f0, x0, y0), (f1, x1, y1) in zip(ps, ps[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        if d < 1.0:
            still += 1; continue
        if lastdir is not None and still:
            steht += still
        still = 0
        a = math.atan2(y1 - y0, x1 - x0)
        if lastdir is not None:
            da = abs((a - lastdir + math.pi) % (2 * math.pi) - math.pi)
            dreh += math.degrees(da)
            if da > math.radians(45): knicke += 1
        lastdir = a; weg += d
    return weg, dreh, knicke, steht

C = 10.0  # Weltheinheiten je Zelle
S = 3.0   # Pixel je Zelle
H = max(grid) + 1 if grid else 1
W = max(len(r) for r in grid.values()) if grid else 1
farbe = {'#': '#555', 'c': '#a89070', 'w': '#6a9ad0', 'r': '#887', 'x': '#333', 'b': '#943'}
def px(x, y): return (x / C * S, (H - y / C) * S)
o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*S:.0f}" height="{H*S+60:.0f}" viewBox="0 0 {W*S:.0f} {H*S+60:.0f}" font-family="sans-serif">',
     f'<rect width="100%" height="100%" fill="#e8e6dc"/>']
for j, row in grid.items():
    i = 0
    while i < len(row):
        z = row[i]
        if z in farbe:
            k = i
            while k < len(row) and row[k] == z: k += 1
            o.append(f'<rect x="{i*S:.0f}" y="{(H-1-j)*S:.0f}" width="{(k-i)*S:.0f}" height="{S:.0f}" fill="{farbe[z]}"/>')
            i = k
        else:
            i += 1
pal = ['#d62728', '#1f77b4', '#2ca02c', '#9467bd', '#ff7f0e', '#17becf', '#e377c2', '#8c564b', '#bcbd22', '#7f7f7f', '#000000', '#444488']
summe = [0.0, 0.0, 0, 0, 0]
zeilen = []
for n, i in enumerate(sorted(pos)):
    c = pal[n % len(pal)]
    for f, pts in wege[i]:
        d = ' '.join(f'{px(x, y)[0]:.1f},{px(x, y)[1]:.1f}' for x, y in pts)
        o.append(f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="0.6" stroke-dasharray="3,2" opacity="0.5"/>')
    d = ' '.join(f'{px(x, y)[0]:.1f},{px(x, y)[1]:.1f}' for f, x, y in pos[i])
    o.append(f'<polyline points="{d}" fill="none" stroke="{c}" stroke-width="1.2" opacity="0.9"/>')
    weg, dreh, kn, st = kennzahlen(pos[i])
    summe[0] += weg; summe[1] += dreh; summe[2] += kn; summe[3] += st; summe[4] += len(wege[i])
    zeilen.append(f'{i:6d} {"Gruppe" if gruppe[i]==0 else "einzeln":7s} weg {weg:7.0f}  dreh/100 {100*dreh/max(weg,1):6.1f}  knicke {kn:4d}  steht {st:4d}  wege {len(wege[i]):3d}')
# Wendungen ueber 90 Grad (rot) und Stau-Ereignisse aus <spur>.ereignisse
import os
for i in sorted(pos):
    ps = pos[i]; last = None
    for (f0, x0, y0), (f1, x1, y1) in zip(ps, ps[1:]):
        if math.hypot(x1 - x0, y1 - y0) < 1.0: continue
        a = math.atan2(y1 - y0, x1 - x0)
        if last is not None and abs((a - last + math.pi) % (2 * math.pi) - math.pi) > math.pi / 2:
            X, Y = px(x0, y0); o.append(f'<circle cx="{X:.1f}" cy="{Y:.1f}" r="1.6" fill="none" stroke="red" stroke-width="0.5"/>')
        last = a
ef = spur + '.ereignisse'
ereig = collections.Counter()
if os.path.exists(ef):
    ec = {'1': 'black', '2': '#f80', '3': '#f80', '4': '#90f', '5': '#0a0'}
    for line in open(ef):
        t = line.split(',')
        if t[0] != 'E' or len(t) < 7: continue
        ereig[t[3]] += 1
        X, Y = px(float(t[4]), float(t[5]))
        o.append(f'<rect x="{X-1:.1f}" y="{Y-1:.1f}" width="2" height="2" fill="{ec.get(t[3], "gray")}"/>')
gesamt = f'gesamt: weg {summe[0]:.0f}, Drehung je 100 Einheiten {100*summe[1]/max(summe[0],1):.1f} Grad, Knicke {summe[2]}, Stocken {summe[3]}, neue Wege {summe[4]}'
o.append(f'<text x="8" y="{H*S+22:.0f}" font-size="16">{titel}</text>')
o.append(f'<text x="8" y="{H*S+46:.0f}" font-size="14">{gesamt}</text>')
o.append('</svg>')
open(out, 'w', encoding='utf-8').write('\n'.join(o))
print('\n'.join(zeilen)); print(gesamt); print('Ereignisse', dict(ereig))
