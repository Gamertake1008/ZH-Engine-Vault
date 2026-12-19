"""Kollege 2026-12-18: wertet die CSV von zeitmess2-run.ps1 aus (eine Zeile je Engine-Bild, Mikrosekunden).
   python -I zeitmess2-auswertung.py <datei.csv> [<ab_frame>]
Gibt aus: Bilder, Logik-Ticks, Arbeitszeit (Update ohne Warten), Bereiche Logik/Wegsuche/Partikel/Zeichnen/Rest
als Anteil der Arbeitszeit, Aufteilung des Zeichnens, ms je Sekunde Spiel, schwere Bilder (>16,7 / >33 ms) und
wer dort dominiert, Verlauf je 1000 Logik-Bilder, teuerste Update-Module aus <datei>.summe.txt."""
import csv, os, sys
f = sys.argv[1]
ab = int(sys.argv[2]) if len(sys.argv) > 2 else 2
rows = [r for r in csv.DictReader(open(f)) if int(r["frame"]) >= ab][:-1]  # ohne Laden und ohne letztes Bild (BMP schreiben)
rows = [{k: (float(v) if k not in ('frame', 'nlogic') else int(v)) for k, v in r.items()} for r in rows]
n = len(rows)
S = lambda k, rs=rows: sum(r[k] for r in rs)
work = S('engine')
ticks = S('nlogic')
wall = work + S('wait')
print(f'== {os.path.basename(f)} ab Logik-Bild {ab}: {n} Bilder, {ticks} Logik-Ticks, Wanduhr {wall/1e6:.0f} s, '
      f'Arbeit {work/1e6:.0f} s ({100*work/wall:.0f} %), Bilder/s {n/(wall/1e6):.1f}, Arbeit je Bild {work/n/1000:.2f} ms')

def bereiche(rs):
    w = S('engine', rs)
    logic = S('logic', rs)
    path = S('pathfind', rs)
    part = S('c_particles', rs) + S('d_partdraw', rs) + S('f_particles', rs)
    draw = S('c_draw', rs) - S('d_partdraw', rs) - S('f_particles', rs)
    clientvor = S('c_drawables', rs) + S('c_display', rs) + S('c_terrainvis', rs)
    rest = w - logic - part - draw - clientvor
    return w, [('Logik ohne Wegsuche', logic - path), ('Wegsuche', path), ('Partikel (Update+Zeichnen)', part),
               ('Zeichnen ohne Partikel', draw), ('Client-Vorbereitung (Drawables, Kamera, Gelaende)', clientvor), ('Rest (Ton, Radar, UI-Update, ...)', rest)]

w, b = bereiche(rows)
print('   Bereich                                        Anteil   ms/Bild   ms je Spielsekunde (30 Ticks)')
sek = ticks / 30
for name, v in b:
    print(f'   {name:46s} {100*v/w:5.1f} %  {v/n/1000:7.2f}   {v/sek/1000:8.1f}')
draw = S('c_draw')
print(f'   Zeichnen gesamt (Client: Draw) {draw/n/1000:.2f} ms/Bild; Aufteilung (Anteil an Client: Draw):')
parts = ['d_shroud', 'd_partdraw', 'd_shadowrt', 'd_views', 'd_post', 'd_ui', 'd_present']
print('     ' + ', '.join(f'{p[2:]} {100*S(p)/draw:.1f} %' for p in parts))
views = S('d_views')
sc = ['s_vis', 's_terrain', 's_objects', 's_queue', 'f_shadows', 'f_meshes', 'f_skin', 'f_stencil', 'f_trees', 'f_static', 'f_transl', 'f_particles']
print(f'   Views {views/n/1000:.2f} ms/Bild, darin (Anteil an Views; f_skin steckt in f_meshes):')
print('     ' + ', '.join(f'{p} {100*S(p)/views:.1f} %' for p in sc))
lg = S('logic')
lp = ['l_scripts', 'l_terrain', 'l_crc', 'l_commands', 'l_objects', 'l_ai', 'l_build', 'l_partition', 'l_destroy']
print(f'   Logik {lg/max(ticks,1)/1000:.2f} ms/Tick, Anteile: ' + ', '.join(f'{p[2:]} {100*S(p)/lg:.1f} %' for p in lp) +
      f'; quer: pathfind {100*S("pathfind")/lg:.1f} %, aiplayer {100*S("aiplayer")/lg:.1f} %, partition {100*S("partq")/lg:.1f} %')
cl = ['c_radar', 'c_audio', 'c_drawables', 'c_terrainvis', 'c_display', 'c_particles', 'c_step']
print('   Client je Bild ms: ' + ', '.join(f'{p[2:]} {S(p)/n/1000:.2f}' for p in cl))
for grenze in (16.7, 33.3, 100):
    sch = [r for r in rows if r['engine'] > grenze * 1000]
    if not sch:
        continue
    w2, b2 = bereiche(sch)
    print(f'   Bilder ueber {grenze} ms: {len(sch)} ({100*len(sch)/n:.1f} %), Anteile dort: ' + ', '.join(f'{k} {100*v/w2:.0f} %' for k, v in b2))
eng = sorted(r['engine'] for r in rows)
q = lambda p: eng[min(n - 1, int(p * n))] / 1000
print(f'   Arbeit je Bild: Median {q(.5):.2f}, 95 % {q(.95):.2f}, 99 % {q(.99):.2f}, max {eng[-1]/1000:.0f} ms')
# Verlauf je 1000 Logik-Bilder
print('   Verlauf je 2000 Logik-Bilder (ms/Bild Arbeit | Logik | Weg | Zeichnen | Partikel):')
fr0 = rows[0]['frame']
grp = {}
for r in rows:
    grp.setdefault((r['frame'] - fr0) // 2000, []).append(r)
for k in sorted(grp):
    g = grp[k]; m = len(g)
    print(f'     {fr0 + k*2000:6d}: {S("engine", g)/m/1000:6.2f} | {S("logic", g)/m/1000:5.2f} | {S("pathfind", g)/m/1000:5.2f} | '
          f'{S("c_draw", g)/m/1000:5.2f} | {(S("c_particles", g)+S("d_partdraw", g)+S("f_particles", g))/m/1000:5.2f}')
s = f + '.summe.txt'
if os.path.exists(s):
    mods = [l.rstrip('\n').split('\t') for l in open(s)][1:]
    mods = [m for m in mods if m[0].startswith('class ')]
    mods.sort(key=lambda m: -int(m[1]))
    print('   teuerste Update-Module (Anteil Logik):', ', '.join(f'{m[0][6:]} {100*int(m[1])/lg:.1f} %' for m in mods[:8]))
