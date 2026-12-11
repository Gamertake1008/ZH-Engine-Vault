"""TEST ONLY (Aufgabe 41): Wartet auf die GPU nur an der Baum-Zeichnung. Nie einchecken.
ZH_TEST_SYNCTREE=before: vor jeder Baum-Zeichnung warten, bis alles davor fertig ist.
ZH_TEST_SYNCTREE=after:  nach jeder Baum-Zeichnung warten, bis sie fertig ist.
  python syncbaum-test.py <engine>   (zurueck: git checkout -- .)"""
import sys

def patch(p, pairs):
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in pairs:
        assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))

root = sys.argv[1]
patch(root + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp', [
    ('void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)\n', '''// ZH-TEST syncbaum begin
extern "C" int g_zhSyncTree; extern "C" { int g_zhSyncTree = 0; } // 1 = vor der naechsten DrawIndexed warten, 2 = danach
static void zhTestWait(ID3D11Device* dev, ID3D11DeviceContext* c)
{
	D3D11_QUERY_DESC qd = { D3D11_QUERY_EVENT, 0 }; ID3D11Query* q = nullptr; if (FAILED(dev->CreateQuery(&qd, &q))) return;
	c->End(q); BOOL done = FALSE; while (c->GetData(q, &done, sizeof(done), 0) != S_OK || !done) {} q->Release();
}
// ZH-TEST syncbaum end

void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)
'''),
    ('\tm_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n',
     '\tif (g_zhSyncTree == 1) zhTestWait(m_device.get(), m_context.get());\n\tm_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n\tif (g_zhSyncTree == 2) zhTestWait(m_device.get(), m_context.get());\n\tg_zhSyncTree = 0;\n')])
patch(root + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp', [
    ('static void Draw_Indexed(uint32_t applied_bits, rhi::Topology topology, unsigned index_count, unsigned first_index)\n',
     'extern "C" int g_zhSyncTree;\nstatic void Draw_Indexed(uint32_t applied_bits, rhi::Topology topology, unsigned index_count, unsigned first_index)\n'),
    ('        context.setConstantBuffer(rhi::ShaderStage::Vertex, render::effectslot::EffectConstants, TreeConstantsBuffer.get());\n    }\n',
     '''        context.setConstantBuffer(rhi::ShaderStage::Vertex, render::effectslot::EffectConstants, TreeConstantsBuffer.get());
        static int zhMode = -1;
        if (zhMode < 0) { const char* m = std::getenv("ZH_TEST_SYNCTREE"); zhMode = !m ? 0 : (m[0] == 'b' ? 1 : 2); }
        g_zhSyncTree = zhMode;
    }
''')])
print('ok')
