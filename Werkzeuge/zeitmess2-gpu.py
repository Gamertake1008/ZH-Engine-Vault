"""Kollege 2026-12-18: GPU-3D-Auslastung des Spiels aus <name>.gpu.csv (typeperf) und <name>.pid.
   python -I zeitmess2-gpu.py D:/ZH-Messung/zeitmess2/<name>"""
import csv, sys, statistics
base = sys.argv[1]
pid = open(base + '.pid').read().split()[1].strip()
rows = list(csv.reader(open(base + '.gpu.csv', encoding='utf-8', errors='replace')))
head = rows[0]
cols = [i for i, h in enumerate(head) if f'pid_{pid}_' in h]
werte = []
for r in rows[1:]:
    s = 0.0
    for i in cols:
        try: s += float(r[i])
        except (ValueError, IndexError): pass
    werte.append(s)
werte = [w for w in werte if w > 0.5]  # Laden/Ende ohne Zeichnen weglassen
if not werte:
    print('keine Werte fuer PID', pid); sys.exit()
werte.sort()
print(f'GPU 3D (PID {pid}, {len(werte)} s): Mittel {statistics.mean(werte):.1f} %, Median {werte[len(werte)//2]:.1f} %, 95 % {werte[int(.95*len(werte))]:.1f} %, max {werte[-1]:.1f} %')
