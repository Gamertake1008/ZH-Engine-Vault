"""Woraus die langsamen Bilder bestehen (ZH_STAPEL + ZH_STAPELALLES=1, Fassung mit stapelprobe-apply.py):
python stapelprobe-spitzen.py <Datei> <exe mit pdb> [ab ms, 18] [nur wenn enthalten: Funktionsname]"""
import collections, os, sys
hier = os.path.dirname(os.path.abspath(__file__)); quelle = open(os.path.join(hier, 'stapelprobe.py'), encoding='utf-8').read()
exec(quelle[:quelle.index('drin, spitze')])
ab = int(sys.argv[3]) if len(sys.argv) > 3 else 18; nur = sys.argv[4] if len(sys.argv) > 4 else None
bild, langsam = [], []
for z in open(sys.argv[1], errors='replace'):
    if z[0] == 'S':
        try: bild.append([int(x, 16) for x in z.split()[1:]])
        except ValueError: pass
    elif z[0] == 'F':
        if len(bild) >= ab: langsam.append((int(z.split()[1]), bild))
        bild = []
langsam = langsam[2:]; ges = collections.Counter()
for f, b in langsam:
    t = collections.Counter()
    for s in b:
        n = [name(a) for a in s]
        if nur and nur not in n: continue
        for x in set(n): t[x] += 1
    if t: ges.update(t); print(f, sum(1 for _ in b), 'ms:', ' | '.join(f'{k} {v}' for k, v in t.most_common(60) if '::' in k and 'Engine' not in k and 'CreateRenderObj' not in k and v < len(b) * .97)[:700])
print('--- zusammen'); [print(f'{v:5d} {k}') for k, v in ges.most_common(75)]
