"""TEST ONLY: ZH_D3D11_DEBUG=<datei> schaltet die D3D11-Debug-Schicht ein und schreibt nach jedem draw die neuen
Meldungen (hoechstens 200) in die Datei.  python d3d11-debug-test.py <engine>"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
a = '\tif (desc.debugLayer)\n\t\tflags |= D3D11_CREATE_DEVICE_DEBUG;\n'
assert s.count(a) == 1
s = s.replace(a, '\tif (desc.debugLayer || getenv("ZH_D3D11_DEBUG")) // ZH-TEST\n\t\tflags |= D3D11_CREATE_DEVICE_DEBUG;\n')
a = 'void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)\n{\n\tm_context->Draw(vertexCount, firstVertex);\n'
assert s.count(a) == 1
s = s.replace(a, a + r'''	if (const char* zp = getenv("ZH_D3D11_DEBUG")) // ZH-TEST
	{
		static int zn = 0;
		ComPtr<ID3D11InfoQueue> q;
		if (zn < 200 && SUCCEEDED(m_device->QueryInterface(__uuidof(ID3D11InfoQueue), reinterpret_cast<void**>(q.put()))))
		{
			const UINT64 n = q->GetNumStoredMessages();
			if (n && (zn == 0 || true))
				if (FILE* zf = fopen(zp, zn ? "a" : "w"))
				{
					for (UINT64 i = 0; i < n && zn < 200; ++i, ++zn)
					{
						SIZE_T len = 0; q->GetMessage(i, nullptr, &len);
						std::vector<char> buf(len); auto* m = reinterpret_cast<D3D11_MESSAGE*>(buf.data());
						if (SUCCEEDED(q->GetMessage(i, m, &len))) fprintf(zf, "%d sev %d id %d: %.*s\n", zn, (int)m->Severity, (int)m->ID, (int)m->DescriptionByteLength, m->pDescription);
					}
					fclose(zf);
				}
			q->ClearStoredMessages();
		}
	}
''')
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('d3d11-debug eingespielt')
