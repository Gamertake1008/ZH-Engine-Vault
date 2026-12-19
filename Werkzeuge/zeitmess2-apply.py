"""TEST-ONLY, NIE einchecken (Kollege 2026-12-18, Aufgabe "Wo geht die Zeit hin").
Wie zeitmess-apply.py (B17), aber eine Zeile je Engine-Bild (nicht je Logik-Tick) und mit Zeichen-Marken.
Zeiten in Nanosekunden gesammelt, in der CSV als Mikrosekunden (Kommazahl).
ZH_TEST_PROF=<datei.csv>: je Bild eine Zeile, Spalten siehe COLS unten (+ pathfind/aiplayer/partq = aeusserste
Funktion der Gruppe, nicht doppelt gezaehlt). Am Ende <datei.csv>.summe.txt mit allen Abschnitten (auch Update-Module).
   python zeitmess2-apply.py <repo>      (spielt ein, sichert nichts: vorher git status sauber pruefen)
   Zuruecksetzen: git -C <repo> checkout -- <die unten gelisteten Dateien>; danach grep -c "ZH-Test" = 0 pruefen."""
import os, sys
repo = sys.argv[1]
FILES = []

def edit(rel, old, new):
    p = os.path.join(repo, *rel.split('/'))
    t = open(p, encoding='latin-1', newline='').read()
    nl = chr(13) + chr(10) if chr(13) + chr(10) in t else chr(10)
    o, n = old.replace(chr(10), nl), new.replace(chr(10), nl)
    assert t.count(o) == 1, f'{rel}: Stelle nicht eindeutig ({t.count(o)}x): {old[:60]!r}'
    t = t.replace(o, n, 1)
    open(p, 'w', encoding='latin-1', newline='').write(t)
    if rel not in FILES:
        FILES.append(rel)

COLS = [
    ('engine', 'Engine: Update'), ('wait', 'Engine: Wait'),
    ('logic', 'GameLogic::update'), ('l_scripts', 'Logic: Scripts'), ('l_terrain', 'Logic: Terrain'), ('l_crc', 'Logic: CRC'),
    ('l_commands', 'Logic: Commands'), ('l_objects', 'Logic: Object updates'), ('l_ai', 'Logic: AI system'),
    ('l_build', 'Logic: BuildAssistant'), ('l_partition', 'Logic: Partition'), ('l_destroy', 'Logic: Destroy'),
    ('client', 'GameClient::update'), ('c_radar', 'Client: Radar'), ('c_audio', 'Client: Audio'), ('c_drawables', 'Client: Drawables'),
    ('c_terrainvis', 'Client: TerrainVisual'), ('c_display', 'Client: DisplayUpdate'), ('c_particles', 'Client: Particles'),
    ('c_draw', 'Client: Draw'), ('c_step', 'Client: Step'),
    ('d_shroud', 'Draw: Shroud'), ('d_partdraw', 'Draw: ParticleDraw'), ('d_shadowrt', 'Draw: ShadowRT'), ('d_views', 'Draw: Views'),
    ('d_post', 'Draw: PostFX'), ('d_ui', 'Draw: UI'), ('d_present', 'Draw: Present'),
    ('s_vis', 'Scene: VisCheck'), ('s_terrain', 'Scene: Terrain'), ('s_objects', 'Scene: Objects'), ('s_queue', 'Scene: Queue'),
    ('f_shadows', 'Flush: Shadows'), ('f_meshes', 'Flush: Meshes'), ('f_skin', 'Flush: Skin'), ('f_stencil', 'Flush: Stencil'),
    ('f_trees', 'Flush: Trees'), ('f_static', 'Flush: Static'), ('f_transl', 'Flush: Translucent'), ('f_particles', 'Flush: Particles'),
]
header = 'frame,nlogic,' + ','.join(c for c, _ in COLS) + ',pathfind,aiplayer,partq'
names = ', '.join(f'"{n}"' for _, n in COLS)

PROF = r'''#else

// ---- ZH-Test (TEST-ONLY, nie einchecken): Zeitmessung je Engine-Bild ----
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <unordered_map>
#include <string>
enum ZhProfCat { ZHP_NONE, ZHP_PATH, ZHP_AIPLAYER, ZHP_PARTITION };
struct ZhProfStat { std::string name; long long total = 0, count = 0, max = 0, tick = 0; int cat = 0; };
struct ZhProf
{
	std::unordered_map<const char *, ZhProfStat *> stats;
	std::unordered_map<std::string, ZhProfStat *> byName;
	int depth[4] = {0, 0, 0, 0};
	long long catTick[4] = {0, 0, 0, 0};
	FILE *csv = nullptr;
	bool checked = false;
	static ZhProf &get() { static ZhProf p; return p; }
	static long long now() { return std::chrono::duration_cast<std::chrono::nanoseconds>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
	static int cat(const char *n)
	{
		if (strncmp(n, "Pathfinder::", 12) == 0) return ZHP_PATH;
		if (strncmp(n, "AIPlayer::", 10) == 0 || strncmp(n, "AISkirmishPlayer::", 18) == 0) return ZHP_AIPLAYER;
		if (strncmp(n, "PartitionManager::", 18) == 0 || strncmp(n, "PartitionCell::", 15) == 0) return ZHP_PARTITION;
		return ZHP_NONE;
	}
	ZhProfStat *stat(const char *n)
	{
		auto it = stats.find(n);
		if (it != stats.end()) return it->second;
		auto bn = byName.find(n);
		ZhProfStat *s;
		if (bn != byName.end()) s = bn->second;
		else { s = new ZhProfStat; s->name = n; s->cat = cat(n); byName[n] = s; }
		stats[n] = s;
		return s;
	}
	long long tickOf(const char *n) { auto it = byName.find(n); return it == byName.end() ? 0 : it->second->tick; }
	void endFrame(unsigned frame)
	{
		static const char *cols[] = { @NAMES@ };
		if (!checked) { checked = true; const char *f = getenv("ZH_TEST_PROF"); if (f) { csv = fopen(f, "w"); if (csv) { fprintf(csv, "@HEADER@\n"); atexit(&ZhProf::writeSummary); } } }
		if (csv)
		{
			fprintf(csv, "%u,%lld", frame, byName.count("GameLogic::update") ? 0LL : 0LL);
			ZhProfStat *lg = byName.count("GameLogic::update") ? byName["GameLogic::update"] : nullptr;
			static long long lastLogicCount = 0;
			long long nl = lg ? lg->count - lastLogicCount : 0; if (lg) lastLogicCount = lg->count;
			fseek(csv, 0, SEEK_CUR);
			fprintf(csv, "|%lld", nl);
			for (const char *c : cols) fprintf(csv, ",%.1f", tickOf(c) / 1000.0);
			fprintf(csv, ",%.1f,%.1f,%.1f\n", catTick[ZHP_PATH] / 1000.0, catTick[ZHP_AIPLAYER] / 1000.0, catTick[ZHP_PARTITION] / 1000.0);
		}
		for (auto &kv : byName) kv.second->tick = 0;
		for (long long &c : catTick) c = 0;
	}
	static void writeSummary()
	{
		ZhProf &p = get();
		if (!p.csv) return;
		fclose(p.csv);
		std::string fn = std::string(getenv("ZH_TEST_PROF")) + ".summe.txt";
		FILE *f = fopen(fn.c_str(), "w");
		if (!f) return;
		fprintf(f, "name\tsumme_us\tanzahl\tmax_us\n");
		for (auto &kv : p.byName) fprintf(f, "%s\t%lld\t%lld\t%lld\n", kv.second->name.c_str(), kv.second->total / 1000, kv.second->count, kv.second->max / 1000);
		fclose(f);
	}
};
unsigned ZhProfLogicFrame();
struct ZhProfScope
{
	ZhProfStat *s; long long t0;
	explicit ZhProfScope(const char *n)
	{
		ZhProf &p = ZhProf::get();
		s = p.stat(n);
		++p.depth[s->cat];
		t0 = ZhProf::now();
	}
	~ZhProfScope()
	{
		long long d = ZhProf::now() - t0;
		ZhProf &p = ZhProf::get();
		s->total += d; s->tick += d; ++s->count; if (d > s->max) s->max = d;
		if (--p.depth[s->cat] == 0 && s->cat != ZHP_NONE) p.catTick[s->cat] += d;
	}
};
inline void ZhProfEndFrame() { ZhProf::get().endFrame(ZhProfLogicFrame()); }
#define ZHP_CAT2(a, b) a##b
#define ZHP_CAT(a, b) ZHP_CAT2(a, b)
#define PROFILER_FRAME_IMAGE_SIZE 0
#define PROFILER_FRAME_IMAGE_INTERVAL_MS 0
#define PROFILER_SECTION ZhProfScope ZHP_CAT(zhProfScope, __LINE__)(__FUNCTION__)
#define PROFILER_SECTION_NAME(name) ZhProfScope ZHP_CAT(zhProfScope, __LINE__)(name)
#define PROFILER_SECTION_COLOR(color) ZhProfScope ZHP_CAT(zhProfScope, __LINE__)(__FUNCTION__)
#define PROFILER_SECTION_NAMECOLOR(name, color) ZhProfScope ZHP_CAT(zhProfScope, __LINE__)(name)
#define PROFILER_SECTION_DYNAMIC(text) ZhProfScope ZHP_CAT(zhProfScope, __LINE__)(text)
// ---- Ende ZH-Test ----
'''
# Zeile vereinfachen: frame,nlogic,...
PROF = PROF.replace('''			fprintf(csv, "%u,%lld", frame, byName.count("GameLogic::update") ? 0LL : 0LL);
			ZhProfStat *lg = byName.count("GameLogic::update") ? byName["GameLogic::update"] : nullptr;
			static long long lastLogicCount = 0;
			long long nl = lg ? lg->count - lastLogicCount : 0; if (lg) lastLogicCount = lg->count;
			fseek(csv, 0, SEEK_CUR);
			fprintf(csv, "|%lld", nl);
''', '''			auto lgIt = byName.find("GameLogic::update");
			static long long lastLogicCount = 0;
			long long nl = lgIt == byName.end() ? 0 : lgIt->second->count - lastLogicCount;
			if (lgIt != byName.end()) lastLogicCount = lgIt->second->count;
			fprintf(csv, "%u,%lld", frame, nl);
''')
PROF = PROF.replace('@NAMES@', names).replace('@HEADER@', header)

edit('Core/Libraries/Source/Lib/Include/Lib/Profile.h',
     '#else\n\n#define PROFILER_FRAME_IMAGE_SIZE 0\n#define PROFILER_FRAME_IMAGE_INTERVAL_MS 0\n#define PROFILER_SECTION ((void)0)\n#define PROFILER_SECTION_NAME(name) ((void)0)\n#define PROFILER_SECTION_COLOR(color) ((void)0)\n#define PROFILER_SECTION_NAMECOLOR(name, color) ((void)0)\n#define PROFILER_SECTION_DYNAMIC(text) ((void)0)\n',
     PROF)

# --- GameEngine.cpp: Bild-Rahmen, Warten, Ton, Radar, step
GE = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
edit(GE, '\nvoid GameEngine::update()\n',
     '\n// ZH-Test (TEST-ONLY): Logik-Frame fuer die Zeitmessung\nunsigned ZhProfLogicFrame() { return TheGameLogic ? TheGameLogic->getFrame() : 0; }\n\nvoid GameEngine::update()\n')
edit(GE, '\t\t\tTheRadar->UPDATE();\n', '\t\t\t{ PROFILER_SECTION_NAME("Client: Radar"); TheRadar->UPDATE(); } // ZH-Test\n')
edit(GE, '\t\t\tTheAudio->UPDATE();\n', '\t\t\t{ PROFILER_SECTION_NAME("Client: Audio"); TheAudio->UPDATE(); } // ZH-Test\n')
edit(GE, '\t\t\t\tTheGameClient->step();\n', '\t\t\t\t{ PROFILER_SECTION_NAME("Client: Step"); TheGameClient->step(); } // ZH-Test\n')
edit(GE, '\t\t\t\t\t// compute a frame\n\t\t\t\t\tupdate();\n',
     '\t\t\t\t\t// compute a frame\n\t\t\t\t\t{ PROFILER_SECTION_NAME("Engine: Update"); update(); } // ZH-Test\n')
edit(GE, '\t\t\tTheFramePacer->update();\n\t\t}\n',
     '\t\t\t{ PROFILER_SECTION_NAME("Engine: Wait"); TheFramePacer->update(); } // ZH-Test\n\t\t\tZhProfEndFrame(); // ZH-Test\n\t\t}\n')

# --- GameClient.cpp
GC = 'GeneralsMD/Code/GameEngine/Source/GameClient/GameClient.cpp'
edit(GC, '\t\tconst Real timeScale = TheFramePacer->getActualLogicTimeScaleOverFpsRatio();\n',
     '\t\tPROFILER_SECTION_NAME("Client: Drawables"); // ZH-Test (bis Ende des if-Blocks)\n\t\tconst Real timeScale = TheFramePacer->getActualLogicTimeScaleOverFpsRatio();\n')
edit(GC, '\t\tTheTerrainVisual->UPDATE();\n', '\t\tPROFILER_SECTION_NAME("Client: TerrainVisual"); // ZH-Test\n\t\tTheTerrainVisual->UPDATE();\n')
edit(GC, '\t// update display\n\t{\n\t\tTheDisplay->UPDATE();\n', '\t// update display\n\t{\n\t\tPROFILER_SECTION_NAME("Client: DisplayUpdate"); // ZH-Test\n\t\tTheDisplay->UPDATE();\n')
edit(GC, '\t\tTheParticleSystemManager->UPDATE();\n', '\t\t{ PROFILER_SECTION_NAME("Client: Particles"); TheParticleSystemManager->UPDATE(); } // ZH-Test\n')
edit(GC, '\t\tTheDisplay->DRAW();\n\t}\n\n\t{\n\t\t// let display string factory',
     '\t\tPROFILER_SECTION_NAME("Client: Draw"); // ZH-Test\n\t\tTheDisplay->DRAW();\n\t}\n\n\t{\n\t\t// let display string factory')

# --- W3DDisplay.cpp
WD = 'Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp'
edit(WD, '\t\t\t\t\tTheTerrainRenderObject->getShroud()->render(primaryW3DView->get3DCamera());\n',
     '\t\t\t\t\tPROFILER_SECTION_NAME("Draw: Shroud"); // ZH-Test\n\t\t\t\t\tTheTerrainRenderObject->getShroud()->render(primaryW3DView->get3DCamera());\n')
edit(WD, '\t\t\tTheParticleSystemManager->DRAW();\n', '\t\t\t{ PROFILER_SECTION_NAME("Draw: ParticleDraw"); TheParticleSystemManager->DRAW(); } // ZH-Test\n')
edit(WD, '\t\t\tif (TheW3DProjectedShadowManager)\n\t\t\t\tTheW3DProjectedShadowManager->updateRenderTargetTextures();\n',
     '\t\t\tif (TheW3DProjectedShadowManager)\n\t\t\t{ PROFILER_SECTION_NAME("Draw: ShadowRT"); TheW3DProjectedShadowManager->updateRenderTargetTextures(); } // ZH-Test\n')
edit(WD, '\t\t\t\tdrawViews();\n\n\t\t\t\tRenderer::Apply_Post_Effects(postEffects);\n',
     '\t\t\t\t{ PROFILER_SECTION_NAME("Draw: Views"); drawViews(); } // ZH-Test\n\n\t\t\t\t{ PROFILER_SECTION_NAME("Draw: PostFX"); Renderer::Apply_Post_Effects(postEffects); } // ZH-Test\n')
edit(WD, '\t\t\t\t// draw the user interface\n\t\t\t\tTheInGameUI->DRAW();\n',
     '\t\t\t\t// draw the user interface\n\t\t\t\t{ PROFILER_SECTION_NAME("Draw: UI"); // ZH-Test\n\t\t\t\tTheInGameUI->DRAW();\n')
edit(WD, '\t\t\t\tif( TheMouse )\n\t\t\t\t\tTheMouse->DRAW();\n\n\t\t\t\tif ( m_videoStream',
     '\t\t\t\tif( TheMouse )\n\t\t\t\t\tTheMouse->DRAW();\n\t\t\t\t} // ZH-Test\n\n\t\t\t\tif ( m_videoStream')
edit(WD, '\t\t\t\t\t\tTheGameEngine->setQuitting(TRUE);\n\t\t\t\t}\n\t\t\t\t// render is all done!\n\t\t\t\tWW3D::End_Render();\n',
     '\t\t\t\t\t\tTheGameEngine->setQuitting(TRUE);\n\t\t\t\t}\n\t\t\t\t// render is all done!\n\t\t\t\t{ PROFILER_SECTION_NAME("Draw: Present"); WW3D::End_Render(); } // ZH-Test\n')

# --- W3DScene.cpp
SC = 'GeneralsMD/Code/GameEngineDevice/Source/W3DDevice/GameClient/W3DScene.cpp'
edit(SC, 'void RTS3DScene::Visibility_Check(CameraClass * camera)\n{\n',
     'void RTS3DScene::Visibility_Check(CameraClass * camera)\n{\n\tPROFILER_SECTION_NAME("Scene: VisCheck"); // ZH-Test\n')
edit(SC, 'terrain is always visible. jba.\n\t{\n', 'terrain is always visible. jba.\n\t{\n\t\tPROFILER_SECTION_NAME("Scene: Terrain"); // ZH-Test\n')
edit(SC, '\tif (m_drawTerrainOnly) {\n\t\treturn;\n\t}\n\n\t// loop through all render objects in the list:\n\tfor (it.First(&RenderList); !it.Is_Done();)\n',
     '\tif (m_drawTerrainOnly) {\n\t\treturn;\n\t}\n\n\t{ PROFILER_SECTION_NAME("Scene: Objects"); // ZH-Test\n\t// loop through all render objects in the list:\n\tfor (it.First(&RenderList); !it.Is_Done();)\n')
edit(SC, '\t//Tell shadow manager to render shadows at the end of this frame\n',
     '\t} // ZH-Test\n\t{ PROFILER_SECTION_NAME("Scene: Queue"); // ZH-Test\n\t//Tell shadow manager to render shadows at the end of this frame\n')
edit(SC, '\t\tTheParticleSystemManager->queueParticleRender();\n\t}\n}\n',
     '\t\tTheParticleSystemManager->queueParticleRender();\n\t}\n\t} // ZH-Test\n}\n')
edit(SC, '\tPrepareShadows();\n\n\t//don\'t draw shadows in this mode because they interfere with destination alpha or are invisible (wireframe)\n\tif (m_customPassMode == SCENE_PASS_DEFAULT && Get_Extra_Pass_Polygon_Mode() == EXTRA_PASS_DISABLE)\n\t\tDoShadows(rinfo, false);',
     '\t{ PROFILER_SECTION_NAME("Flush: Shadows"); // ZH-Test\n\t{ PROFILER_SECTION_NAME("Shadow: Prepare"); PrepareShadows(); } // ZH-Test\n\n\t//don\'t draw shadows in this mode because they interfere with destination alpha or are invisible (wireframe)\n\tif (m_customPassMode == SCENE_PASS_DEFAULT && Get_Extra_Pass_Polygon_Mode() == EXTRA_PASS_DISABLE)\n\t\t{ PROFILER_SECTION_NAME("Shadow: Decals"); DoShadows(rinfo, false); }\n\t} // ZH-Test\n\t')
edit(SC, '\tTheDX8MeshRenderer.Flush();\t//draw all non-translucent objects.\n',
     '\t{ PROFILER_SECTION_NAME("Flush: Meshes"); TheDX8MeshRenderer.Flush(); } // ZH-Test\n')
edit(SC, '\tif (Renderer::Has_Stencil())\n\t\tflushOccludedObjectsIntoStencil(rinfo);\n\n\t// (gth) CNC3 Flush the shader meshes\n\tSHD_FLUSH;\n',
     '\t{ PROFILER_SECTION_NAME("Flush: Stencil"); // ZH-Test\n\tif (Renderer::Has_Stencil())\n\t\tflushOccludedObjectsIntoStencil(rinfo);\n\n\t// (gth) CNC3 Flush the shader meshes\n\tSHD_FLUSH;\n\t} // ZH-Test\n')
edit(SC, '\tDoTrees(rinfo);\n', '\t{ PROFILER_SECTION_NAME("Flush: Trees"); DoTrees(rinfo); } // ZH-Test\n')
edit(SC, '\t\tDoShadows(rinfo, true);\t//draw all stencil shadows\n',
     '\t\t{ PROFILER_SECTION_NAME("Flush: Shadows"); { PROFILER_SECTION_NAME("Shadow: Volumes"); DoShadows(rinfo, true); } } // ZH-Test\n')
edit(SC, 'DoShadows(rinfo, true); } } // ZH-Test\n\n\tWW3D::Render_And_Clear_Static_Sort_Lists(rinfo);\t//draws things like water\n',
     'DoShadows(rinfo, true); } } // ZH-Test\n\n\t{ PROFILER_SECTION_NAME("Flush: Static"); WW3D::Render_And_Clear_Static_Sort_Lists(rinfo); } // ZH-Test\n')
edit(SC, '\t\tflushTranslucentObjects(rinfo);\t//draw all translucent meshes which don\'t need per-polygon sorting.\n',
     '\t\t{ PROFILER_SECTION_NAME("Flush: Translucent"); flushTranslucentObjects(rinfo); } // ZH-Test\n')
edit(SC, '\t{\n\t\t//USE_PERF_TIMER(translucentRender)\n', '\t{\n\t\tPROFILER_SECTION_NAME("Flush: Particles"); // ZH-Test\n\t\t//USE_PERF_TIMER(translucentRender)\n')

# --- meshrenderer.cpp: CPU-Skinning
MR = 'Core/Libraries/Source/WWVegas/WW3D2/meshrenderer.cpp'
edit(MR, 'void DX8SkinFVFCategoryContainer::Render()\n{\n', 'void DX8SkinFVFCategoryContainer::Render()\n{\n\tPROFILER_SECTION_NAME("Flush: Skin"); // ZH-Test\n')

# --- Rahmen-Marken (nur in summe.txt): wo die restliche Zeit von Draw: Views steckt
edit(SC, 'void RTS3DScene::Render(RenderInfoClass & rinfo)\n{\n', 'void RTS3DScene::Render(RenderInfoClass & rinfo)\n{\n\tPROFILER_SECTION_NAME("Scene: Render"); // ZH-Test\n')
edit(SC, 'void RTS3DScene::Customized_Render( RenderInfoClass &rinfo )\n{\n', 'void RTS3DScene::Customized_Render( RenderInfoClass &rinfo )\n{\n\tPROFILER_SECTION_NAME("Scene: Customized"); // ZH-Test\n')
edit(SC, '\t\tit.Peek_Obj()->On_Frame_Update();\n', '\t\t{ PROFILER_SECTION_NAME("Scene: FrameUpdate"); { PROFILER_SECTION_DYNAMIC(typeid(*it.Peek_Obj()).name()); it.Peek_Obj()->On_Frame_Update(); } } // ZH-Test\n')
WV = 'Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DView.cpp'
edit(WV, 'void W3DView::draw()\n{\n', 'void W3DView::draw()\n{\n\tPROFILER_SECTION_NAME("View: Draw"); // ZH-Test\n')
edit(WV, '\t\tW3DDisplay::m_3DScene->doRender( m_3DCamera );\n\t\tW3DDisplay::m_3DScene->Set_Extra_Pass_Polygon_Mode(SceneClass::EXTRA_PASS_DISABLE);\n',
     '\t\t{ PROFILER_SECTION_NAME("View: Scene3D"); W3DDisplay::m_3DScene->doRender( m_3DCamera ); } // ZH-Test\n\t\tW3DDisplay::m_3DScene->Set_Extra_Pass_Polygon_Mode(SceneClass::EXTRA_PASS_DISABLE);\n')

print('eingespielt:', ' '.join(FILES))
