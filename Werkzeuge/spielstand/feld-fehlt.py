"""Welche Felder einer Klasse kommen in ihrem xfer() nicht vor? python feld-fehlt.py <Repo> [Namensteil]
Grobe Textsuche ueber GameLogic/Common-Kopfdateien: zeigt Kandidaten, jeder muss von Hand geprueft werden (viele sind abgeleitet oder egal)."""
import os, re, sys
repo = sys.argv[1]; teil = sys.argv[2] if len(sys.argv) > 2 else ''; hs, cs = [], {}
for w in ('GeneralsMD/Code/GameEngine', 'Core/GameEngine'):
    for r, _, fs in os.walk(os.path.join(repo, w)):
        for f in fs:
            p = os.path.join(r, f).replace('\\', '/')
            if f.endswith('.h') and re.search(r'/(GameLogic|Common)/', p): hs.append(p)
            if f.endswith('.cpp') and re.search(r'/(GameLogic|Common)/', p): cs[p] = open(p, encoding='latin1').read(); hs.append(p)
def ohne(t): return re.sub(r'//[^\n]*', '', re.sub(r'/\*.*?\*/', ' ', t, flags=re.S))
def block(t, i):
    i = t.index('{', i); n = 0
    for k in range(i, len(t)):
        n += (t[k] == '{') - (t[k] == '}')
        if n == 0: return t[i + 1:k]
    return t[i + 1:]
alles = {}
for p, t in cs.items():
    t = ohne(t)
    for m in re.finditer(r'^void\s+(\w+)::(xfer\w*|loadPostProcess)\s*\([^;{]*\)\s*(?:const\s*)?\{', t, re.M): alles[m[1]] = alles.get(m[1], '') + block(t, m.start())
    for m in re.finditer(r'^(\w+)::\1\s*\([^;{]*\{', t, re.M): alles['+' + m[1]] = alles.get('+' + m[1], '') + t[m.start():m.start() + len(m[0])] + block(t, m.end() - 1)
for p in sorted(set(hs)):
    t = ohne(open(p, encoding='latin1').read())
    for m in re.finditer(r'\bclass\s+(\w+)[^;{()]*\{', t):
        k = m[1]
        if teil.lower() not in k.lower(): continue
        b = block(t, m.start())
        im = alles.get(k); i2 = re.search(r'\bvoid\s+xfer\s*\([^;{]*\)[^;{]*\{', b)
        if i2: im = (im or '') + block(b, i2.start())
        if im is None: continue
        flach = b
        while True:
            n = re.sub(r'\{[^{}]*\}', ';', flach)
            if n == flach: break
            flach = n
        felder = []
        for z in re.split(r'[;]', re.sub(r'\b(public|private|protected)\s*:', ';', flach)):
            z = re.sub(r'^\s*#.*$', '', z, flags=re.M).strip()
            if '(' in z or z.startswith(('static', 'enum', 'typedef', 'friend', 'using', 'class', 'struct')): continue
            for f in re.finditer(r'\b(m_\w+)\s*(?:\[[^\]]*\]|:\s*\d+)*\s*(?=,|$|=)', z): felder.append(f[1])
        fehlt = [f for f in felder if not re.search(r'\b' + f + r'\b', im)]
        ctor = alles.get('+' + k, '') + b
        if fehlt: print(f'{os.path.relpath(p, repo).split("GameEngine")[-1][1:]} {k}: ' + ' '.join(f + ('' if re.search(r'\b' + f + r'\s*[(=\[.]|\b' + f + r'\.', ctor) else '(!init)') for f in fehlt))
