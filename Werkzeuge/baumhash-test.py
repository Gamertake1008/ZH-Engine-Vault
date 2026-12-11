"""Test-Patch Aufgabe 41 (nur lokal, nie committen): Prueffsummen der Eingaben jeder Baum-Zeichnung.
ZH_TEST_TREEHASH=<datei>: je Baum-Zeichnung eine Zeile
  <nr> tree=<TreeEffect> vb=<ganzer Spiegel des Vertex-Puffers> ib=<Spiegel Index-Puffer> fi=<first_index> n=<index_count> bv=<baseVertex>
Anwenden: python baumhash-test.py <engine-dir>; zuruecksetzen mit git checkout -- .
"""
import sys, os
root = sys.argv[1]

def patch(rel, pairs):
    p = os.path.join(root, rel)
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in pairs:
        assert s.count(a) == 1, (rel, a[:60])
        s = s.replace(a, b)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))

patch('Core/Libraries/Source/Render/Include/Render/BufferResource.h', [(
    '	bool isLocked() const { return m_locked; }\n',
    '	bool isLocked() const { return m_locked; }\n	const uint8_t* zhTestMirror() const { return m_mirror.data(); }\n')])

patch('Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp', [(
    'static void Draw_Indexed(uint32_t applied_bits, rhi::Topology topology, unsigned index_count, unsigned first_index)\n',
    '''static uint64_t zhTestFnv(const void* p, size_t n)
{
    uint64_t h = 1469598103934665603ull;
    for (size_t i = 0; i < n; ++i) { h ^= static_cast<const uint8_t*>(p)[i]; h *= 1099511628211ull; }
    return h;
}
static void Draw_Indexed(uint32_t applied_bits, rhi::Topology topology, unsigned index_count, unsigned first_index)
'''), (
    '''        context.setConstantBuffer(rhi::ShaderStage::Vertex, render::effectslot::EffectConstants, TreeConstantsBuffer.get());
    }
''',
    '''        context.setConstantBuffer(rhi::ShaderStage::Vertex, render::effectslot::EffectConstants, TreeConstantsBuffer.get());
        static FILE* zhLog = nullptr; static bool zhInit = false; static unsigned zhNr = 0;
        if (!zhInit) { zhInit = true; const char* f = std::getenv("ZH_TEST_TREEHASH"); if (f && *f) zhLog = std::fopen(f, "w"); }
        if (zhLog)
        {
            const render::BufferResource* vb = DrawDevice.vertexBuffer->resource.get();
            const render::BufferResource* ib = DrawDevice.indexBuffer->resource.get();
            std::fprintf(zhLog, "%u tree=%016llx vb=%016llx ib=%016llx fi=%u n=%u bv=%u\\n", zhNr++,
                (unsigned long long)zhTestFnv(&TreeEffect, sizeof(TreeEffect)),
                (unsigned long long)zhTestFnv(vb->zhTestMirror(), vb->sizeBytes()),
                (unsigned long long)zhTestFnv(ib->zhTestMirror(), ib->sizeBytes()),
                first_index, index_count, unsigned(DrawDevice.baseVertex));
            std::fflush(zhLog);
        }
    }
''')])
p = os.path.join(root, 'Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp')
s = open(p, 'rb').read().decode('utf-8')
if '#include <cstdio>' not in s:
    i = s.index('#include')
    s = s[:i] + '#include <cstdio>\r\n#include <cstdlib>\r\n' + s[i:]
    open(p, 'wb').write(s.encode('utf-8'))
print('ok')
