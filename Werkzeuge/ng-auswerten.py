"""Ganz-Replay-Auswertung: je Minute (1800 Bilder) Mittel/Max engine, logic, Partikel; dazu Partikel-Zeichnen-Aufteilung (Z-Zeilen)."""
import csv, sys
def lade(p):
    rows=[]
    for r in csv.DictReader(open(p)):
        if not r['frame'] or r.get('f_particles') in (None,''): continue
        if rows and int(r['frame'])<int(rows[-1]['frame']): break
        rows.append(r)
    return {int(r['frame']):r for r in rows[2:]}
def pz(p):
    fr=[];Z=[]
    for l in open(p).read().splitlines():
        if l.startswith('Z,'): Z.append(list(map(int,l[2:].split(','))))
        elif l and l[0].isdigit(): fr.append(list(map(int,l.split(','))))
    return fr,Z
F=lambda r,k: float(r[k])/1000
args=sys.argv[1:]
D=[lade(a+'.csv') for a in args]
P=[pz(a+'.pz.csv') for a in args]
print('Minute | '+' | '.join(f'{a.split("/")[-1]}: Bild-Mittel / max / >33ms-Anteil / Logik / Partikel-Upd / Partikel-Zeichnen / Partikel' for a in args))
last=max(D[0])
for m in range(0,last//1800+1):
    a,b=m*1800,min(last,(m+1)*1800)
    out=[]
    for i,d in enumerate(D):
        c=[d[f] for f in range(a,b) if f in d]
        if not c: out.append('-'); continue
        e=[F(r,'engine') for r in c]
        fr=P[i][0]; parts=[fr[f][0] for f in range(a,min(b,len(fr)))] if fr else [0]
        out.append(f'{sum(e)/len(e):5.1f} / {max(e):5.0f} / {100*sum(x>33.3 for x in e)/len(e):3.0f}% / {sum(F(r,"logic") for r in c)/len(c):4.1f} / {sum(F(r,"c_particles") for r in c)/len(c):4.1f} / {sum(F(r,"f_particles") for r in c)/len(c):4.1f} / {sum(parts)/max(1,len(parts)):6.0f}')
    print(f'{m:3d}    | '+' | '.join(out))
for i,d in enumerate(D):
    e=[F(r,'engine') for r in d.values()]
    print(args[i], 'gesamt: Mittel %.1f ms, Bilder >33 ms: %.1f%%, >50 ms: %.1f%%, Summe Engine %.0f s'%(sum(e)/len(e),100*sum(x>33.3 for x in e)/len(e),100*sum(x>50 for x in e)/len(e),sum(e)/1000))
