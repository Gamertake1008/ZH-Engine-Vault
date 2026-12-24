"""Prueft, ob jedes in Mercers Objekten genannte Modell, jede Bewegung und jede Textur seiner Modelle wirklich da ist.
Ein fehlendes Modell meldet das Spiel nicht, die Einheit ist dann einfach unsichtbar (so geschehen beim Cyborg mit Fahne).
  py modelle-da.py <Ordner mit unseren .big> <Spielordner> [Anfang der Objektnamen]
"""
import glob, re, struct, sys

def big(p):
    with open(p, 'rb') as f:
        k = f.read(16); n, e = struct.unpack('>II', k[8:16]); t = f.read(max(0, e - 16) + 64); o = 0; r = {}
        for _ in range(n):
            a, l = struct.unpack_from('>II', t, o); z = t.index(b'\0', o + 8); r[t[o + 8:z].decode('latin-1').lower()] = (p, a, l); o = z + 1
    return r

mod, spiel = sys.argv[1:3]; kopf = sys.argv[3] if len(sys.argv) > 3 else 'JudgementMercer'
alles = {}
for p in glob.glob(spiel + '/**/*.big', recursive=True) + glob.glob(mod + '/*.big'):
    alles.update(big(p))
namen = {n.split('\\')[-1] for n in alles}
def lies(n):
    p, a, l = alles[n]
    with open(p, 'rb') as f: f.seek(a); return f.read(l)
fehlt, modelle, zahl = set(), set(), 0
for n in alles:
    if not n.endswith('.ini') or not n.startswith('data\\ini\\object'): continue
    t = lies(n).decode('latin-1').replace('\r', '')
    for m in re.finditer(rf'(?m)^Object(?:Reskin)?\s+({kopf}\w*).*?\n(.*?)^End\s*$', t, re.S):
        rumpf = re.sub(r';.*', '', m[2])
        for x in re.findall(r'(?mi)^\s*(?:Model|DefaultModel|ModelName)\s*=\s*(\w+)', rumpf):
            zahl += 1
            if x.lower() == 'none': continue
            if x.lower() + '.w3d' in namen: modelle.add(x.lower())
            else: fehlt.add((m[1], 'Modell', x))
        for x in re.findall(r'(?mi)^\s*(?:Animation|IdleAnimation)\s*=\s*([\w.]+)', rumpf):
            zahl += 1; b = x.lower().split('.')[-1]
            if b != 'none' and b + '.w3d' not in namen: fehlt.add((m[1], 'Bewegung', x))
def bilder(b, o, e):
    while o + 8 <= e:
        t, l = struct.unpack_from('<II', b, o); a = o + 8; z = a + (l & 0x7fffffff)
        if t == 0x32: yield b[a:z].split(b'\0')[0].decode('latin-1').lower()
        elif l & 0x80000000: yield from bilder(b, a, z)
        o = z
ort = {n.split('\\')[-1]: n for n in alles}
for m in sorted(modelle):
    b = lies(ort[m + '.w3d'])
    for x in set(bilder(b, 0, len(b))):
        zahl += 1; s = x.rsplit('.', 1)[0]
        if s + '.dds' not in namen and s + '.tga' not in namen: fehlt.add((m, 'Textur', x))
for f in sorted(fehlt): print('FEHLT', *f)
print(f'{zahl} Verweise geprueft, {len(modelle)} Modelle, {len(fehlt)} fehlen')
