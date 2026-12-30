"""Kampfarena: gleich teure Gruppen im echten Spiel gegeneinander (ki-szene-apply.py, ZH_ARENA).
  python arena.py <Ordner mit exe> <Mod-Ordner> <Spielordner> <Geld je Seite> <A,A,...> <B,B,...> [Saaten]
Ein Mercer-Kurzname (Titan) heißt JudgementMercerTitan; Preise der Originale stehen in PREIS, die von Mercer in der Umgebung ARENA_PREISE="Titan=900 ...", der Schild (100) zählt bei Mercer mit.
Andere eigene Einheiten: ganzer Objektname in ARENA_VOLL="JudgementGenesisReisser=200 ...".
Ausgabe je Paar: Anteil am Wert, der von A minus der von B übrig bleibt (+100 = A gewinnt ohne Verlust, -100 = umgekehrt), Mittel über die Saaten, Seiten wechseln."""
import concurrent.futures as cf
import os
import re
import subprocess
import sys
import tempfile

PREIS = {}
for x in 'AmericaTankCrusader 900,AmericaTankPaladin 1100,AmericaVehicleHumvee 700,AmericaVehicleTomahawk 1200,AmericaInfantryRanger 225,AmericaInfantryMissileDefender 300,ChinaTankBattleMaster 800,ChinaTankGattling 800,ChinaTankOverlord 2000,Nuke_ChinaTankOverlord 2000,Tank_ChinaTankEmperor 2000,ChinaTankDragon 800,ChinaInfantryTankHunter 300,ChinaInfantryRedguard 150,ChinaVehicleInfernoCannon 900,ChinaVehicleNukeLauncher 1600,GLAVehicleScudLauncher 1200,GLATankScorpion 600,GLATankMarauder 800,GLAVehicleQuadCannon 700,GLAInfantryRebel 150,GLAInfantryTunnelDefender 300,GLAVehicleRocketBuggy 900,AmericaVehicleComanche 1500,ChinaVehicleHelix 1500'.split(','):
    n, p = x.split()
    PREIS[n] = int(p)


def lauf(j):
    exe, mod, spiel, geld, a, b, s = j
    aus = os.path.join(tempfile.gettempdir(), f'arena-{os.getpid()}-{a}-{b}-{s}.txt')
    if os.path.exists(aus):
        os.remove(aus)

    def gruppe(n):
        voll = n if n in PREIS else 'JudgementMercer' + n
        return f'{voll}*{max(1, round(geld / (PREIS[n] if n in PREIS else MERCER[n] + 100)))}'
    seiten = [gruppe(a), gruppe(b)]
    if s % 2 == 0:
        seiten.reverse()
    um = dict(os.environ, ZH_KI='America:E,America:E', ZH_KI_SAAT=str(s), ZH_ARENA='|'.join(seiten), ZH_ARENA_AUS=aus)
    try:
        subprocess.run([os.path.join(exe, 'generalszh.exe'), '-setCwd', spiel, '-mod', mod, '-headless', '-mute', '-noFPSLimit'], cwd=exe, env=um, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=150)
        t = [float(x) for x in open(aus).read().split()]
    except (subprocess.TimeoutExpired, OSError):
        return a, b, None
    q = [t[2] / t[3] if t[3] else 0, t[5] / t[6] if t[6] else 0]
    if s % 2 == 0:
        q.reverse()
    return a, b, (100 * (q[0] - q[1]), t[0], seiten)


if __name__ == '__main__':
    exe, mod, spiel, geld, A, B = sys.argv[1:7]
    saat = [int(x) for x in (sys.argv[7] if len(sys.argv) > 7 else '1,2,3,4').split(',')]
    text = os.environ.get('ARENA_PREISE', '')
    PREIS.update({k: int(v) for k, v in re.findall(r'(\w+)=(\d+)', os.environ.get('ARENA_VOLL', ''))})
    MERCER = {k: int(v) for k, v in re.findall(r'(\w+)=(\d+)', text)}
    jobs = [(exe, mod, spiel, int(geld), a, b, s) for a in A.split(',') for b in B.split(',') for s in saat]
    with cf.ThreadPoolExecutor(8) as ex:
        r = list(ex.map(lauf, jobs))
    print(f'{"":16}' + ''.join(f'{b.replace("America", "").replace("China", "").replace("Vehicle", "").replace("Infantry", "")[:13]:>14}' for b in B.split(',')) + '        Mittel')
    for a in A.split(','):
        z, alle = '', []
        for b in B.split(','):
            w = [x[2][0] for x in r if x[0] == a and x[1] == b and x[2]]
            m = sum(w) / len(w) if w else float('nan')
            alle.append(m)
            z += f'{m:14.0f}'
        print(f'{a:16}{z}{sum(alle) / len(alle):14.0f}')
