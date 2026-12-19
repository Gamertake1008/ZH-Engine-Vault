"""TEST-ONLY, nie einchecken. Zaehlt im Sortier-Pool, warum zwei aufeinanderfolgende Dreiecke nicht im selben
Zeichenaufruf landen (Bitmaske: 1 Shader, 2 Material, 4 Soft/Billboard, 8 Textur, 16 Welt/Sicht-Matrix, 32 Lichter).
ZH_TEST_BRUCH=<datei>: beim Beenden je Maske die Anzahl, dazu je Textur die Zahl der Aufrufe (Name, Groesse).
Nur Bilder mit mindestens ZH_TEST_BRUCH_MIN Aufrufen (Standard 2000) werden gezaehlt: die schweren Stellen."""
import sys
root = sys.argv[1]

def patch(rel, edits):
    p = root + '/' + rel
    t = open(p, 'rb').read().decode('latin-1')
    crlf = '\r\n' in t
    t = t.replace('\r\n', '\n')
    for a, b in edits:
        assert t.count(a) == 1, (rel, t.count(a), a[:60])
        t = t.replace(a, b)
    if crlf:
        t = t.replace('\n', '\r\n')
    open(p, 'wb').write(t.encode('latin-1'))

SR = 'Core/Libraries/Source/WWVegas/WW3D2/sortingrenderer.cpp'
patch(SR, [
    ('static void Apply_Render_State(RenderStateStruct& render_state)\n',
     r'''// ---- ZH-Test (TEST-ONLY) ----
#include <map>
#include <string>
#include <vector>
#include "texture.h"
static unsigned long long zhBruch[64];
static std::map<std::string, unsigned long long> zhTex;
static unsigned zhAufrufe = 0;
struct ZhBruchFrame { unsigned long long m[64]; std::vector<std::pair<std::string,unsigned>> t; };
static ZhBruchFrame zhCur;
static void zhBruchSchreiben()
{
	const char* f = getenv("ZH_TEST_BRUCH"); if (!f) return;
	FILE* o = fopen(f, "w"); if (!o) return;
	for (int i = 0; i < 64; ++i) if (zhBruch[i]) fprintf(o, "M\t%d\t%llu\n", i, zhBruch[i]);
	for (auto& e : zhTex) fprintf(o, "T\t%llu\t%s\n", e.second, e.first.c_str());
	fclose(o);
}
static int zhMaske(const RenderStateStruct& a, const RenderStateStruct& b)
{
	int m = 0;
	if (a.shader.Get_Bits() != b.shader.Get_Bits()) m |= 1;
	if (a.material != b.material) m |= 2;
	if (a.soft_particles != b.soft_particles || a.particle_billboard != b.particle_billboard) m |= 4;
	for (int i = 0; i < Renderer::Get_Max_Textures_Per_Pass(); ++i) if (a.Textures[i] != b.Textures[i]) m |= 8;
	if (memcmp(&a.world, &b.world, sizeof(a.world)) != 0 || memcmp(&a.view, &b.view, sizeof(a.view)) != 0) m |= 16;
	if (a.material && b.material && a.material->Get_Lighting() && (memcmp(a.LightEnable, b.LightEnable, sizeof(a.LightEnable)) != 0 || memcmp(a.Lights, b.Lights, sizeof(a.Lights)) != 0)) m |= 32;
	return m;
}
static std::string zhTexName(const RenderStateStruct& s)
{
	TextureBaseClass* t = s.Textures[0];
	if (!t) return "(keine)";
	char b[64]; snprintf(b, sizeof(b), " %ux%u", t->Get_Width(), t->Get_Height());
	return std::string((const char*)t->Get_Texture_Name()) + b;
}
void ZhBruchBildEnde()
{
	static bool reg = false; if (!reg) { reg = true; atexit(&zhBruchSchreiben); }
	static unsigned minA = getenv("ZH_TEST_BRUCH_MIN") ? atoi(getenv("ZH_TEST_BRUCH_MIN")) : 2000;
	if (zhAufrufe >= minA) {
		for (int i = 0; i < 64; ++i) zhBruch[i] += zhCur.m[i];
		for (auto& e : zhCur.t) zhTex[e.first] += e.second;
		zhBruch[63] += 1; // gezaehlte Bilder
	}
	memset(zhCur.m, 0, sizeof(zhCur.m)); zhCur.t.clear(); zhAufrufe = 0;
}
// ---- Ende ZH-Test ----
static void Apply_Render_State(RenderStateStruct& render_state)
'''),
    ('\t\tApply_Render_State(start_node->sorting_state);\n\t\tRenderer::Draw_Triangles((start - chunkOffset) * 3, end - start, 0, vertex_count);\n',
     '\t\tApply_Render_State(start_node->sorting_state);\n\t\tRenderer::Draw_Triangles((start - chunkOffset) * 3, end - start, 0, vertex_count);\n'
     '\t\t++zhAufrufe; zhCur.t.push_back(std::make_pair(zhTexName(start_node->sorting_state), 1u)); // ZH-Test\n'
     '\t\tif (end < chunkEnd) ++zhCur.m[zhMaske(start_node->sorting_state, overlapping_nodes[tis[end].idx]->sorting_state)]; // ZH-Test\n'),
    ('\tDynamicIBAccessClass::_Reset(false);\n\tDynamicVBAccessClass::_Reset(false);\n',
     '\tDynamicIBAccessClass::_Reset(false);\n\tDynamicVBAccessClass::_Reset(false);\n\tZhBruchBildEnde(); // ZH-Test\n'),
])
print('eingespielt')
