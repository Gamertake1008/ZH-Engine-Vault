"""TEST-ONLY, nie einchecken. ZH_TEST_PZAEHL=<datei>: je gezeichnetem Bild eine Zeile
partikel_gesamt, systeme, partikel_sichtbar, topf_max_ecken, topf_max_dreiecke, toepfe, groesstes_system, systeme_ab_2048, partikel_darin
(Werte des vorigen Bildes; Topf = SortingRendererClass-Pool). Auf zeitmess2-Stand aufsetzbar."""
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

patch('Core/Libraries/Source/WWVegas/WW3D2/sortingrenderer.cpp', [
    ('void SortingRendererClass::Flush_Sorting_Pool()\n{\n\tif (!overlapping_node_count) return;\n',
     'unsigned g_zhTestPoolVerts = 0, g_zhTestPoolPolys = 0, g_zhTestPools = 0; // ZH-Test TEST-ONLY\n'
     'void SortingRendererClass::Flush_Sorting_Pool()\n{\n\tif (!overlapping_node_count) return;\n'
     '\tif (overlapping_vertex_count > g_zhTestPoolVerts) g_zhTestPoolVerts = overlapping_vertex_count; // ZH-Test TEST-ONLY\n'
     '\tif (overlapping_polygon_count > g_zhTestPoolPolys) g_zhTestPoolPolys = overlapping_polygon_count; // ZH-Test TEST-ONLY\n'
     '\t++g_zhTestPools; // ZH-Test TEST-ONLY\n'),
])

patch('Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DParticleSys.cpp', [
    ('\tm_readyToRender = false;\n\n\t//reset each frame\n',
     '\tm_readyToRender = false;\n\n'
     '\t{ // ZH-Test TEST-ONLY\n'
     '\t\textern unsigned g_zhTestPoolVerts, g_zhTestPoolPolys, g_zhTestPools;\n'
     '\t\tstatic FILE* zhF = getenv("ZH_TEST_PZAEHL") ? fopen(getenv("ZH_TEST_PZAEHL"), "w") : nullptr;\n'
     '\t\tif (zhF) {\n'
     '\t\t\tUnsignedInt zhMax = 0, zhGross = 0, zhGrossSumme = 0;\n'
     '\t\t\tfor (ParticleSystem* zhS : TheParticleSystemManager->getAllParticleSystems()) { UnsignedInt c = zhS->getParticleCount(); if (c > zhMax) zhMax = c; if (c >= 2048) { ++zhGross; zhGrossSumme += c; } }\n'
     '\t\t\tfprintf(zhF, "%u,%u,%d,%u,%u,%u,%u,%u,%u\\n", TheParticleSystemManager->getParticleCount(), TheParticleSystemManager->getParticleSystemCount(),\n'
     '\t\t\t\t(int)m_onScreenParticleCount, g_zhTestPoolVerts, g_zhTestPoolPolys, g_zhTestPools, zhMax, zhGross, zhGrossSumme);\n'
     '\t\t\tfflush(zhF);\n'
     '\t\t}\n'
     '\t\tg_zhTestPoolVerts = g_zhTestPoolPolys = g_zhTestPools = 0;\n'
     '\t} // ZH-Test TEST-ONLY\n\n'
     '\t//reset each frame\n'),
])
print('eingespielt')
