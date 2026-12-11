"""TEST ONLY (Aufgabe 38): Mit ZH_TEST_SYNC=1 wartet D3D11Device nach jeder Zeichnung, bis die GPU fertig ist
(Event-Abfrage), ohne zurueckzulesen. Zeigt, ob das Zeitrauschen ein CPU/GPU-Wettlauf ist. Nie einchecken.
  python sync-test.py <engine>   (zurueck: git checkout -- .)"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
helper = '''// ZH-TEST sync begin
static void zhTestSync(ID3D11Device* dev, ID3D11DeviceContext* c)
{
	static int on = -1; if (on < 0) on = getenv("ZH_TEST_SYNC") ? 1 : 0; if (!on) return;
	D3D11_QUERY_DESC qd = { D3D11_QUERY_EVENT, 0 }; ID3D11Query* q = nullptr; if (FAILED(dev->CreateQuery(&qd, &q))) return;
	c->End(q); BOOL done = FALSE; while (c->GetData(q, &done, sizeof(done), 0) != S_OK || !done) {} q->Release();
}
// ZH-TEST sync end

void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)
'''
for a, b in [('void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)\n', helper),
             ('\tm_context->Draw(vertexCount, firstVertex);\n', '\tm_context->Draw(vertexCount, firstVertex);\n\tzhTestSync(m_device.get(), m_context.get());\n'),
             ('\tm_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);\n', '\tm_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);\n\tzhTestSync(m_device.get(), m_context.get());\n'),
             ('\tm_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n', '\tm_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n\tzhTestSync(m_device.get(), m_context.get());\n')]:
    assert s.count(a) == 1, a; s = s.replace(a, b)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('eingespielt:', p)
