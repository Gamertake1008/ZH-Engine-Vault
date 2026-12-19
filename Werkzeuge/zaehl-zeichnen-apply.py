"""TEST-ONLY, nie einchecken. Nach zaehl-partikel-apply.py und zaehl-systeme-apply.py einspielen.
Teilt das Partikel-Zeichnen (zeitmess2 f_particles = DoParticles + SortingRendererClass::Flush) mit __rdtsc auf und
haengt an die T-Zeile von ZH_TEST_PZAEHL an (Takte, letzte Spalte Anzahl):
doparticles, flush, flush_liste, sortieren, zeichnen(Draw_Sorting_Pool_Chunk), pool_gesamt, zeichenaufrufe."""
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

SC = 'GeneralsMD/Code/GameEngineDevice/Source/W3DDevice/GameClient/W3DScene.cpp'
patch(SC, [
    ('\t\t\tDoParticles(rinfo);\t//queue up particles for rendering.\n\n\t\tSortingRendererClass::Flush();\t//draw sorted translucent polygons like particles.\n',
     '\t\t{ extern unsigned long long g_zhT[16]; unsigned long long zt = __rdtsc(); // ZH-Test\n'
     '\t\t\tDoParticles(rinfo);\t//queue up particles for rendering.\n'
     '\t\tg_zhT[10] += __rdtsc() - zt; zt = __rdtsc(); // ZH-Test\n'
     '\t\tSortingRendererClass::Flush();\t//draw sorted translucent polygons like particles.\n'
     '\t\tg_zhT[11] += __rdtsc() - zt; } // ZH-Test\n'),
])
t = open(root + '/' + SC, 'rb').read()
if b'<intrin.h>' not in t:
    nl = b'\r\n' if b'\r\n' in t else b'\n'
    i = t.index(nl, t.index(b'#include')) + len(nl)
    t = t[:i] + b'#include <intrin.h> // ZH-Test' + nl + t[i:]
    open(root + '/' + SC, 'wb').write(t)

SR = 'Core/Libraries/Source/WWVegas/WW3D2/sortingrenderer.cpp'
patch(SR, [
    ('#include "sortingrenderer.h"\n', '#include "sortingrenderer.h"\n#include <intrin.h> // ZH-Test\nextern unsigned long long g_zhT[16]; // ZH-Test\n'),
    ('\t\tApply_Render_State(start_node->sorting_state);\n\t\tRenderer::Draw_Triangles((start - chunkOffset) * 3, end - start, 0, vertex_count);\n',
     '\t\tApply_Render_State(start_node->sorting_state);\n\t\tRenderer::Draw_Triangles((start - chunkOffset) * 3, end - start, 0, vertex_count);\n\t\t++g_zhT[15]; // ZH-Test\n'),
    ('\t\tDraw_Sorting_Pool_Chunk(tis, chunkOffset, chunkEnd, vertex_count);\n',
     '\t\t{ unsigned long long zt = __rdtsc(); Draw_Sorting_Pool_Chunk(tis, chunkOffset, chunkEnd, vertex_count); g_zhT[14] += __rdtsc() - zt; } // ZH-Test\n'),
    ('\t\tDraw_Sorting_Pool_Chunk(tis, chunkOffset, chunkEnd, (unsigned short)overlapping_vertex_count);\n',
     '\t\t{ unsigned long long zt = __rdtsc(); Draw_Sorting_Pool_Chunk(tis, chunkOffset, chunkEnd, (unsigned short)overlapping_vertex_count); g_zhT[14] += __rdtsc() - zt; } // ZH-Test\n'),
    ('\tWWPROFILE("SortingRenderer::Flush");\n', '\tWWPROFILE("SortingRenderer::Flush");\n\tunsigned long long zhL = __rdtsc(); // ZH-Test\n'),
    ('\tbool old_enable=Renderer::Is_Triangle_Draw_Enabled();\n\tRenderer::Enable_Triangle_Draw(_EnableTriangleDraw);\n\tFlush_Sorting_Pool();\n',
     '\tg_zhT[12] += __rdtsc() - zhL; // ZH-Test\n\tbool old_enable=Renderer::Is_Triangle_Draw_Enabled();\n\tRenderer::Enable_Triangle_Draw(_EnableTriangleDraw);\n'
     '\t{ unsigned long long zt = __rdtsc(); Flush_Sorting_Pool(); g_zhT[8] += __rdtsc() - zt; } // ZH-Test\n'),
])
t = open(root + '/' + SR, 'rb').read().decode('latin-1')
assert t.count('\tSort(tis, tis + overlapping_polygon_count);') == 2
t = t.replace('\tSort(tis, tis + overlapping_polygon_count);',
              '\t{ unsigned long long zt = __rdtsc(); Sort(tis, tis + overlapping_polygon_count); g_zhT[13] += __rdtsc() - zt; } // ZH-Test')
open(root + '/' + SR, 'wb').write(t.encode('latin-1'))

WP = 'Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DParticleSys.cpp'
patch(WP, [
    ('\t\t\tfor (int zi = 0; zi < 16; ++zi) g_zhT[zi] = 0;\n',
     '\t\t\tfprintf(zhF, "Z,%llu,%llu,%llu,%llu,%llu,%llu,%llu\\n", g_zhT[10], g_zhT[11], g_zhT[12], g_zhT[13], g_zhT[14], g_zhT[8], g_zhT[15]);\n'
     '\t\t\tfor (int zi = 0; zi < 16; ++zi) g_zhT[zi] = 0;\n'),
])
print('eingespielt')
