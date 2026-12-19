"""Vergleicht zwei zeitmess2-CSVs (erste Sitzung bis zum Ruecksprung) in festen Abschnitten von grafik-test-claudi."""
import csv, sys
def lade(p):
    rows=[]
    for r in csv.DictReader(open(p)):
        if not r['frame'] or r.get('f_particles') in (None,''): continue
        if rows and int(r['frame'])<int(rows[-1]['frame']): break
        rows.append(r)
    return {int(r['frame']):r for r in rows[2:]}
A=lade(sys.argv[1]); B=lade(sys.argv[2])
F=lambda r,k: float(r[k])/1000
keys=['engine','logic','c_particles','f_particles','d_partdraw','f_stencil']
print('Abschnitt            | '+' | '.join(f'{k:>11s}' for k in keys))
for a,b in [(4000,10000),(21000,22000),(23400,25200),(25200,27000),(27000,28000)]:
    def m(D,k):
        c=[D[f] for f in range(a,b) if f in D]; return sum(F(r,k) for r in c)/len(c) if c else float('nan')
    print(f'{a:5d}-{b:5d} alt/neu | '+' | '.join(f'{m(A,k):5.1f}/{m(B,k):5.1f}' for k in keys))
