"""Viele Partien Computer gegen Computer und die Bilanz dazu (exe mit ki-szene-apply.py bauen).
  python ki-liga.py <exe> <Spielordner> <Mod-Ordner> <Ordner für Protokolle> <Seite> <Gegner>[,<Gegner>...] [Partien je Gegner] [gleichzeitig] [Ende in Bildern]
Die Partien wechseln Startplatz und Zufallszahl. Verloren = kein Gebäude mehr. Unentschieden zählt mit Gebäuden am Ende (eigene:fremde)."""
import concurrent.futures as c, os, re, subprocess, sys, time

exe, spiel, mod, aus, seite, gegner = sys.argv[1:7]
zahl, breit, ende = (int(x) for x in (sys.argv[7:] + ['6', '4', '36000'][len(sys.argv) - 7:]))
os.makedirs(aus, exist_ok=True)

def partie(p):
    g, i = p; platz = i % 2; ziel = os.path.abspath(os.path.join(aus, f'{g}-{i}.txt')); t = time.time()
    if os.path.exists(ziel): os.remove(ziel)
    e = dict(os.environ, ZH_KI=','.join([f'{seite}:H', f'{g}:H'][::-1 if platz else 1]), ZH_KI_ENDE=str(ende), ZH_KI_SAAT=str(100 + i), ZH_AUSWERT=ziel, ZH_BAULOG=ziel[:-4] + '-bau.log')
    try: r = subprocess.run([exe, '-setCwd', spiel, '-mod', mod, '-headless', '-mute', '-noFPSLimit'], env=e, cwd=os.path.dirname(exe), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900).returncode
    except subprocess.TimeoutExpired: return g, i, 'ZEIT', 0, 0, 0, time.time() - t
    if not os.path.exists(ziel): return g, i, f'KAPUTT {r}', 0, 0, 0, time.time() - t
    z = [x.split() for x in open(ziel, encoding='latin-1')]; letzte = z[-1]
    b = {int(k): int(v) for k, v in (y.split(':') for y in letzte[2:])} if letzte[1:2] == ['ENDE'] else {}
    ich, er = b.get(3 + platz, 0), b.get(4 - platz, 0)
    return g, i, f'KAPUTT {r}' if letzte[1:2] != ['ENDE'] else 'sieg' if ich and not er else 'niederlage' if er and not ich else 'offen', int(letzte[0]) // 30, ich, er, time.time() - t

if __name__ == '__main__':
    t = time.time(); alle = [(g, i) for i in range(zahl) for g in gegner.split(',')]
    with c.ThreadPoolExecutor(breit) as p: r = list(p.map(partie, alle))
    for g in gegner.split(','):
        m = [x for x in r if x[0] == g]
        print(f'{g:28} Siege {sum(x[2] == "sieg" for x in m)}  Niederlagen {sum(x[2] == "niederlage" for x in m)}  offen {sum(x[2] == "offen" for x in m)}  |', ' '.join(f'{x[2][0]}{x[3] // 60}:{x[3] % 60:02}({x[4]}:{x[5]})' for x in m), *(x[2] for x in m if x[2][:2] in ('KA', 'ZE')))
    print(f'{time.time() - t:.0f} s')
