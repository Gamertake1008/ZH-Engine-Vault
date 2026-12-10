"""Aufgabe 32: Auswertung einer oder mehrerer Runden (Ordner mit l1..lN).
Je Bild: welche Laeufe vom haeufigsten Bild abweichen, wie viele Pixel (max. Abweichung), und ob das
RHI-Protokoll (Pruefsummen je Bild) der abweichenden Laeufe gleich ist.
Aufruf: python a32-auswertung.py <runde> [<runde> ...]"""
import hashlib, os, struct, sys, collections


def pixels(p):
    d = open(p, 'rb').read()
    off = struct.unpack_from('<I', d, 10)[0]
    return d[off:]


def diff(a, b):
    n = 0; m = 0
    for i in range(0, min(len(a), len(b)) - 2, 3):
        if a[i:i + 3] != b[i:i + 3]:
            n += 1
            m = max(m, max(abs(a[i + k] - b[i + k]) for k in range(3)))
    return n, m


def hashes(path):
    """Menge der Bild-Pruefsummen (ohne Bildnummer, die beim Laden schwankt)."""
    if not os.path.exists(path):
        return None
    return [l.split()[1:] for l in open(path) if l.strip()]


for runde in sys.argv[1:]:
    runs = sorted([d for d in os.listdir(runde) if d.startswith('l')], key=lambda s: int(s[1:]))
    frames = sorted({f for r in runs for f in os.listdir(os.path.join(runde, r)) if f.endswith('.bmp')})
    print(f'== {runde}: {len(runs)} Laeufe')
    fehlend = [r for r in runs if len([f for f in os.listdir(os.path.join(runde, r)) if f.endswith('.bmp')]) < len(frames)]
    if fehlend:
        print('   ohne alle Bilder:', ' '.join(fehlend))
    for f in frames:
        data = {r: pixels(os.path.join(runde, r, f)) for r in runs if os.path.exists(os.path.join(runde, r, f))}
        groups = collections.defaultdict(list)
        for r, d in data.items():
            groups[hashlib.md5(d).hexdigest()].append(r)
        ordered = sorted(groups.values(), key=len, reverse=True)
        line = f'   {f[6:12]}: {len(ordered)} Zustaende ' + ' | '.join(f'{len(g)}x[{",".join(x[1:] for x in g)}]' for g in ordered)
        if len(ordered) > 1:
            ref = data[ordered[0][0]]
            for g in ordered[1:]:
                n, m = diff(ref, data[g[0]])
                line += f'  ({g[0]}: {n} Pixel, max {m})'
        print(line)
    # RHI-Protokoll: gleiche Folge von Bild-Pruefsummen nach dem Laden?
    logs = {r: hashes(os.path.join(runde, r, 'rhi-hash.txt')) for r in runs}
    logs = {r: l for r, l in logs.items() if l}
    if logs:
        sets = {r: collections.Counter(tuple(x) for x in l if int(x[0]) > 0) for r, l in logs.items()}
        ref = next(iter(sets.values()))
        common = None
        for r, s in sets.items():
            common = set(s) if common is None else common & set(s)
        print('   RHI: Bilder je Lauf ' + ' '.join(f'{r}={len(l)}' for r, l in logs.items()))
        print('   RHI: Pruefsummen in allen Laeufen gemeinsam: %d; nur in manchen: %s' % (
            len(common), ' '.join(f'{r}={len(set(s) - common)}' for r, s in sets.items())))
