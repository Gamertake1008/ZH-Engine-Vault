"""Weg Schritt 7: all-maps.py capture parallel. Verteilt die Karten des Manifests reihum auf N Gruppen und
startet je Gruppe und exe einen capture-Lauf (N x Anzahl exe Spiele gleichzeitig).
  python s7-parallel.py --engine D:\\ZH-Messung\\wt-dx11 --game-dir D:\\ZH-Engine-Test --gruppen 6
         --lauf dx8=generalszh-s7nv-dx8.exe=D:\\ZH-Messung\\s7nv\\karten\\dx8 --lauf dx11=...=... [--campaign] [--timeout 900]"""
import argparse, importlib.util, os, subprocess, sys, time
ap = argparse.ArgumentParser()
ap.add_argument('--engine', required=True); ap.add_argument('--game-dir', required=True)
ap.add_argument('--gruppen', type=int, default=6); ap.add_argument('--lauf', action='append', required=True)
ap.add_argument('--campaign', action='store_true'); ap.add_argument('--timeout', default='900'); ap.add_argument('--maps')
a = ap.parse_args()
script = os.path.join(a.engine, 'scripts', 'renderer', 'all-maps.py')
spec = importlib.util.spec_from_file_location('am', script); am = importlib.util.module_from_spec(spec); spec.loader.exec_module(am)
sub = 'all-maps-campaign' if a.campaign else 'all-maps'
names = list(am.load_manifest(am.user_data_dir(), sub).keys())
if a.maps: names = [n for n in names if n in {m.strip() for m in a.maps.split(',')}]
groups = [names[i::a.gruppen] for i in range(a.gruppen)]
procs = []
t0 = time.time()
for lauf in a.lauf:
    key, exe, out = lauf.split('=', 2)
    os.makedirs(out, exist_ok=True)
    for gi, g in enumerate(groups):
        if not g: continue
        log = open(os.path.join(out, f'..\\{key}-gruppe{gi}.txt'), 'w')
        cmd = [sys.executable, script, 'capture', '--game-dir', a.game_dir, '--exe', exe, '--out', out, '--maps', ','.join(g), '--timeout', a.timeout]
        if a.campaign: cmd.append('--campaign')
        procs.append((key, gi, subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT), log))
        time.sleep(2)
for key, gi, p, log in procs:
    p.wait(); log.close()
    print(f'{key} Gruppe {gi}: Exit {p.returncode}')
print(f'{len(names)} Karten, {int(time.time() - t0)} s')
