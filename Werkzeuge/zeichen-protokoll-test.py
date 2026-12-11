"""TEST ONLY (Zeitrauschen, nach Aufgabe 38): Mit ZH_TEST_DRAWLOG=<pfad> schreibt die DX11-exe nach <pfad>-<pid>.txt
je Zeichnung eine Zeile mit Pruefsummen aller Eingaben, die das Bild bestimmen:
  Effekt, ShaderClass-Bits, Vertexformat, Viewport, Stencil-Referenz, Vertex-/Pixel-/Effekt-Konstanten,
  benutzte Indizes und Eckpunkte (aus dem Spiegel), Texturen der Stufen 0-3 als Inhalts-Pruefsumme
  (TextureResource::testHash, bei jedem Hochladen nachgefuehrt; Render-Ziele als RT markiert), Sampler-Felder.
Am Bildende eine Zeile "frame". Laufen zwei Spiele mit verschiedenem Bild, zeigt die erste verschiedene Zeile,
wo der Unterschied entsteht; sind alle gleich, liegt er hinter den Eingaben.
Nie einchecken.   python zeichen-protokoll-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
HASH = '''static inline unsigned long long ZhTestHash(const void* d, size_t n, unsigned long long h = 1469598103934665603ULL) // ZH-TEST drawlog
{
	const unsigned char* p = (const unsigned char*)d; for (size_t i = 0; i < n; ++i) { h ^= p[i]; h *= 1099511628211ULL; } return h;
}
'''
LOG = '''
// ZH-TEST drawlog begin
#include <cstdio>
#include <cstdlib>
#include <process.h>
''' + HASH + '''static FILE* ZhTestDrawLog()
{
	static FILE* f = nullptr; static bool tried = false;
	if (!tried) { tried = true; const char* p = getenv("ZH_TEST_DRAWLOG");
		if (p) { char n[512]; sprintf(n, "%s-%d.txt", p, _getpid()); f = fopen(n, "w"); } }
	return f;
}
static void ZhTestStages(FILE* f)
{
	for (unsigned s = 0; s < 4; ++s)
	{
		const DeviceStage& st = DrawDevice.stages[s];
		const render::TextureResource* r = st.texture ? st.texture->resource() : nullptr;
		unsigned v[7] = { (unsigned)st.minFilter, (unsigned)st.magFilter, (unsigned)st.mipFilter, (unsigned)st.addressU, (unsigned)st.addressV, st.borderColor, st.maxAnisotropy };
		fprintf(f, " t%u %s%016llx/%u s%016llx", s, r && r->isRenderTarget() ? "RT" : "", r ? r->testHash : 0ULL,
			st.texture ? (unsigned)st.texture->lod() : 0u, ZhTestHash(v, sizeof(v)));
	}
}
static void ZhTestCommon(FILE* f, const char* kind, uint32_t bits, const void* vc, size_t vcs, const void* pc, size_t pcs)
{
	fprintf(f, "%s e%d b%08x fvf%08x vp%d,%d,%d,%d sr%u vc%016llx pc%016llx", kind, (int)ActiveEffect, bits, (unsigned)DrawDevice.vertexFormat,
		(int)Viewport.x, (int)Viewport.y, (int)Viewport.width, (int)Viewport.height, (unsigned)DrawDevice.stencilRef,
		ZhTestHash(vc, vcs), ZhTestHash(pc, pcs));
	ZhTestStages(f);
}
// ZH-TEST drawlog end
'''
edits = {
 E + '/Core/Libraries/Source/Render/Include/Render/TextureResource.h': [
  ('	void setPalette(const uint32_t* palette);\n',
   '	void setPalette(const uint32_t* palette);\n	unsigned long long testHash = 0; // ZH-TEST drawlog: content of every upload\n')],
 E + '/Core/Libraries/Source/Render/Include/Render/BufferResource.h': [
  ('	bool isLocked() const { return m_locked; }\n',
   '	bool isLocked() const { return m_locked; }\n	const uint8_t* testMirror() const { return m_mirror.data(); } // ZH-TEST drawlog\n')],
 E + '/Core/Libraries/Source/Render/Source/TextureResource.cpp': [
  ('namespace render\n{\n', 'namespace render\n{\n' + HASH, ),
  ('			init.push_back({ initial[i].data(), pitch });\n',
   '			init.push_back({ initial[i].data(), pitch });\n			t->testHash = ZhTestHash(initial[i].data(), initial[i].size(), t->testHash ^ i); // ZH-TEST drawlog\n'),
  ('	m_device.context().updateTexture(m_texture.get(), level, whole ? nullptr : &r, m_scratch.data(), dstPitch);\n',
   '	m_device.context().updateTexture(m_texture.get(), level, whole ? nullptr : &r, m_scratch.data(), dstPitch);\n'
   '	{ int zr[5] = { (int)level, r.left, r.top, r.right, r.bottom }; testHash = ZhTestHash(m_scratch.data(), m_scratch.size(), ZhTestHash(zr, sizeof(zr), testHash)); } // ZH-TEST drawlog\n')],
}
B = E + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp'
edits[B] = [
  ('static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;\n',
   'static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;\n#include <cstdio> // ZH-TEST drawlog\nstatic FILE* ZhTestDrawLog(); // ZH-TEST drawlog\n'),
  # after the definition of Set_Stage_Texture (DrawDevice, ActiveEffect, Viewport are known there)
  ('// The viewport of the draws. Direct3D 8 puts the pixel centres on whole coordinates: the\n',
   LOG + '// The viewport of the draws. Direct3D 8 puts the pixel centres on whole coordinates: the\n'),
  ('    context.drawIndexed(index_count, first_index, int32_t(DrawDevice.baseVertex));\n',
   '''    if (FILE* zf = ZhTestDrawLog()) // ZH-TEST drawlog
    {
        ZhTestCommon(zf, "ix", bits, &vertex_constants, sizeof(vertex_constants), &pixel_constants, sizeof(pixel_constants));
        unsigned long long ze = 0;
        if (ActiveEffect == DrawEffect::Trees) ze = ZhTestHash(&TreeEffect, sizeof(TreeEffect));
        else if (ActiveEffect == DrawEffect::Terrain || ActiveEffect == DrawEffect::FlatTerrain || ActiveEffect == DrawEffect::Road || ActiveEffect == DrawEffect::Water) ze = ZhTestHash(&LayerEffect, sizeof(LayerEffect));
        const uint16_t* zi = (const uint16_t*)DrawDevice.indexBuffer->resource->testMirror() + first_index;
        unsigned zmin = 0xffffffffu, zmax = 0;
        for (unsigned k = 0; k < index_count; ++k) { if (zi[k] < zmin) zmin = zi[k]; if (zi[k] > zmax) zmax = zi[k]; }
        unsigned long long zv = 0;
        if (index_count)
        {
            const size_t zb = (size_t(DrawDevice.baseVertex) + zmin) * DrawDevice.vertexStride, zs = size_t(zmax - zmin + 1) * DrawDevice.vertexStride;
            if (zb + zs <= DrawDevice.vertexBuffer->resource->sizeBytes()) zv = ZhTestHash(DrawDevice.vertexBuffer->resource->testMirror() + zb, zs);
            else zv = 1;
        }
        fprintf(zf, " fx%016llx ib%016llx vb%016llx n%u f%u bv%u st%u\\n", ze, ZhTestHash(zi, index_count * 2u), zv, index_count, first_index,
            (unsigned)DrawDevice.baseVertex, (unsigned)DrawDevice.vertexStride);
    }
    context.drawIndexed(index_count, first_index, int32_t(DrawDevice.baseVertex));
'''),
  ('    context.drawInstanced(4, count, 0, start_vertex);\n',
   '''    if (FILE* zf = ZhTestDrawLog()) // ZH-TEST drawlog
    {
        ZhTestCommon(zf, "ps", bits, &vertex_constants, sizeof(vertex_constants), &pixel_constants, sizeof(pixel_constants));
        const size_t zb = size_t(start_vertex) * DrawDevice.vertexStride, zs = size_t(count) * DrawDevice.vertexStride;
        fprintf(zf, " fx%016llx vb%016llx n%u f%u\\n", ZhTestHash(&constants, sizeof(constants)),
            zb + zs <= DrawDevice.vertexBuffer->resource->sizeBytes() ? ZhTestHash(DrawDevice.vertexBuffer->resource->testMirror() + zb, zs) : 1ULL, (unsigned)count, (unsigned)start_vertex);
    }
    context.drawInstanced(4, count, 0, start_vertex);
'''),
  ('    context.draw(vertex_count, 0);\n}\n',
   '''    if (FILE* zf = ZhTestDrawLog()) // ZH-TEST drawlog
    {
        ZhTestCommon(zf, "up", bits, &vertex_constants, sizeof(vertex_constants), &pixel_constants, sizeof(pixel_constants));
        fprintf(zf, " fx%016llx vb%016llx n%u\\n", ZhTestHash(&constants, sizeof(constants)), ZhTestHash(vertices, size), (unsigned)vertex_count);
    }
    context.draw(vertex_count, 0);
}
'''),
  ('''void Renderer::End_Scene(bool flip_frame)
{
    WWASSERT(Is_Main_Thread());
''', '''void Renderer::End_Scene(bool flip_frame)
{
    WWASSERT(Is_Main_Thread());
    if (FILE* zf = ZhTestDrawLog()) fprintf(zf, "frame %d\\n", (int)flip_frame); // ZH-TEST drawlog
'''),
]
for p, es in edits.items():
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in es:
        x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
        assert s.count(x) == 1, (p, x[:70], s.count(x)); s = s.replace(x, y)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
print('drawlog', sys.argv[2])
