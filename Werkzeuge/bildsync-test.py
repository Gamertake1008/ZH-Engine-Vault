"""TEST ONLY (Zeitrauschen, nach Aufgabe 38): Mit ZH_TEST_FRAMESYNC=1 wartet die DX11-exe nach jedem Present, bis
die GPU fertig ist (Event-Abfrage, liest nichts zurueck). Anders als sync-test.py (Warten nach jeder Zeichnung)
nur einmal je Bild. Behebt das das Zeitrauschen, reicht fuer deterministische Aufnahmen ein Warten je Bild.
Nie einchecken.   python bildsync-test.py <engine> apply|revert"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
a = '''	m_swapChain->Present(m_vsync ? 1 : 0, flags);
'''
b = a + '''	if (getenv("ZH_TEST_FRAMESYNC")) // ZH-TEST framesync
	{
		D3D11_QUERY_DESC zq = { D3D11_QUERY_EVENT, 0 }; ID3D11Query* q = nullptr;
		if (SUCCEEDED(m_device->CreateQuery(&zq, &q))) { m_context->End(q); BOOL done = FALSE; while (m_context->GetData(q, &done, sizeof(done), 0) != S_OK || !done) {} q->Release(); }
	}
'''
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
assert s.count(x) == 1; s = s.replace(x, y)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('framesync', sys.argv[2])
