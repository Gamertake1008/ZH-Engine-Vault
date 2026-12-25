"""Prueft, ob jedes in Mercers Objekten genannte Modell, jede Bewegung und jede Textur seiner Modelle wirklich da ist.
Ein fehlendes Modell meldet das Spiel nicht, die Einheit ist dann einfach unsichtbar (so geschehen beim Cyborg mit Fahne).
  py modelle-da.py <Ordner mit unseren .big> <Spielordner> [Anfang der Objektnamen]
"""
import glob, os, re, struct, sys
# Verdichtete Modelle auspacken: w3dpack.py aus dem Engine-Ordner (Umgebungsvariable ZH_ENGINE, sonst ZH-Mercer)
sys.path.insert(0, os.path.join(os.environ.get('ZH_ENGINE', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../ZH-Mercer')), 'scripts/models'))
from w3dpack import unpack

def big(p):
    with open(p, 'rb') as f:
        k = f.read(16); n, e = struct.unpack('>II', k[8:16]); t = f.read(max(0, e - 16) + 64); o = 0; r = {}
        for _ in range(n):
            a, l = struct.unpack_from('>II', t, o); z = t.index(b'\0', o + 8); r[t[o + 8:z].decode('latin-1').lower()] = (p, a, l); o = z + 1
    return r

mod, spiel = sys.argv[1:3]; kopf = sys.argv[3] if len(sys.argv) > 3 else 'JudgementMercer'
alles = {}
# Reihenfolge wie im Spiel: erst Generals (Unterordner), dann Zero Hour, dann dessen Patch, zuletzt unsere Dateien
for p in sorted(glob.glob(spiel + '/**/*.big', recursive=True), key=lambda p: (-p.replace('\\', '/').count('/'), 'patch' in p.lower(), p)) + glob.glob(mod + '/*.big'):
    alles.update(big(p))
namen = {n.split('\\')[-1] for n in alles}
def lies(n):
    p, a, l = alles[n]
    with open(p, 'rb') as f: f.seek(a); b = f.read(l)
    return unpack(b) if b[:4] == b'JGW1' else b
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
# Effekte, Partikel, Knochen, Toene und Bilder: auch hier schweigt das Spiel
def inis():
    for n in alles:
        if n.endswith('.ini'): yield n, re.sub(r'(?m)[;].*$', '', lies(n).decode('latin-1').replace('\r', ''))
T = dict(inis())
def namen_von(art): return {x.lower() for t in T.values() for x in re.findall(rf'(?m)^[ \t]*{art}[ \t]+([^\s=]+)', t)}
fx, psys, ton, bild = namen_von('FXList'), namen_von('ParticleSystem'), namen_von('AudioEvent') | namen_von('DialogEvent') | namen_von('MusicTrack'), namen_von('MappedImage')
waffen, ocl = namen_von('Weapon'), namen_von('ObjectCreationList')
def knochen(m):
    b = lies(ort[m + '.w3d']); aus = set()
    def geh(o, e):
        while o + 8 <= e:
            t, l = struct.unpack_from('<II', b, o); a = o + 8; z = a + (l & 0x7fffffff)
            if t == 0x102: aus.update(b[i:i + 16].split(b'\0')[0].decode('latin-1').lower() for i in range(a, z, 60))
            elif t == 0x701: skl.add(b[a + 24:a + 40].split(b'\0')[0].decode('latin-1').lower())
            elif l & 0x80000000: geh(a, z)
            o = z
    skl = set(); geh(0, len(b))
    for h in skl:
        if h != m and h + '.w3d' in ort: aus |= knochen(h)
    return aus
KN = {}
dfx, datei = namen_von('DamageFX'), {n.rsplit('.', 1)[0] for n in namen if n.endswith(('.wav', '.mp3'))}
ZIEL = [(r'DamageFX', dfx, 'DamageFX'), (r'Sounds', datei, 'Tondatei'), (r'(?:FX|FireFX|ProjectileDetonationFX|\w*FX)', fx, 'FXList'), (r'(?:OCL|\w*OCL)', ocl, 'OCL'), (r'(?:Voice\w*|\w*Sound\w*)', ton, 'Ton'), (r'(?:SelectPortrait|ButtonImage|\w*Image)', bild, 'Bild'), (r'ParticleSystem\w*|\w*ParticleSystem\w*', psys, 'Partikel')]
eigene = 0
for n, t in T.items():
    for m in re.finditer(rf'(?m)^(\w+)\s+(\S*{kopf[-6:] if kopf == 'JudgementMercer' else 'Judgement'}\S*).*?\n(.*?)^End\s*$', t, re.S):
        eigene += 1; modell = None
        for z in m[3].split('\n'):
            x = re.match(r'\s*(\w+)\s*=\s*(.+?)\s*$', z)
            if not x: continue
            f, w = x[1], x[2].split()
            if f == 'UpgradeOCL': w = w[1:]          # vorn steht die Forschung
            if f in ('Model', 'DefaultModel'): modell = w[0].lower()
            if f == 'ParticleSysBone' and len(w) > 1:
                zahl += 1
                if w[1].lower() not in psys: fehlt.add((m[2], 'Partikel', w[1]))
                if modell and modell.startswith('jg') and modell + '.w3d' in ort:
                    if modell not in KN: KN[modell] = knochen(modell)
                    if w[0].lower() not in KN[modell] | {'none'}: fehlt.add((m[2], 'Knochen', w[0] + ' in ' + modell))
                continue
            for muster, menge, art in ZIEL:
                if re.fullmatch(muster, f):
                    for y in w:
                        if 'Particle' in f and not y.lower().startswith('psys:'): continue
                        y = y.split(':')[-1]
                        if re.fullmatch(r'[A-Za-z_]\w{3,}', y) and y.lower() not in ('none', 'nosound', 'initial', 'midpoint', 'final', 'primary', 'secondary', 'tertiary', 'true', 'false'):
                            zahl += 1
                            if y.lower() not in menge: fehlt.add((m[2], f'{art} ({f})', y))
                    break
        if m[1] == 'FXList':
            for y in re.findall(r'(?m)^\s*Name\s*=\s*(\w+)', m[3]):
                zahl += 1
                if y.lower() not in psys | ton | fx | {'none'}: fehlt.add((m[2], 'Partikel/Ton', y))
andere = {}                       # was auch EAs eigene Eintraege vergeblich nennen, ist keine Luecke von uns
for n, t in T.items():
    if 'judgement' in n: continue
    for y in re.findall(r'[A-Za-z_]\w{3,}', t): andere[y.lower()] = 1
alt = {f for f in fehlt if not f[1].startswith(('Modell', 'Bewegung', 'Textur', 'Knochen')) and f[2].lower() in andere}
print(len(alt), 'Luecken stehen schon so im Original:', *sorted({f[2] for f in alt}))
fehlt -= alt
print(eigene, 'eigene Eintraege in den INI-Dateien')
for f in sorted(fehlt): print('FEHLT', *f)
print(f'{zahl} Verweise geprueft, {len(modelle)} Modelle, {len(fehlt)} fehlen')
