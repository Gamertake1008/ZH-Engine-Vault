"""Aufgabe 18 (2026-12-09 abends), TEST ONLY, nie einchecken: zaehlt in der DX8-exe jede Effekt-Funktion
des DX8-Backends (Liste wie Vault Werkzeuge/effekte_aus.py): Aufrufe und Zeichnungen bis zu ihrem Ende.
Bei -captureFrames schreibt jedes aufgenommene Bild eine Zeile nach %ZH_TEST_EFFLOG%:
    frame=<n> draws=<alle> | <Effekt>=<Aufrufe>/<Zeichnungen> ...
Wasser getrennt: Fluss / Flaeche / Gitter, Flaeche und Gitter mit/ohne Nebel (Stufe 3).
Nebel-Durchgang getrennt nach Aufrufer: Gelaende, Objekte (W3DShroudMaterialPassClass, auch Props), Bruecken.
    python effzaehl-apply.py D:/ZH-Messung/wt-dx11      (danach nur Ziel z_generals bauen!)"""
import re, sys

R = sys.argv[1].rstrip('/\\') + '/'


def rw(rel, fn):
    p = R + rel
    raw = open(p, 'rb').read().decode('utf-8')
    nl = '\r\n' if '\r\n' in raw else '\n'
    t = fn(raw.replace('\r\n', '\n'))
    open(p, 'wb').write(t.replace('\n', nl).encode('utf-8'))
    print('ok', rel)


EFFECTS = '''Draw_Water Draw_Water_Grid Begin_Shroud_Pass Set_Shroud_Layer End_Shroud Set_Shroud_Colour_Layer
Set_Cloud_Layer End_Cloud_Layer Begin_Mask_Pass End_Mask_Pass Begin_Terrain End_Terrain Begin_Flat_Terrain
Begin_Road End_Road Begin_Scorches Reset_Terrain_Stages Draw_Monochrome Draw_Cross_Fade Draw_Motion_Blur
Fill_Screen_Alpha Begin_Water_Edge_Alpha End_Water_Edge_Alpha Write_Colour_Without_Alpha Draw_Screen_Fade
Begin_Point_Sprites End_Point_Sprites Draw_Grayscale_2D Begin_Smudges End_Smudges Begin_Terrain_Particles
End_Terrain_Particles Create_Tree_Shader Begin_Trees Draw_Trees End_Trees Begin_Scene_Pass End_Scene_Pass
Begin_Wireframe_Terrain End_Wireframe_Terrain Set_Stencil Disable_Stencil Draw_Occluded_Colour
Begin_Shadow_Volumes Set_Shadow_Volume_Back_Faces End_Shadow_Volumes Draw_Shadow_Fill Begin_Projected_Shadow
End_Projected_Shadow'''.split()

OPENERS = '''Set_Cloud_Layer Begin_Mask_Pass Begin_Terrain Begin_Flat_Terrain Begin_Road Begin_Water_Edge_Alpha
Begin_Point_Sprites Begin_Smudges Begin_Terrain_Particles Begin_Trees Begin_Scene_Pass Begin_Wireframe_Terrain
Set_Stencil Begin_Shadow_Volumes Begin_Projected_Shadow'''.split()
CLOSERS = {
    'End_Shroud': ['Begin_Shroud_Pass', 'Set_Shroud_Layer'],
    'End_Cloud_Layer': ['Set_Cloud_Layer'],
    'End_Mask_Pass': ['Begin_Mask_Pass'],
    'End_Terrain': ['Begin_Terrain', 'Begin_Flat_Terrain'],
    'End_Road': ['Begin_Road'],
    'End_Water_Edge_Alpha': ['Begin_Water_Edge_Alpha'],
    'End_Point_Sprites': ['Begin_Point_Sprites'],
    'End_Smudges': ['Begin_Smudges'],
    'End_Terrain_Particles': ['Begin_Terrain_Particles'],
    'End_Trees': ['Begin_Trees'],
    'End_Scene_Pass': ['Begin_Scene_Pass'],
    'End_Wireframe_Terrain': ['Begin_Wireframe_Terrain'],
    'Disable_Stencil': ['Set_Stencil'],
    'End_Shadow_Volumes': ['Begin_Shadow_Volumes'],
    'End_Projected_Shadow': ['Begin_Projected_Shadow'],
}
OPEN_ENDED = ['Begin_Scorches', 'Set_Shroud_Colour_Layer']   # no end function: until the next effect call
CTX_KEY = 'std::string(%s) + " " + ZhCtxName()'
SPECIAL = {
    'Draw_Water': 'ZhScope zh_s(water.kind == RenderWater_River ? "Draw_Water Fluss" : (water.shroud.texture != nullptr ? "Draw_Water Flaeche mit Nebel" : "Draw_Water Flaeche ohne Nebel"));',
    'Draw_Water_Grid': 'ZhScope zh_s(water.shroud.texture != nullptr ? "Draw_Water_Grid mit Nebel" : "Draw_Water_Grid ohne Nebel");',
    'Begin_Shroud_Pass': 'ZhOpenKey(' + CTX_KEY % '"Begin_Shroud_Pass"' + ');',
    'Set_Shroud_Layer': 'ZhOpenKey(' + CTX_KEY % '"Set_Shroud_Layer"' + ');',
}

HELPER = r'''
// ZH_TEST_EFFCOUNT: local measuring patch (Aufgabe 18), never check in.
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <map>
#include <string>
unsigned g_zhDraws = 0;
int g_zhShroudCtx = 0;
int g_zhShroudCtxByPass = 0;
namespace {
struct ZhEffStat { unsigned calls = 0, draws = 0; };
std::map<std::string, ZhEffStat> & ZhStats() { static std::map<std::string, ZhEffStat> m; return m; }
std::map<std::string, unsigned> & ZhOpenMap() { static std::map<std::string, unsigned> m; return m; }
std::string g_zhOpenEnded;
unsigned g_zhOpenEndedStart = 0;
void ZhCloseOpenEnded()
{
	if (!g_zhOpenEnded.empty()) { ZhStats()[g_zhOpenEnded].draws += g_zhDraws - g_zhOpenEndedStart; g_zhOpenEnded.clear(); }
}
void ZhCall(const std::string & k) { ZhCloseOpenEnded(); ++ZhStats()[k].calls; }
void ZhOpenKey(const std::string & k)
{
	ZhCall(k);
	auto it = ZhOpenMap().find(k);
	if (it != ZhOpenMap().end()) ZhStats()[k].draws += g_zhDraws - it->second;
	ZhOpenMap()[k] = g_zhDraws;
}
void ZhOpenEnded(const std::string & k) { ZhCall(k); g_zhOpenEnded = k; g_zhOpenEndedStart = g_zhDraws; }
void ZhClose(const std::string & k, std::initializer_list<const char *> prefixes)
{
	ZhCall(k);
	for (auto it = ZhOpenMap().begin(); it != ZhOpenMap().end();) {
		bool hit = false;
		for (const char * p : prefixes) if (it->first.compare(0, strlen(p), p) == 0) hit = true;
		if (hit) { ZhStats()[it->first].draws += g_zhDraws - it->second; it = ZhOpenMap().erase(it); }
		else ++it;
	}
}
struct ZhScope {
	std::string k; unsigned d;
	ZhScope(const std::string & key) : k(key) { ZhCall(k); d = g_zhDraws; }
	~ZhScope() { ZhStats()[k].draws += g_zhDraws - d; }
};
const char * ZhCtxName() { static const char * n[] = { "sonst", "Gelaende", "Objekte", "Bruecken" }; return n[g_zhShroudCtx & 3]; }
}
void ZhPrim(const char * k) { ZhEffStat & s = ZhStats()[k]; ++s.calls; ++s.draws; } // primitives: never close open effects
void ZhEffReset() { ZhStats().clear(); ZhOpenMap().clear(); g_zhOpenEnded.clear(); g_zhDraws = 0; }
void ZhEffDump(unsigned frame)
{
	ZhCloseOpenEnded();
	for (auto & o : ZhOpenMap()) { ZhStats()[o.first].draws += g_zhDraws - o.second; o.second = g_zhDraws; }
	const char * path = getenv("ZH_TEST_EFFLOG");
	if (!path || !*path) return;
	FILE * f = fopen(path, "a");
	if (!f) return;
	fprintf(f, "frame=%u draws=%u |", frame, g_zhDraws);
	for (auto & s : ZhStats()) fprintf(f, " %s=%u/%u;", s.first.c_str(), s.second.calls, s.second.draws);
	fprintf(f, "\n");
	fclose(f);
}
'''


def effects(t):
    last = list(re.finditer(r'^#include .*$', t, re.M))[-1]
    t = t[:last.end()] + HELPER + t[last.end():]
    missing = []
    for n in EFFECTS:
        m = list(re.finditer(r'^([A-Za-z_:]+[ \*]+)Renderer::' + n + r'\(', t, re.M))
        if len(m) != 1:
            missing.append((n, len(m)))
            continue
        if n in SPECIAL:
            stmt = SPECIAL[n]
        elif n in OPENERS:
            stmt = 'ZhOpenKey("%s");' % n
        elif n in CLOSERS:
            stmt = 'ZhClose("%s", {%s});' % (n, ', '.join('"%s"' % p for p in CLOSERS[n]))
        elif n in OPEN_ENDED:
            stmt = 'ZhOpenEnded("%s");' % n
        else:
            stmt = 'ZhScope zh_s("%s");' % n
        brace = t.index('{', m[0].end())
        t = t[:brace + 1] + '\n\t' + stmt + ' // ZH_TEST_EFFCOUNT' + t[brace + 1:]
    print('nicht gefunden:', missing)
    t = t.replace('\tdevice->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, vtx, sizeof(QuadVertex));',
                  '\t++g_zhDraws; // ZH_TEST_EFFCOUNT\n\tdevice->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, vtx, sizeof(QuadVertex));')
    assert t.count('++g_zhDraws;') == 1
    return t


def backend(t):
    a = '    device->DrawPrimitiveUP(D3DTypes[type], primitive_count, vertices, stride);'
    b = '    DX8Wrapper::_Get_D3D_Device8()->DrawPrimitive(D3DPT_POINTLIST, start_vertex, count)'
    assert t.count(a) == 1 and t.count(b) == 1
    t = t.replace(a, '    { extern unsigned g_zhDraws; extern void ZhPrim(const char *); ++g_zhDraws; ZhPrim("Draw_User_Primitives"); } // ZH_TEST_EFFCOUNT\n' + a)
    t = t.replace(b, '    { extern unsigned g_zhDraws; extern void ZhPrim(const char *); ++g_zhDraws; ZhPrim("Draw_Points"); } // ZH_TEST_EFFCOUNT\n' + b)
    return t


def wrapper(t):
    n = t.count('DX8CALL(DrawIndexedPrimitive(')
    assert n == 2, n
    return t.replace('DX8CALL(DrawIndexedPrimitive(', '{ extern unsigned g_zhDraws; ++g_zhDraws; } DX8CALL(DrawIndexedPrimitive(')


def ctx_around(t, start_text, end_text, value, count=1):
    """set g_zhShroudCtx = value before start_text, back to 0 after the next end_text"""
    assert t.count(start_text) == count, (start_text, t.count(start_text))
    pos = 0
    for _ in range(count):
        i = t.index(start_text, pos)
        line_start = t.rindex('\n', 0, i) + 1
        indent = t[line_start:i]
        t = t[:line_start] + indent + '{ extern int g_zhShroudCtx; g_zhShroudCtx = %d; } // ZH_TEST_EFFCOUNT\n' % value + t[line_start:]
        j = t.index(end_text, i + 80)
        k = t.index('\n', j)
        t = t[:k + 1] + indent + '{ extern int g_zhShroudCtx; g_zhShroudCtx = 0; } // ZH_TEST_EFFCOUNT\n' + t[k + 1:]
        pos = k
    return t


def scene(t):
    # terrain first (3 tabs), then objects (5 tabs)
    terr = '\t\t\trinfo.Push_Material_Pass(m_shroudMaterialPass);\n\t\t\trobj->Render(rinfo);'
    obj = '\t\t\t\t\trinfo.Push_Material_Pass(m_shroudMaterialPass);\n\t\t\t\t\trobj->Render(rinfo);'
    t = ctx_around(t, terr, 'rinfo.Pop_Material_Pass();', 1)
    t = ctx_around(t, obj, 'rinfo.Pop_Material_Pass();', 2)
    return t


def props(t):
    return ctx_around(t, 'rinfo.Push_Material_Pass(m_propShroudMaterialPass);', 'Pop_Material_Pass', 2)


def bridges(t):
    return ctx_around(t, 'W3DShaderManager::setShader(W3DShaderManager::ST_SHROUD_TEXTURE, 0);',
                      'W3DShaderManager::resetShader(W3DShaderManager::ST_SHROUD_TEXTURE);', 3)


def display(t):
    head = 'void W3DDisplay::draw()\n{\n'
    assert t.count(head) == 1
    t = t.replace(head, head + '\t{ extern void ZhEffReset(); ZhEffReset(); } // ZH_TEST_EFFCOUNT\n')
    cap = '\t\t\t\t\tSortingRendererClass::Flush();\n\t\t\t\t\tAsciiString path;'
    assert t.count(cap) == 1
    t = t.replace(cap, '\t\t\t\t\tSortingRendererClass::Flush();\n\t\t\t\t\t{ extern void ZhEffDump(unsigned); ZhEffDump(TheFrameCapture.frames.front()); } // ZH_TEST_EFFCOUNT\n\t\t\t\t\tAsciiString path;')
    return t


def heightmap(t):
    # the terrain's shroud pass: always "Gelaende", whoever renders the terrain
    s = 'rinfo.Peek_Additional_Pass(0)->Install_Materials();'
    assert t.count(s) == 2
    return t.replace(s, '{ extern int g_zhShroudCtx; g_zhShroudCtx = 1; } ' + s + ' { extern int g_zhShroudCtx; g_zhShroudCtx = 0; } // ZH_TEST_EFFCOUNT')


def shroudpass(t):
    # W3DShroudMaterialPassClass outside the terrain: objects (and props)
    a = 'void W3DShroudMaterialPassClass::Install_Materials() const\n{\n'
    b = 'void W3DShroudMaterialPassClass::UnInstall_Materials() const\n{\n'
    assert t.count(a) == 1 and t.count(b) == 1
    t = t.replace(a, a + '\t{ extern int g_zhShroudCtx; extern int g_zhShroudCtxByPass; if (g_zhShroudCtx == 0) { g_zhShroudCtx = 2; g_zhShroudCtxByPass = 1; } } // ZH_TEST_EFFCOUNT\n')
    t = t.replace(b, b + '\t{ extern int g_zhShroudCtx; extern int g_zhShroudCtxByPass; if (g_zhShroudCtxByPass) { g_zhShroudCtx = 0; g_zhShroudCtxByPass = 0; } } // ZH_TEST_EFFCOUNT\n')
    return t


rw('Core/Libraries/Source/WWVegas/WW3D2/Backend/DX8Effects.cpp', effects)
rw('Core/GameEngineDevice/Source/W3DDevice/GameClient/HeightMap.cpp', heightmap)
rw('GeneralsMD/Code/GameEngineDevice/Source/W3DDevice/GameClient/W3DShroud.cpp', shroudpass)
rw('Core/Libraries/Source/WWVegas/WW3D2/Backend/DX8Backend.cpp', backend)
rw('Core/Libraries/Source/WWVegas/WW3D2/dx8wrapper.cpp', wrapper)
rw('GeneralsMD/Code/GameEngineDevice/Source/W3DDevice/GameClient/W3DScene.cpp', scene)
rw('Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DPropBuffer.cpp', props)
rw('GeneralsMD/Code/GameEngineDevice/Source/W3DDevice/GameClient/W3DBridgeBuffer.cpp', bridges)
rw('Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp', display)
