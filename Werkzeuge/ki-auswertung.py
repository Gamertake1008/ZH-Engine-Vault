"""Auswertung zu ki-szene-apply.py: python ki-auswertung.py <Protokoll>...  Was hat jeder Computergegner wann gebaut, was verloren, wer hat wie viel Schaden gemacht."""
import collections
import re
import sys

for datei in sys.argv[1:]:
    print(f'===== {datei}')
    seite, bauten, trupp, tot, schaden, ende = {}, collections.defaultdict(list), collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), {}, ''
    for z in open(datei, encoding='latin-1'):
        t = z.split()
        if t[0] == 'SPIELER':
            seite[int(t[1])] = t[2]
        elif t[1] == 'NEU':
            p, n = int(t[2]), re.sub(r'^JudgementMercer|^(?:\w+_)?(?=America|China|GLA)', '', t[3])
            trupp[p][n] += 1
            if trupp[p][n] <= 9:
                bauten[p].append((int(t[0]) // 30, n))
        elif t[1] == 'TOT':
            tot[int(t[2])][t[3].replace('JudgementMercer', '')] += 1
        elif t[1] == 'SCHADEN':
            schaden[tuple(t[2:-1])] = float(t[-1])
        elif t[1] in ('ENDE', 'GELD'):
            ende = z.strip() if t[1] == 'ENDE' or not ende.count('ENDE') else ende
    print(ende)
    for p, name in seite.items():
        if name in ('Civilian', 'Observer', '') or not trupp[p]:
            continue
        print(f'--- {p} {name}: Schaden gesamt {sum(w for k, w in schaden.items() if k[0] == str(p)):.0f}')
        erst = {}
        for s, n in bauten[p]:
            erst.setdefault(n, s)
        print('  zuerst:', ', '.join(f'{n} {s // 60}:{s % 60:02}' for n, s in sorted(erst.items(), key=lambda x: x[1])))
        print('  gebaut:', dict(trupp[p].most_common(30)))
        print('  verloren:', dict(tot[p].most_common(15)))
        je = collections.Counter()
        for k, w in schaden.items():
            if k[0] == str(p):
                je[k[1].replace('JudgementMercer', '')] += w
        print('  Schaden:', {k: round(w) for k, w in je.most_common(12)})
