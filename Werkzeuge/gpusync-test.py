"""TEST ONLY (Zeitrauschen, nach Aufgabe 38): ZH_TEST_GPUSYNC=all|vor|nach|<n> laesst die DX11-exe auf die GPU warten
(Event-Abfrage, liest nichts zurueck): all = nach jeder Zeichnung (wie sync-test.py), vor = nur direkt vor jeder
Baum-Zeichnung, nach = nur direkt danach, <n> = vor der n-ten indizierten Zeichnung jedes Bildes (ab 1),
alpha = vor jeder Zeichnung mit Alpha-Test (alle drei Zeichenwege). Grenzt ein, welche Ueberlappung auf der GPU das Rauschen macht.
Nie einchecken.   python gpusync-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
R = E + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
B = E + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp'
IDLE = '''} } // ZH-TEST gpusync begin (global, out of rhi and its unnamed namespace)
static ID3D11Device* ZhDev = nullptr; static ID3D11DeviceContext* ZhCtx = nullptr;
int zhTestGpuSyncMode() { static int m = -1; if (m < 0) { const char* e = getenv("ZH_TEST_GPUSYNC"); m = !e ? 0 : !strcmp(e, "all") ? 1 : !strcmp(e, "vor") ? 2 : !strcmp(e, "nach") ? 3 : !strcmp(e, "alpha") ? 4 : atoi(e) > 0 ? 100 + atoi(e) : 0; } return m; }
void zhTestGpuIdle()
{
	if (!ZhDev) return;
	D3D11_QUERY_DESC qd = { D3D11_QUERY_EVENT, 0 }; ID3D11Query* q = nullptr; if (FAILED(ZhDev->CreateQuery(&qd, &q))) return;
	ZhCtx->End(q); BOOL done = FALSE; while (ZhCtx->GetData(q, &done, sizeof(done), 0) != S_OK || !done) {} q->Release();
}
namespace rhi { namespace { // ZH-TEST gpusync end

void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)
'''
edits = {
 R: [('void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)\n', IDLE),
     ('	m_context->Draw(vertexCount, firstVertex);\n', '	m_context->Draw(vertexCount, firstVertex);\n	ZhDev = m_device.get(); ZhCtx = m_context.get(); if (zhTestGpuSyncMode() == 1) zhTestGpuIdle(); // ZH-TEST gpusync\n'),
     ('	m_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);\n', '	m_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);\n	ZhDev = m_device.get(); ZhCtx = m_context.get(); if (zhTestGpuSyncMode() == 1) zhTestGpuIdle(); // ZH-TEST gpusync\n'),
     ('	m_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n', '	m_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n	ZhDev = m_device.get(); ZhCtx = m_context.get(); if (zhTestGpuSyncMode() == 1) zhTestGpuIdle(); // ZH-TEST gpusync\n')],
 B: [('    context.drawIndexed(index_count, first_index, int32_t(DrawDevice.baseVertex));\n',
      '''    if (ActiveEffect == DrawEffect::Trees && zhTestGpuSyncMode() == 2) zhTestGpuIdle(); // ZH-TEST gpusync
    if (zhTestGpuSyncMode() == 4 && (bits & render::w3d::MASK_ALPHATEST)) zhTestGpuIdle(); // ZH-TEST gpusync
    if (zhTestGpuSyncMode() > 100 && ++ZhDrawInFrame == zhTestGpuSyncMode() - 100) zhTestGpuIdle(); // ZH-TEST gpusync
    context.drawIndexed(index_count, first_index, int32_t(DrawDevice.baseVertex));
    if (ActiveEffect == DrawEffect::Trees && zhTestGpuSyncMode() == 3) zhTestGpuIdle(); // ZH-TEST gpusync
'''),
     ('static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;\n', 'static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;\nint zhTestGpuSyncMode(); void zhTestGpuIdle(); static int ZhDrawInFrame = 0; // ZH-TEST gpusync\n'),
     ('    context.drawInstanced(4, count, 0, start_vertex);\n', '    if (zhTestGpuSyncMode() == 4 && (bits & render::w3d::MASK_ALPHATEST)) zhTestGpuIdle(); // ZH-TEST gpusync\n    context.drawInstanced(4, count, 0, start_vertex);\n'),
     ('    context.draw(vertex_count, 0);\n}\n', '    if (zhTestGpuSyncMode() == 4 && (bits & render::w3d::MASK_ALPHATEST)) zhTestGpuIdle(); // ZH-TEST gpusync\n    context.draw(vertex_count, 0);\n}\n'),
     ('void Renderer::End_Scene(bool flip_frame)\n{\n', 'void Renderer::End_Scene(bool flip_frame)\n{\n    ZhDrawInFrame = 0; // ZH-TEST gpusync\n')],
}
for p, es in edits.items():
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in es:
        x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
        assert s.count(x) == 1, (p, x[:60]); s = s.replace(x, y)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
print('gpusync', sys.argv[2])
