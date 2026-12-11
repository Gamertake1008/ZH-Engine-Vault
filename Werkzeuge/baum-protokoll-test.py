"""TEST ONLY (Zeitrauschen Baeume, nach Aufgabe 38): Mit ZH_TEST_TREELOG=<pfad> schreibt jedes Spiel nach
<pfad>-<pid>.txt je Baum-Zeichnung:
  - W3DTreeBuffer::drawTrees: Logik-Frame, timeScale, Wiegestellungen, Zahl der bewegten Baeume
  - D3D11-Backend (Zeichnung mit Effekt Trees): Pruefsummen aller Eingaben der Zeichnung
    (Baum-Konstanten, Material-Konstanten, Eckpunkt- und Indexpuffer im Spiegel, Index-Bereich,
    Texturen und LOD der Stufen 0/1, Pipeline).
Laufen zwei Spiele mit verschiedenem Bild, zeigt der Vergleich der Protokolle, ob die Eingaben schon
verschieden sind (Spielcode) oder gleich (dann liegt es hinter dem Backend).
Nie einchecken.   python baum-protokoll-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
LOG = r'''
// ZH-TEST treelog begin
#include <cstdio>
#include <cstdlib>
#include <process.h>
static FILE* ZhTestTreeLog()
{
	static FILE* f = nullptr; static bool tried = false;
	if (!tried) { tried = true; const char* p = getenv("ZH_TEST_TREELOG");
		if (p) { char n[512]; sprintf(n, "%s-%d.txt", p, _getpid()); f = fopen(n, "a"); if (f) setvbuf(f, nullptr, _IONBF, 0); } }
	return f;
}
static unsigned long long ZhTestHash(const void* d, size_t n, unsigned long long h = 1469598103934665603ULL)
{
	const unsigned char* p = (const unsigned char*)d; for (size_t i = 0; i < n; ++i) { h ^= p[i]; h *= 1099511628211ULL; } return h;
}
// ZH-TEST treelog end
'''
edits = {
 E + '/Core/Libraries/Source/Render/Include/Render/BufferResource.h': [
  ('	bool isLocked() const { return m_locked; }\n',
   '	bool isLocked() const { return m_locked; }\n	const uint8_t* testMirror() const { return m_mirror.data(); } // ZH-TEST treelog\n')],
 E + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp': [
  ('static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;\n',
   'static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;\n' + LOG),
  ('''        std::memcpy(context.map(TreeConstantsBuffer.get(), rhi::MapMode::WriteDiscard), &TreeEffect, sizeof(TreeEffect));
''', '''        std::memcpy(context.map(TreeConstantsBuffer.get(), rhi::MapMode::WriteDiscard), &TreeEffect, sizeof(TreeEffect));
        if (FILE* zf = ZhTestTreeLog()) // ZH-TEST treelog
        {
            const render::BufferResource* zv = DrawDevice.vertexBuffer->resource.get();
            const render::BufferResource* zi = DrawDevice.indexBuffer->resource.get();
            const DeviceStage& z0 = DrawDevice.stages[0]; const DeviceStage& z1 = DrawDevice.stages[1];
            fprintf(zf, "dx tree %016llx mat %016llx %016llx vb %016llx (%u) ib %016llx (%u) idx %u %u %u tex %p/%u %p/%u pipe %p\\n",
                ZhTestHash(&TreeEffect, sizeof(TreeEffect)), ZhTestHash(&vertex_constants, sizeof(vertex_constants)),
                ZhTestHash(&pixel_constants, sizeof(pixel_constants)), ZhTestHash(zv->testMirror(), zv->sizeBytes()), zv->sizeBytes(),
                ZhTestHash(zi->testMirror(), zi->sizeBytes()), zi->sizeBytes(), index_count, first_index, (unsigned)DrawDevice.baseVertex,
                (const void*)z0.texture, z0.texture ? (unsigned)z0.texture->lod() : 0u, (const void*)z1.texture, z1.texture ? (unsigned)z1.texture->lod() : 0u,
                (const void*)pipeline);
        }
''')],
 E + '/Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DTreeBuffer.cpp': [
  ('DECLARE_PERF_TIMER(Tree_Render)\n', LOG + 'DECLARE_PERF_TIMER(Tree_Render)\n'),
  ('''	m_isTerrainPass = false;

	if (m_needToUpdateTexture) {''', '''	m_isTerrainPass = false;
	if (FILE* zf = ZhTestTreeLog()) // ZH-TEST treelog
	{
		Int zMoving = 0;
		for (Int zt = 0; zt < m_numTrees; zt++) if (m_trees[zt].pushAsideDelta != 0.0f || m_trees[zt].m_toppleState != TOPPLE_UPRIGHT) zMoving++;
		fprintf(zf, "game frame %u scale %.9g sway %.9g %.9g %.9g trees %d moving %d tex %d all %d\\n", TheGameLogic->getFrame(), timeScale,
			m_curSwayOffset[0], m_curSwayOffset[1], m_curSwayOffset[2], m_numTrees, zMoving, (int)m_needToUpdateTexture, (int)m_updateAllKeys);
	}

	if (m_needToUpdateTexture) {''')],
}
for p, es in edits.items():
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in es:
        x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
        assert s.count(x) == 1, (p, x[:60]); s = s.replace(x, y)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
print('treelog', sys.argv[2])
