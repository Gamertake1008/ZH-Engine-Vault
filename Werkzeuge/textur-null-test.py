"""TEST ONLY, nie einchecken (Aufgabe 32): jede Textur ohne Startinhalt (Default, Shader-Ressource, kein
Renderziel) wird nach dem Anlegen in allen Mip-Stufen mit Nullen gefuellt. Verschwindet damit das Wackeln,
liest die GPU irgendwo nie beschriebenen Speicher.  Aufruf: python textur-null-test.py <engine>"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
raw = open(p, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')
a = '''	HRESULT hr = m_device->CreateTexture2D(&td, init.empty() ? nullptr : init.data(), texture.put());
	if (FAILED(hr))
	{
		fail(hresultText("CreateTexture2D", hr));
		return nullptr;
	}
'''
assert s.count(a) == 1
b = a + '''	// ZH-TEST Aufgabe 32: Texturen ohne Startinhalt mit Nullen fuellen
	if (init.empty() && !multisampled && td.Usage == D3D11_USAGE_DEFAULT && (td.BindFlags & D3D11_BIND_SHADER_RESOURCE)
		&& !(td.BindFlags & (D3D11_BIND_RENDER_TARGET | D3D11_BIND_DEPTH_STENCIL)))
	{
		D3D11_TEXTURE2D_DESC made = {};
		texture->GetDesc(&made);
		unsigned bpp = 4, block = 0;
		switch (desc.format)
		{
		case Format::BC1_UNorm: block = 8; break;
		case Format::BC2_UNorm: case Format::BC3_UNorm: block = 16; break;
		case Format::B5G6R5_UNorm: case Format::B5G5R5A1_UNorm: case Format::B4G4R4A4_UNorm: case Format::R8G8_UNorm: case Format::R8G8_SNorm: bpp = 2; break;
		case Format::A8_UNorm: case Format::R8_UNorm: bpp = 1; break;
		case Format::R16G16B16A16_Float: bpp = 8; break;
		default: bpp = 4; break;
		}
		std::vector<unsigned char> zeros;
		for (UINT m = 0; m < made.MipLevels; ++m)
		{
			const UINT w = std::max(1u, made.Width >> m), h = std::max(1u, made.Height >> m);
			const UINT pitch = block ? ((w + 3) / 4) * block : w * bpp;
			const UINT rows = block ? (h + 3) / 4 : h;
			zeros.assign(size_t(pitch) * rows, 0);
			m_context->UpdateSubresource(texture.get(), D3D11CalcSubresource(m, 0, made.MipLevels), nullptr, zeros.data(), pitch, 0);
		}
	}
'''
s = s.replace(a, b)
if crlf:
    s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8'))
print('Texturen mit Nullen')
