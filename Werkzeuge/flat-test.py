"""TEST ONLY (6g9): erzwingt das flache Gelaende (FlatHeightMapRenderObjClass, Begin_Flat_Terrain).
  ZH_TEST_FLAT=1           Gelaende-Detailstufe NO_WATER, sobald die Karte geladen ist (die INI setzt sie sonst fest)
  ZH_TEST_FLAT_CLOUD=0|1   m_useCloudMap dazu (sonst wie es ist)
  ZH_TEST_FLAT_LIGHT=0|1   m_useLightMap dazu
  ZH_TEST_FLAT_NOSHROUD=1  kein Shroud-Objekt (wie ShroudOn = No in der INI)
  ZH_TEST_FLAT_LOG=<datei> zaehlt die Aufrufe von FlatTerrainShaderPixelShader::set je Variante (Ebenen 0..3)
python flat-test.py <engine>"""
import sys
root = sys.argv[1]
def edit(rel, pairs):
    p = root + '/' + rel
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in pairs:
        assert s.count(a) == 1, (rel, a[:60]); s = s.replace(a, b)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
edit('Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp', [(
'''	if (TheGlobalData->m_terrainLOD == TERRAIN_LOD_AUTOMATIC && TheTerrainRenderObject)
	{
		calculateTerrainLOD();
	}
''', '''	if (getenv("ZH_TEST_FLAT") && TheGlobalData->m_terrainLOD != TERRAIN_LOD_NO_WATER && TheTerrainRenderObject
		&& TheTerrainRenderObject->getMap() != nullptr) // ZH-TEST: once the map is there
	{
		if (const char * c = getenv("ZH_TEST_FLAT_CLOUD")) TheWritableGlobalData->m_useCloudMap = c[0] == '1';
		if (const char * l = getenv("ZH_TEST_FLAT_LIGHT")) TheWritableGlobalData->m_useLightMap = l[0] == '1';
		TheWritableGlobalData->m_terrainLOD = TERRAIN_LOD_NO_WATER;
		TheTerrainRenderObject->adjustTerrainLOD(0);
	}
	if (TheGlobalData->m_terrainLOD == TERRAIN_LOD_AUTOMATIC && TheTerrainRenderObject)
	{
		calculateTerrainLOD();
	}
''')])
edit('Core/GameEngineDevice/Source/W3DDevice/GameClient/BaseHeightMap.cpp', [(
'''	if (TheGlobalData->m_shroudOn)
		m_shroud = NEW W3DShroud;''', '''	if (TheGlobalData->m_shroudOn && !getenv("ZH_TEST_FLAT_NOSHROUD")) // ZH-TEST
		m_shroud = NEW W3DShroud;''')])
edit('Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DShaderManager.cpp', [(
'''	Renderer::Begin_Flat_Terrain(terrain);
	return TRUE;''', '''	if (const char * zp = getenv("ZH_TEST_FLAT_LOG")) // ZH-TEST
	{
		static unsigned zc[4] = {};
		const int zl = (terrain.use_shroud ? 1 : 0) + (terrain.use_clouds ? 1 : 0) + (terrain.use_light_map ? 1 : 0);
		if ((++zc[zl] & (zc[zl] - 1)) == 0)
			if (FILE * zf = fopen(zp, "a")) { fprintf(zf, "flat layers %d: %u calls\\n", zl, zc[zl]); fclose(zf); }
	}
	Renderer::Begin_Flat_Terrain(terrain);
	return TRUE;''')])
print('flat-test eingespielt')
