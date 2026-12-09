"""Aufgabe 18: Tabelle Effekt x Replay x Frames aus den Zaehl-Protokollen (effzaehl-run.ps1).
   python effekt-tabelle.py D:/ZH-Messung/effzaehl/a  > tabelle.md
Zelle: Frames, in denen der Effekt aufgerufen wurde, mit (Zeichnungen bis zu seinem Ende)."""
import os, re, sys
from collections import defaultdict

ORDER = ['messung1', 'messung-wasser', 'bitter-winter', 'blitze', 'emp-patriot', 'lights-out', 'tournament-city',
         'wellen', 'winding-river', 'textur-schatten', 'acht-farben-2']
BASE = '''Draw_Water Draw_Water_Grid Begin_Shroud_Pass Set_Shroud_Layer End_Shroud Set_Shroud_Colour_Layer
Set_Cloud_Layer End_Cloud_Layer Begin_Mask_Pass End_Mask_Pass Begin_Terrain End_Terrain Begin_Flat_Terrain
Begin_Road End_Road Begin_Scorches Reset_Terrain_Stages Draw_Monochrome Draw_Cross_Fade Draw_Motion_Blur
Fill_Screen_Alpha Begin_Water_Edge_Alpha End_Water_Edge_Alpha Write_Colour_Without_Alpha Draw_Screen_Fade
Begin_Point_Sprites End_Point_Sprites Draw_Grayscale_2D Begin_Smudges End_Smudges Begin_Terrain_Particles
End_Terrain_Particles Create_Tree_Shader Begin_Trees Draw_Trees End_Trees Begin_Scene_Pass End_Scene_Pass
Begin_Wireframe_Terrain End_Wireframe_Terrain Set_Stencil Disable_Stencil Draw_Occluded_Colour
Begin_Shadow_Volumes Set_Shadow_Volume_Back_Faces End_Shadow_Volumes Draw_Shadow_Fill Begin_Projected_Shadow
End_Projected_Shadow Draw_Points Draw_User_Primitives'''.split()
VARIANTS = {
    'Draw_Water': ['Draw_Water Fluss', 'Draw_Water Flaeche ohne Nebel', 'Draw_Water Flaeche mit Nebel'],
    'Draw_Water_Grid': ['Draw_Water_Grid ohne Nebel', 'Draw_Water_Grid mit Nebel'],
    'Begin_Shroud_Pass': ['Begin_Shroud_Pass Gelaende', 'Begin_Shroud_Pass Objekte', 'Begin_Shroud_Pass Bruecken', 'Begin_Shroud_Pass sonst'],
    'Set_Shroud_Layer': ['Set_Shroud_Layer sonst'],
}
KEYS = [k for b in BASE for k in VARIANTS.get(b, [b])]

d = sys.argv[1]
seen = defaultdict(lambda: defaultdict(list))   # key -> replay -> [(frame, calls, draws)]
draws_total = {}
for r in ORDER:
    p = os.path.join(d, r + '.txt')
    for line in open(p):
        m = re.match(r'frame=(\d+) draws=(\d+) \|(.*)$', line.strip())
        fr = int(m.group(1)); draws_total[(r, fr)] = int(m.group(2))
        for item in m.group(3).split(';'):
            item = item.strip()
            if not item:
                continue
            k, v = item.rsplit('=', 1)
            c, dr = map(int, v.split('/'))
            seen[k][r].append((fr, c, dr))
unknown = sorted(set(seen) - set(KEYS))
frames_of = {r: sorted(fr for (rr, fr) in draws_total if rr == r) for r in ORDER}
CLOSE = {'End_Shroud': ['Begin_Shroud_Pass', 'Set_Shroud_Layer'], 'End_Cloud_Layer': ['Set_Cloud_Layer'],
         'End_Mask_Pass': ['Begin_Mask_Pass'], 'End_Terrain': ['Begin_Terrain', 'Begin_Flat_Terrain'],
         'End_Road': ['Begin_Road'], 'End_Water_Edge_Alpha': ['Begin_Water_Edge_Alpha'],
         'End_Point_Sprites': ['Begin_Point_Sprites'], 'End_Smudges': ['Begin_Smudges'],
         'End_Terrain_Particles': ['Begin_Terrain_Particles'], 'End_Trees': ['Begin_Trees'],
         'End_Scene_Pass': ['Begin_Scene_Pass'], 'End_Wireframe_Terrain': ['Begin_Wireframe_Terrain'],
         'Disable_Stencil': ['Set_Stencil'], 'End_Shadow_Volumes': ['Begin_Shadow_Volumes'],
         'End_Projected_Shadow': ['Begin_Projected_Shadow']}
LABEL = {'Set_Shroud_Layer sonst': 'Set_Shroud_Layer (Uferwellen)', 'Begin_Shroud_Pass sonst': 'Begin_Shroud_Pass (anderer Aufrufer)'}
ZERO = ['Reset_Terrain_Stages', 'Write_Colour_Without_Alpha', 'Set_Shadow_Volume_Back_Faces', 'Set_Shroud_Colour_Layer']

def frames_set(k, r):
    return {fr for fr, c, dr in seen.get(k, {}).get(r, [])}

def cell(k, r):
    lst = seen[k].get(r, [])
    if not lst:
        return '–'
    ds = [dr for fr, c, dr in lst]
    if len(lst) == len(frames_of[r]):
        return 'alle (%d)' % ds[0] if min(ds) == max(ds) else 'alle (%d–%d)' % (min(ds), max(ds))
    return ', '.join(f'{fr} ({dr})' for fr, c, dr in lst)

print('| Effekt | ' + ' | '.join(ORDER) + ' |')
print('|---' * (len(ORDER) + 1) + '|')
never, closer_ok, closer_bad = [], [], []
for k in KEYS:
    if k not in seen:
        never.append(LABEL.get(k, k))
        continue
    if k in CLOSE:
        same = all(frames_set(k, r) == set().union(*[frames_set(o, r) for o in KEYS if o.split(' ')[0] in CLOSE[k]]) for r in ORDER)
        (closer_ok if same else closer_bad).append(k)
        continue
    print(f'| `{LABEL.get(k, k)}` | ' + ' | '.join(cell(k, r) for r in ORDER) + ' |')
print()
print('Frames je Replay: ' + '; '.join(f'{r} {",".join(map(str, frames_of[r]))}' for r in ORDER))
print()
print('End-Funktionen genau in den Frames ihres Anfangs (ohne eigene Zeichnungen): ' + ', '.join(f'`{k}`' for k in closer_ok))
if closer_bad:
    print('End-Funktionen ABWEICHEND: ' + ', '.join(closer_bad))
print()
print('Nirgends: ' + ', '.join(f'`{k}`' for k in never))
if unknown:
    print('Unbekannte Schluessel:', unknown)
