"""TEST ONLY (Weg Schritt 9, Pruefluecke Kantenglaettung): Mit ZH_TEST_MSAA_QUALITY=<zahl> legt das D3D11-RHI jede
mehrfach abgetastete Textur mit dieser SampleDesc.Quality an (0 = Muster des Treibers, wie heute; 4294967295 =
D3D11_STANDARD_MULTISAMPLE_PATTERN, 4294967294 = D3D11_CENTER_MULTISAMPLE_PATTERN). Damit laesst sich messen, welches
Abtastmuster das D3D8 der Karte benutzt. Mit ZH_TEST_MSAA_LINEAR=1 loest der Rueckpuffer linear (UNORM) statt
gammakorrekt (sRGB) auf. Nie einchecken.   python msaa-muster-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
P = E + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
EDITS = [
('''	td.SampleDesc.Count = std::max(1u, desc.sampleCount);
	td.BindFlags = toD3DBind(desc.bind);
''', '''	td.SampleDesc.Count = std::max(1u, desc.sampleCount);
	if (td.SampleDesc.Count > 1 && getenv("ZH_TEST_MSAA_QUALITY")) td.SampleDesc.Quality = (UINT)strtoul(getenv("ZH_TEST_MSAA_QUALITY"), nullptr, 10); // ZH-TEST msaa
	td.BindFlags = toD3DBind(desc.bind);
'''),
('''	m_context->ResolveSubresource(m_gammaResolveTemp.get(), 0, s->texture(), 0, DXGI_FORMAT_B8G8R8A8_UNORM_SRGB);
''', '''	m_context->ResolveSubresource(m_gammaResolveTemp.get(), 0, s->texture(), 0, getenv("ZH_TEST_MSAA_LINEAR") ? DXGI_FORMAT_B8G8R8A8_UNORM : DXGI_FORMAT_B8G8R8A8_UNORM_SRGB); // ZH-TEST msaa
'''),
]
raw = open(P, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')
for old, new in EDITS:
    if sys.argv[2] == 'apply':
        assert s.count(old) == 1, old[:60]
        s = s.replace(old, new)
    else:
        assert s.count(new) == 1, new[:60]
        s = s.replace(new, old)
assert (sys.argv[2] == 'apply') == ('ZH-TEST' in s)
if crlf:
    s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8'))
print(sys.argv[2], 'ok')
