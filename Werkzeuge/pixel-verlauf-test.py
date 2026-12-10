"""TEST ONLY (Schritt 7): Pixel-Verlauf der DX11-exe. Mit ZH_PIXEL_PROBE=x,y,<datei> liest D3D11Device nach jeder
Zeichnung die Farbe des Pixels (x,y) im gebundenen Renderziel zurueck und schreibt die Zeichnungen, die ihn aendern
(Nummer im Bild, Pixel-/Vertex-Shader-Name, Anzahl, Textur 0, Mischung, Tiefe/Stencil), fuer jedes aufgenommene Bild
(captureBackBuffer) in die Datei. Langsam (liest nach jeder Zeichnung zurueck). Nie einchecken.
  python pixel-verlauf-test.py <engine> apply|revert"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
HELPER = r'''// ZH-TEST pixel probe begin
static std::string g_probeFrame; static int g_probeDraw = 0; static uint32_t g_probeLast = 0xFFFFFFFFu; static int g_probeX = -1, g_probeY = -1; static std::string g_probeFile;
static std::string probeName(ID3D11DeviceChild* o) { if (!o) return "-"; static const GUID k = { 0x429b8c22, 0x9188, 0x4b0c, { 0x87, 0x42, 0xac, 0xb0, 0xbf, 0x85, 0xc2, 0x00 } }; char b[128] = {}; UINT n = sizeof(b) - 1; if (FAILED(o->GetPrivateData(k, &n, b))) return "?"; return std::string(b, n); }
static void probeGeometry(ID3D11Device* dev, ID3D11DeviceContext* c, UINT indexCount, UINT firstIndex, INT baseVertex)
{
	const char* dump = getenv("ZH_PIXEL_PROBE_GEO"); static int done = 0; if (!dump || indexCount != 72 || done >= 6) return;
	ID3D11ShaderResourceView* srv = nullptr; c->PSGetShaderResources(0, 1, &srv); if (!srv) return; ID3D11Resource* r = nullptr; srv->GetResource(&r); srv->Release(); ID3D11Texture2D* t = nullptr; UINT tw = 0; if (SUCCEEDED(r->QueryInterface(__uuidof(ID3D11Texture2D), (void**)&t))) { D3D11_TEXTURE2D_DESC d; t->GetDesc(&d); tw = d.Width; t->Release(); } r->Release(); if (tw != 128) return;
	ID3D11Buffer* vb = nullptr; UINT stride = 0, voff = 0; c->IAGetVertexBuffers(0, 1, &vb, &stride, &voff); ID3D11Buffer* ib = nullptr; DXGI_FORMAT fmt; UINT ioff = 0; c->IAGetIndexBuffer(&ib, &fmt, &ioff);
	auto readBack = [&](ID3D11Buffer* b, std::vector<BYTE>& out) { D3D11_BUFFER_DESC bd; b->GetDesc(&bd); D3D11_BUFFER_DESC sd = {}; sd.ByteWidth = bd.ByteWidth; sd.Usage = D3D11_USAGE_STAGING; sd.CPUAccessFlags = D3D11_CPU_ACCESS_READ; ID3D11Buffer* st = nullptr; if (FAILED(dev->CreateBuffer(&sd, nullptr, &st))) return; c->CopyResource(st, b); D3D11_MAPPED_SUBRESOURCE m; if (SUCCEEDED(c->Map(st, 0, D3D11_MAP_READ, 0, &m))) { out.assign((const BYTE*)m.pData, (const BYTE*)m.pData + bd.ByteWidth); c->Unmap(st, 0); } st->Release(); };
	if (vb && ib) { std::vector<BYTE> vd, id; readBack(vb, vd); readBack(ib, id); if (FILE* f = fopen(dump, "a")) { ++done; fprintf(f, "=== DX11 draw indices %u first %u base %d stride %u voff %u ioff %u fmt %d\n", indexCount, firstIndex, baseVertex, stride, voff, ioff, int(fmt));
		for (UINT k = 0; k < indexCount; ++k) { const UINT idx = fmt == DXGI_FORMAT_R16_UINT ? ((const unsigned short*)(id.data() + ioff))[firstIndex + k] : ((const UINT*)(id.data() + ioff))[firstIndex + k]; const size_t at = voff + size_t(INT(idx) + baseVertex) * stride; if (at + 32 > vd.size()) { fprintf(f, "%u: ausserhalb\n", idx); continue; } const float* v = (const float*)(vd.data() + at); fprintf(f, "%u: p %.4f %.4f %.4f n %.4f %.4f %.4f uv %.5f %.5f\n", idx, v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7]); }
		fclose(f); } }
	if (vb) vb->Release(); if (ib) ib->Release();
}
static void probeAfterDraw(ID3D11Device* dev, ID3D11DeviceContext* c, const char* kind, UINT count)
{
	if (g_probeX < 0) { const char* e = getenv("ZH_PIXEL_PROBE"); if (!e) { g_probeX = -2; return; } char f[260] = {}; sscanf(e, "%d,%d,%259s", &g_probeX, &g_probeY, f); g_probeFile = f; }
	if (g_probeX < 0) return;
	++g_probeDraw;
	ID3D11RenderTargetView* rtv = nullptr; ID3D11DepthStencilView* dsv = nullptr; c->OMGetRenderTargets(1, &rtv, &dsv);
	if (!rtv) { if (dsv) dsv->Release(); return; }
	ID3D11Resource* res = nullptr; rtv->GetResource(&res); ID3D11Texture2D* tex = nullptr; res->QueryInterface(__uuidof(ID3D11Texture2D), (void**)&tex);
	D3D11_TEXTURE2D_DESC td = {}; tex->GetDesc(&td);
	uint32_t px = 0; bool ok = false;
	ID3D11Texture2D* resolved = nullptr;
	if (td.SampleDesc.Count > 1) { D3D11_TEXTURE2D_DESC rd = td; rd.SampleDesc.Count = 1; rd.SampleDesc.Quality = 0; rd.BindFlags = 0; rd.MiscFlags = 0; rd.MipLevels = 1; rd.ArraySize = 1; const DXGI_FORMAT f = td.Format == DXGI_FORMAT_B8G8R8A8_TYPELESS ? DXGI_FORMAT_B8G8R8A8_UNORM : td.Format; rd.Format = f; if (SUCCEEDED(dev->CreateTexture2D(&rd, nullptr, &resolved))) { c->ResolveSubresource(resolved, 0, tex, 0, f); tex->Release(); tex = resolved; td.Format = f; td.SampleDesc.Count = 1; td.SampleDesc.Quality = 0; td.MipLevels = 1; td.ArraySize = 1; } }
	if (UINT(g_probeX) < td.Width && UINT(g_probeY) < td.Height && td.SampleDesc.Count == 1)
	{
		D3D11_TEXTURE2D_DESC sd = td; sd.Width = sd.Height = 1; sd.MipLevels = 1; sd.ArraySize = 1; sd.Usage = D3D11_USAGE_STAGING; sd.BindFlags = 0; sd.CPUAccessFlags = D3D11_CPU_ACCESS_READ; sd.MiscFlags = 0;
		ID3D11Texture2D* st = nullptr; if (SUCCEEDED(dev->CreateTexture2D(&sd, nullptr, &st))) { D3D11_BOX box = { UINT(g_probeX), UINT(g_probeY), 0, UINT(g_probeX) + 1, UINT(g_probeY) + 1, 1 }; c->CopySubresourceRegion(st, 0, 0, 0, 0, tex, 0, &box); D3D11_MAPPED_SUBRESOURCE m; if (SUCCEEDED(c->Map(st, 0, D3D11_MAP_READ, 0, &m))) { px = *(const uint32_t*)m.pData; ok = true; c->Unmap(st, 0); } st->Release(); }
	}
	if (ok && px != g_probeLast)
	{
		ID3D11PixelShader* ps = nullptr; c->PSGetShader(&ps, nullptr, nullptr); ID3D11VertexShader* vs = nullptr; c->VSGetShader(&vs, nullptr, nullptr);
		ID3D11ShaderResourceView* srv = nullptr; c->PSGetShaderResources(0, 1, &srv); D3D11_SHADER_RESOURCE_VIEW_DESC svd = {}; UINT tw = 0, th = 0; if (srv) { srv->GetDesc(&svd); ID3D11Resource* r2 = nullptr; srv->GetResource(&r2); ID3D11Texture2D* t2 = nullptr; if (r2 && SUCCEEDED(r2->QueryInterface(__uuidof(ID3D11Texture2D), (void**)&t2))) { D3D11_TEXTURE2D_DESC d2; t2->GetDesc(&d2); tw = d2.Width; th = d2.Height; t2->Release(); } if (r2) r2->Release(); }
		ID3D11BlendState* bs = nullptr; float bf[4]; UINT sm; c->OMGetBlendState(&bs, bf, &sm); D3D11_BLEND_DESC bd = {}; if (bs) bs->GetDesc(&bd);
		ID3D11DepthStencilState* ds = nullptr; UINT sr = 0; c->OMGetDepthStencilState(&ds, &sr); D3D11_DEPTH_STENCIL_DESC dd = {}; if (ds) ds->GetDesc(&dd);
		char line[512]; snprintf(line, sizeof(line), "draw %5d %-8s n=%6u rt=%ux%u pixel %08X <- %08X ps=%s vs=%s tex0=%ux%u fmt%d blend=%d src%d dst%d mask%X depth=%d func%d write%d stencil=%d func%d pass%d ref%u\n",
			g_probeDraw, kind, count, td.Width, td.Height, px, g_probeLast, probeName(ps).c_str(), probeName(vs).c_str(), tw, th, int(svd.Format),
			bd.RenderTarget[0].BlendEnable, bd.RenderTarget[0].SrcBlend, bd.RenderTarget[0].DestBlend, bd.RenderTarget[0].RenderTargetWriteMask,
			dd.DepthEnable, dd.DepthFunc, dd.DepthWriteMask, dd.StencilEnable, dd.FrontFace.StencilFunc, dd.FrontFace.StencilPassOp, sr);
		g_probeFrame += line;
		if (const char* td2 = getenv("ZH_PIXEL_PROBE_TEXDUMP")) { static int dumped = 0; if (srv && tw == 128 && dumped++ < 4) { ID3D11Resource* r3 = nullptr; srv->GetResource(&r3); ID3D11Texture2D* t3 = nullptr; r3->QueryInterface(__uuidof(ID3D11Texture2D), (void**)&t3); D3D11_TEXTURE2D_DESC d3; t3->GetDesc(&d3);
			D3D11_TEXTURE2D_DESC sd3 = d3; sd3.Usage = D3D11_USAGE_STAGING; sd3.BindFlags = 0; sd3.CPUAccessFlags = D3D11_CPU_ACCESS_READ; sd3.MiscFlags = 0; ID3D11Texture2D* st3 = nullptr;
			if (SUCCEEDED(dev->CreateTexture2D(&sd3, nullptr, &st3))) { c->CopyResource(st3, t3); char fn[300]; snprintf(fn, sizeof(fn), "%s-%d.bin", td2, dumped); if (FILE* df = fopen(fn, "wb")) { for (UINT lv = 0; lv < d3.MipLevels; ++lv) { D3D11_MAPPED_SUBRESOURCE m3; if (SUCCEEDED(c->Map(st3, lv, D3D11_MAP_READ, 0, &m3))) { UINT w3 = std::max(1u, d3.Width >> lv), h3 = std::max(1u, d3.Height >> lv); UINT rows = (h3 + 3) / 4, pitch = ((w3 + 3) / 4) * 16; for (UINT r = 0; r < rows; ++r) fwrite((const char*)m3.pData + r * m3.RowPitch, 1, pitch, df); c->Unmap(st3, lv); } } fclose(df); } st3->Release(); }
			t3->Release(); r3->Release(); } }
		{ ID3D11SamplerState* ss = nullptr; c->PSGetSamplers(0, 1, &ss); D3D11_SAMPLER_DESC sdd = {}; if (ss) { ss->GetDesc(&sdd); ss->Release(); }
		  UINT levels = 0; if (srv) { D3D11_SHADER_RESOURCE_VIEW_DESC v2; srv->GetDesc(&v2); levels = v2.Texture2D.MipLevels; }
		  char l2[300]; snprintf(l2, sizeof(l2), "      sampler0 filter %X lodbias %g minlod %g maxlod %g aniso %u addr %d %d | srv levels %u\n", sdd.Filter, sdd.MipLODBias, sdd.MinLOD, sdd.MaxLOD, sdd.MaxAnisotropy, sdd.AddressU, sdd.AddressV, levels); g_probeFrame += l2; }
		{ ID3D11RasterizerState* rs = nullptr; c->RSGetState(&rs); if (rs) { D3D11_RASTERIZER_DESC rd; rs->GetDesc(&rd); char l4[200]; snprintf(l4, sizeof(l4), "      raster cull %d fill %d ccw %d depthbias %d slope %g clip %d\n", int(rd.CullMode), int(rd.FillMode), int(rd.FrontCounterClockwise), rd.DepthBias, rd.SlopeScaledDepthBias, int(rd.DepthClipEnable)); g_probeFrame += l4; rs->Release(); } else g_probeFrame += "      raster default\n"; }
		{ ID3D11Buffer* cb = nullptr; c->VSGetConstantBuffers(0, 1, &cb);
		  if (cb) { D3D11_BUFFER_DESC bdd; cb->GetDesc(&bdd); D3D11_BUFFER_DESC sb = {}; sb.ByteWidth = bdd.ByteWidth; sb.Usage = D3D11_USAGE_STAGING; sb.CPUAccessFlags = D3D11_CPU_ACCESS_READ; ID3D11Buffer* st = nullptr;
		    if (SUCCEEDED(dev->CreateBuffer(&sb, nullptr, &st))) { c->CopyResource(st, cb); D3D11_MAPPED_SUBRESOURCE m; if (SUCCEEDED(c->Map(st, 0, D3D11_MAP_READ, 0, &m))) { const float* f = (const float*)m.pData; const int* in = (const int*)m.pData;
		      char l3[1200]; snprintf(l3, sizeof(l3), "      vs cb: mapping0 [%g %g %g %g | %g %g %g %g | %g %g %g %g | %g %g %g %g] mappingInput %d %d %d %d projected %d %d lighting %d %d %d %d colorSources %d %d %d vertexColors %d %d fog %g %g sceneAmbient %g %g %g matAmb %g %g %g matDiff %g %g %g %g matEmis %g %g %g\n",
		        f[48], f[49], f[50], f[51], f[52], f[53], f[54], f[55], f[56], f[57], f[58], f[59], f[60], f[61], f[62], f[63], in[80], in[81], in[82], in[83], in[84], in[85], in[88], in[89], in[90], in[91], in[92], in[93], in[94], in[96], in[97], f[100], f[101], f[104], f[105], f[106], f[108], f[109], f[110], f[112], f[113], f[114], f[115], f[120], f[121], f[122]);
		      g_probeFrame += l3; snprintf(l3, sizeof(l3), "      wvp (cb, Zeilen) %.4f %.4f %.4f %.4f | %.4f %.4f %.4f %.4f | %.4f %.4f %.4f %.4f | %.4f %.4f %.4f %.4f\n", f[16], f[17], f[18], f[19], f[20], f[21], f[22], f[23], f[24], f[25], f[26], f[27], f[28], f[29], f[30], f[31]); g_probeFrame += l3; for (int li = 0; li < in[89] && li < 4; ++li) { const float* L = f + 124 + li * 28; snprintf(l3, sizeof(l3), "      cb light %d kind %g d %.3f %.3f %.3f a %.3f %.3f %.3f dir %.3f %.3f %.3f\n", li, L[0], L[4], L[5], L[6], L[12], L[13], L[14], L[20], L[21], L[22]); g_probeFrame += l3; } c->Unmap(st, 0); } st->Release(); } cb->Release(); } }
		for (IUnknown* u : { (IUnknown*)ps, (IUnknown*)vs, (IUnknown*)srv, (IUnknown*)bs, (IUnknown*)ds }) if (u) u->Release();
	}
	if (ok) g_probeLast = px;
	tex->Release(); res->Release(); rtv->Release(); if (dsv) dsv->Release();
}
// ZH-TEST pixel probe end
'''
edits = [
 ('void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)\n{\n	m_context->Draw(vertexCount, firstVertex);\n',
  'void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)\n{\n	m_context->Draw(vertexCount, firstVertex);\n	probeAfterDraw(m_device.get(), m_context.get(), "draw", vertexCount); // ZH-TEST\n'),
 ('	m_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);\n',
  '	m_context->DrawInstanced(vertexCountPerInstance, instanceCount, firstVertex, firstInstance);\n	probeAfterDraw(m_device.get(), m_context.get(), "instanced", instanceCount); // ZH-TEST\n'),
 ('	m_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n',
  '	m_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n	probeGeometry(m_device.get(), m_context.get(), indexCount, firstIndex, baseVertex); probeAfterDraw(m_device.get(), m_context.get(), "indexed", indexCount); // ZH-TEST\n'),
 ('void D3D11Device::present()\n{\n', 'void D3D11Device::present()\n{\n	g_probeFrame.clear(); g_probeDraw = 0; // ZH-TEST\n'),
 ('bool D3D11Device::readTexture(const Texture* texture, uint32_t mipLevel, std::vector<uint8_t>& data)\n{\n',
  'bool D3D11Device::readTexture(const Texture* texture, uint32_t mipLevel, std::vector<uint8_t>& data)\n{\n	if (g_probeX >= 0) if (FILE* zf = fopen(g_probeFile.c_str(), "a")) { fprintf(zf, "=== capture, %d draws\\n%s", g_probeDraw, g_probeFrame.c_str()); fclose(zf); } // ZH-TEST\n'),
 ('bool D3D11Device::resize(uint32_t width, uint32_t height, bool fullscreen)\n', HELPER + 'bool D3D11Device::resize(uint32_t width, uint32_t height, bool fullscreen)\n'),
]
for a, b in edits:
    x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
    assert s.count(x) == 1, x[:70]; s = s.replace(x, y)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('pixel-verlauf', sys.argv[2])
