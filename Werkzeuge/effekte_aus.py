# TEST ONLY: makes the DX8 backend skip what the DX11 backend does not do yet (the effects of
# Weg Schritt 6g, point sprites, the smudges drawn from memory) when ZH_TEST_NO_EFFECTS=1, so both exe
# draw the same and the normal draws (models, 2D) can be compared pixel for pixel.
# Usage: effekte_aus.py <engine> [--keep Name,Name,...]
#   --keep: the effects the DX11 backend already has; DX8 keeps drawing them, so they are
#   compared too (e.g. --keep Begin_Terrain,End_Terrain,Reset_Terrain_Stages,Write_Colour_Without_Alpha).
import re, sys
root = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/'
keep = []
if len(sys.argv) > 2:
    assert len(sys.argv) == 4 and sys.argv[2] == '--keep', sys.argv
    keep = sys.argv[3].split(',')
effects = '''Draw_Water Draw_Water_Grid Begin_Shroud_Pass Set_Shroud_Layer End_Shroud Set_Shroud_Colour_Layer
Set_Cloud_Layer End_Cloud_Layer Begin_Mask_Pass End_Mask_Pass Begin_Terrain End_Terrain Begin_Flat_Terrain
Begin_Road End_Road Begin_Scorches Reset_Terrain_Stages Draw_Monochrome Draw_Cross_Fade Draw_Motion_Blur
Fill_Screen_Alpha Begin_Water_Edge_Alpha End_Water_Edge_Alpha Write_Colour_Without_Alpha Draw_Screen_Fade
Begin_Point_Sprites End_Point_Sprites Draw_Grayscale_2D Begin_Smudges End_Smudges Begin_Terrain_Particles
End_Terrain_Particles Create_Tree_Shader Begin_Trees Draw_Trees End_Trees Begin_Scene_Pass End_Scene_Pass
Begin_Wireframe_Terrain End_Wireframe_Terrain Set_Stencil Disable_Stencil Draw_Occluded_Colour
Begin_Shadow_Volumes Set_Shadow_Volume_Back_Faces End_Shadow_Volumes Draw_Shadow_Fill Begin_Projected_Shadow
End_Projected_Shadow'''.split()
# Draws in DX8Backend.cpp: point sprites (snow) and draws from memory (smudges' hardware test).
draws = ['Draw_Points', 'Draw_User_Primitives']
for n in keep:
    assert n in effects or n in draws, ('not an effect of the list', n)
effects = [n for n in effects if n not in keep]
helper = '''
// TEST ONLY (effekte-aus-test.patch)
#include <cstdlib>
static bool Test_No_Effects()
{
    static const bool off = getenv("ZH_TEST_NO_EFFECTS") != nullptr && atoi(getenv("ZH_TEST_NO_EFFECTS")) != 0;
    return off;
}
'''
# names: a function name, or (name, condition) to skip only the calls the condition picks.
def patch(path, names):
    s = open(path, encoding='utf-8', newline='').read()
    nl = '\r\n' if '\r\n' in s else '\n'
    for n in names:
        n, cond = (n, '') if isinstance(n, str) else n
        m = list(re.finditer(r'^([A-Za-z_:]+[ \*]+)Renderer::' + n + r'\(', s, re.M))
        assert len(m) == 1, (n, len(m))
        brace = s.index('{', m[0].end())
        ret = ' 0' if 'void' not in m[0].group(1) else ''
        s = s[:brace + 1] + nl + '    if (Test_No_Effects()' + cond + ') { return' + ret + '; }' + s[brace + 1:]
    # helper after the last #include line
    last = list(re.finditer(r'^#include .*$', s, re.M))[-1]
    s = s[:last.end()] + helper.replace('\n', nl) + s[last.end():]
    open(path, 'w', encoding='utf-8', newline='').write(s)
patch(root + 'DX8Effects.cpp', effects)
# Draws from memory: the game's own is the smudges' hardware test (XYZRHW | DIFFUSE | UV1). The
# rectangles of Draw_Occluded_Colour and Draw_Shadow_Fill (XYZRHW | DIFFUSE) go with their effect.
backend = [] if 'Draw_Points' in keep else ['Draw_Points']
if 'Draw_User_Primitives' not in keep:
    backend.append(('Draw_User_Primitives', ' && format != (RenderVertex_XYZRHW | RenderVertex_Diffuse)'))
if backend:
    patch(root + 'DX8Backend.cpp', backend)
print('ok, kept: ' + (', '.join(keep) if keep else 'none'))
