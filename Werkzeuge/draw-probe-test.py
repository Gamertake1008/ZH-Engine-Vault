"""TEST ONLY (6g8): D3D11Device::draw(3, 0) (ScaledCopy, Bildschirm-Dreieck) schreibt mit ZH_DRAW_PROBE=<datei> die ersten 20 Male,
was wirklich gebunden ist: PS-SRV 0 mit Ressource, Renderziel mit Ressource, Viewport, Shader.  python draw-probe-test.py <engine>"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
a = 'void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)\n{\n'
assert s.count(a) == 1
s = s.replace(a, a + r'''	if (const char* zp = getenv("ZH_DRAW_PROBE"); zp && vertexCount == 3 && firstVertex == 0) // ZH-TEST
	{
		static int zn = 0;
		if (zn++ < 20)
			if (FILE* zf = fopen(zp, zn > 1 ? "a" : "w"))
			{
				ID3D11ShaderResourceView* srv = nullptr; m_context->PSGetShaderResources(0, 1, &srv);
				ID3D11RenderTargetView* rtv = nullptr; ID3D11DepthStencilView* dsv = nullptr; m_context->OMGetRenderTargets(1, &rtv, &dsv);
				ID3D11Resource* rs = nullptr; ID3D11Resource* rr = nullptr; if (srv) srv->GetResource(&rs); if (rtv) rtv->GetResource(&rr);
				UINT nvp = 1; D3D11_VIEWPORT vp = {}; m_context->RSGetViewports(&nvp, &vp);
				ID3D11PixelShader* ps = nullptr; m_context->PSGetShader(&ps, nullptr, nullptr);
				ID3D11InputLayout* il = nullptr; m_context->IAGetInputLayout(&il);
				D3D11_PRIMITIVE_TOPOLOGY topo; m_context->IAGetPrimitiveTopology(&topo);
				fprintf(zf, "%d srv=%p res=%p rtv=%p res=%p dsv=%p vp=%g,%g %gx%g ps=%p layout=%p topo=%d\n", zn, (void*)srv, (void*)rs, (void*)rtv, (void*)rr, (void*)dsv,
					vp.TopLeftX, vp.TopLeftY, vp.Width, vp.Height, (void*)ps, (void*)il, (int)topo);
				fclose(zf);
				for (IUnknown* u : { (IUnknown*)srv, (IUnknown*)rs, (IUnknown*)rtv, (IUnknown*)rr, (IUnknown*)dsv, (IUnknown*)ps, (IUnknown*)il }) if (u) u->Release();
			}
	}
''')
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('draw-probe eingespielt')
