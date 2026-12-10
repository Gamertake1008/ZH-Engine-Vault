"""TEST ONLY (Schritt 7): Pixel-Verlauf der DX8-exe, Gegenstueck zu pixel-verlauf-test.py. Mit ZH_PIXEL_PROBE=x,y,<datei>
liest der DX8-Kern nach jeder Zeichnung den Pixel (x,y) des Renderziels zurueck (CopyRects wie die Bildaufnahme) und
schreibt die Zeichnungen, die ihn aendern (Nummer im Bild, Art, Anzahl, FVF, Textur 0, Mischung, Tiefe, Stencil,
Alpha-Test, Farbmaske), bei jedem Holen des Backbuffers (Renderer::Get_Back_Buffer, die Bildaufnahme) in die Datei. Nie einchecken.
  python pixel-verlauf-dx8-test.py <engine> apply|revert"""
import sys
root = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/'
HELPER = r'''// ZH-TEST pixel probe begin
#include <string>
#include <cstdio>
static std::string g_probeFrame; static int g_probeDraw = 0; static DWORD g_probeLast = 0xFFFFFFFFu; static int g_probeX = -1, g_probeY = -1; static std::string g_probeFile;
static std::string g_probeGeo;
void Probe_Frame_End() { g_probeFrame.clear(); g_probeGeo.clear(); g_probeDraw = 0; }
void Probe_Write_Frame() { if (g_probeX >= 0) if (FILE* zf = fopen(g_probeFile.c_str(), "a")) { fprintf(zf, "=== capture, %d draws\n%s", g_probeDraw, g_probeFrame.c_str()); fclose(zf); } if (const char* gd = getenv("ZH_PIXEL_PROBE_GEO")) if (FILE* gf = fopen(gd, "a")) { fputs(g_probeGeo.c_str(), gf); fclose(gf); } }
static unsigned g_probeStart = 0, g_probeMinVtx = 0; // set before each DrawIndexedPrimitive
static void Probe_Geometry(unsigned polys)
{
	const char* dump = getenv("ZH_PIXEL_PROBE_GEO"); if (!dump || polys != 24) return;
	IDirect3DDevice8* dev = DX8Wrapper::_Get_D3D_Device8(); IDirect3DBaseTexture8* bt = nullptr; dev->GetTexture(0, &bt); if (!bt) return;
	IDirect3DTexture8* t = nullptr; UINT tw = 0; if (bt->QueryInterface(IID_IDirect3DTexture8, (void**)&t) == S_OK) { D3DSURFACE_DESC d; t->GetLevelDesc(0, &d); tw = d.Width; t->Release(); } bt->Release(); if (tw != 128) return;
	IDirect3DVertexBuffer8* vb = nullptr; UINT stride = 0; dev->GetStreamSource(0, &vb, &stride); IDirect3DIndexBuffer8* ib = nullptr; UINT base = 0; dev->GetIndices(&ib, &base);
	if (vb && ib) { BYTE* vp = nullptr; BYTE* ip = nullptr; if (vb->Lock(0, 0, &vp, D3DLOCK_READONLY) == S_OK && ib->Lock(0, 0, &ip, D3DLOCK_READONLY) == S_OK) { { char gl[200]; snprintf(gl, sizeof(gl), "=== DX8 draw %d polys %u start %u base %u stride %u\n", g_probeDraw + 1, polys, g_probeStart, base, stride); g_probeGeo += gl;
		for (unsigned k = 0; k < polys * 3; ++k) { unsigned idx = ((const unsigned short*)ip)[g_probeStart + k]; const float* v = (const float*)(vp + (size_t)(base + idx) * stride); snprintf(gl, sizeof(gl), "%u: p %.4f %.4f %.4f n %.4f %.4f %.4f uv %.5f %.5f\n", idx, v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7]); g_probeGeo += gl; }
		} } if (vp) vb->Unlock(); if (ip) ib->Unlock(); }
	if (vb) vb->Release(); if (ib) ib->Release();
}
void Probe_After_Draw(const char* kind, unsigned count)
{
	if (g_probeX < 0) { const char* e = getenv("ZH_PIXEL_PROBE"); if (!e) { g_probeX = -2; return; } char f[260] = {}; sscanf(e, "%d,%d,%259s", &g_probeX, &g_probeY, f); g_probeFile = f; }
	if (g_probeX < 0) return;
	++g_probeDraw;
	IDirect3DDevice8* dev = DX8Wrapper::_Get_D3D_Device8(); if (!dev) return;
	IDirect3DSurface8* rt = nullptr; dev->GetRenderTarget(&rt); if (!rt) return;
	D3DSURFACE_DESC rd; rt->GetDesc(&rd);
	DWORD px = 0; bool ok = false;
	if (UINT(g_probeX) < rd.Width && UINT(g_probeY) < rd.Height)
	{
		IDirect3DSurface8* tmp = nullptr; RECT r = { g_probeX, g_probeY, g_probeX + 1, g_probeY + 1 }; POINT p = { 0, 0 }; D3DLOCKED_RECT lr;
		if (dev->CreateImageSurface(1, 1, rd.Format, &tmp) == S_OK && dev->CopyRects(rt, &r, 1, tmp, &p) == S_OK && tmp->LockRect(&lr, nullptr, D3DLOCK_READONLY) == S_OK) { px = *(const DWORD*)lr.pBits; ok = true; tmp->UnlockRect(); }
		if (tmp) tmp->Release();
	}
	if (ok && (px & 0xFFFFFF) != (g_probeLast & 0xFFFFFF))
	{
		IDirect3DBaseTexture8* bt = nullptr; dev->GetTexture(0, &bt); UINT tw = 0, th = 0; int tf = 0;
		if (bt) { IDirect3DTexture8* t = nullptr; if (bt->QueryInterface(IID_IDirect3DTexture8, (void**)&t) == S_OK) { D3DSURFACE_DESC d; t->GetLevelDesc(0, &d); tw = d.Width; th = d.Height; tf = d.Format;
			if (const char* dump = getenv("ZH_PIXEL_PROBE_TEXDUMP")) { static int dumped = 0; if (tw == 128 && th == 128 && dumped++ < 4) { char fn[300]; snprintf(fn, sizeof(fn), "%s-%d.bin", dump, dumped); if (FILE* df = fopen(fn, "wb")) { for (UINT lv = 0; lv < t->GetLevelCount(); ++lv) { D3DLOCKED_RECT lr; D3DSURFACE_DESC ld; t->GetLevelDesc(lv, &ld); if (t->LockRect(lv, &lr, nullptr, D3DLOCK_READONLY) == S_OK) { UINT rows = (ld.Height + 3) / 4; UINT pitch = ((ld.Width + 3) / 4) * 16; for (UINT r = 0; r < rows; ++r) fwrite((const char*)lr.pBits + r * lr.Pitch, 1, pitch, df); t->UnlockRect(lv); } } fclose(df); } } }
			t->Release(); } bt->Release(); }
		DWORD v[12] = {}; const D3DRENDERSTATETYPE s[12] = { D3DRS_ALPHABLENDENABLE, D3DRS_SRCBLEND, D3DRS_DESTBLEND, D3DRS_COLORWRITEENABLE, D3DRS_ZENABLE, D3DRS_ZFUNC, D3DRS_ZWRITEENABLE, D3DRS_STENCILENABLE, D3DRS_STENCILFUNC, D3DRS_STENCILREF, D3DRS_ALPHATESTENABLE, D3DRS_ALPHAREF };
		for (int i = 0; i < 12; ++i) dev->GetRenderState(s[i], &v[i]);
		DWORD vs = 0; dev->GetVertexShader(&vs);
		char line[512]; snprintf(line, sizeof(line), "draw %5d %-8s n=%6u rt=%ux%u pixel %08X <- %08X fvf=%X tex0=%ux%u fmt%d blend=%lu src%lu dst%lu mask%lX z=%lu func%lu write%lu stencil=%lu func%lu ref%lu atest=%lu ref%lu\n",
			g_probeDraw, kind, count, rd.Width, rd.Height, px, g_probeLast, vs, tw, th, tf, v[0], v[1], v[2], v[3], v[4], v[5], v[6], v[7], v[8], v[9], v[10], v[11]);
		g_probeFrame += line;
		{
			DWORD l[9] = {}; const D3DRENDERSTATETYPE ls[9] = { D3DRS_LIGHTING, D3DRS_AMBIENT, D3DRS_COLORVERTEX, D3DRS_DIFFUSEMATERIALSOURCE, D3DRS_AMBIENTMATERIALSOURCE, D3DRS_EMISSIVEMATERIALSOURCE, D3DRS_NORMALIZENORMALS, D3DRS_SPECULARENABLE, D3DRS_TEXTUREFACTOR };
			for (int i = 0; i < 9; ++i) dev->GetRenderState(ls[i], &l[i]);
			DWORD t[6] = {}; dev->GetTextureStageState(0, D3DTSS_COLOROP, &t[0]); dev->GetTextureStageState(0, D3DTSS_COLORARG1, &t[1]); dev->GetTextureStageState(0, D3DTSS_COLORARG2, &t[2]); dev->GetTextureStageState(1, D3DTSS_COLOROP, &t[3]); dev->GetTextureStageState(0, D3DTSS_ALPHAOP, &t[4]); dev->GetTextureStageState(0, D3DTSS_TEXCOORDINDEX, &t[5]);
			D3DMATERIAL8 m = {}; dev->GetMaterial(&m);
			char l2[900]; int n = snprintf(l2, sizeof(l2), "      lighting=%lu ambient=%08lX colorvertex=%lu src d%lu a%lu e%lu normalize=%lu spec=%lu tfactor=%08lX | tss0 op%lu a1 %lX a2 %lX tss1 op%lu aop0 %lu tci0 %lX | mat d %.3f %.3f %.3f a %.3f %.3f %.3f e %.3f %.3f %.3f\n",
				l[0], l[1], l[2], l[3], l[4], l[5], l[6], l[7], l[8], t[0], t[1], t[2], t[3], t[4], t[5], m.Diffuse.r, m.Diffuse.g, m.Diffuse.b, m.Ambient.r, m.Ambient.g, m.Ambient.b, m.Emissive.r, m.Emissive.g, m.Emissive.b);
			g_probeFrame.append(l2, n);
			{ DWORD q[9] = {}; const D3DTEXTURESTAGESTATETYPE qs[9] = { D3DTSS_MINFILTER, D3DTSS_MAGFILTER, D3DTSS_MIPFILTER, D3DTSS_MAXMIPLEVEL, D3DTSS_MIPMAPLODBIAS, D3DTSS_MAXANISOTROPY, D3DTSS_ADDRESSU, D3DTSS_ADDRESSV, D3DTSS_TEXTURETRANSFORMFLAGS };
			  for (int i = 0; i < 9; ++i) dev->GetTextureStageState(0, qs[i], &q[i]);
			  n = snprintf(l2, sizeof(l2), "      sampler0 min%lu mag%lu mip%lu maxmip%lu lodbias %g aniso%lu addr %lu %lu ttf%lu levels %lu\n", q[0], q[1], q[2], q[3], *(float*)&q[4], q[5], q[6], q[7], q[8], bt ? 0ul : 0ul); g_probeFrame.append(l2, n); }
			{ DWORD fg[7] = {}; const D3DRENDERSTATETYPE fs[7] = { D3DRS_FOGENABLE, D3DRS_FOGCOLOR, D3DRS_FOGVERTEXMODE, D3DRS_FOGTABLEMODE, D3DRS_FOGSTART, D3DRS_FOGEND, D3DRS_RANGEFOGENABLE };
			  for (int i = 0; i < 7; ++i) dev->GetRenderState(fs[i], &fg[i]);
			  n = snprintf(l2, sizeof(l2), "      fog enable %lu color %08lX vertexmode %lu tablemode %lu start %g end %g range %lu\n", fg[0], fg[1], fg[2], fg[3], *(float*)&fg[4], *(float*)&fg[5], fg[6]); g_probeFrame.append(l2, n); }
			{ D3DMATRIX w, v, pr; dev->GetTransform(D3DTS_WORLD, &w); dev->GetTransform(D3DTS_VIEW, &v); dev->GetTransform(D3DTS_PROJECTION, &pr);
			  float wv[4][4] = {}, wvp[4][4] = {}; for (int r = 0; r < 4; ++r) for (int c = 0; c < 4; ++c) for (int k = 0; k < 4; ++k) wv[r][c] += w.m[r][k] * v.m[k][c];
			  for (int r = 0; r < 4; ++r) for (int c = 0; c < 4; ++c) for (int k = 0; k < 4; ++k) wvp[r][c] += wv[r][k] * pr.m[k][c];
			  { DWORD cm = 0, fm = 0, zb = 0, zs = 0; dev->GetRenderState(D3DRS_CULLMODE, &cm); dev->GetRenderState(D3DRS_FILLMODE, &fm); dev->GetRenderState(D3DRS_ZBIAS, &zb); dev->GetRenderState(D3DRS_SHADEMODE, &zs); n = snprintf(l2, sizeof(l2), "      cull %lu fill %lu zbias %lu shade %lu\n", cm, fm, zb, zs); g_probeFrame.append(l2, n); }
			  n = snprintf(l2, sizeof(l2), "      world (Zeilen) %.4f %.4f %.4f | %.4f %.4f %.4f | %.4f %.4f %.4f | %.2f %.2f %.2f\n", w.m[0][0], w.m[0][1], w.m[0][2], w.m[1][0], w.m[1][1], w.m[1][2], w.m[2][0], w.m[2][1], w.m[2][2], w.m[3][0], w.m[3][1], w.m[3][2]); g_probeFrame.append(l2, n);
			  n = snprintf(l2, sizeof(l2), "      wvp (Zeilen) %.4f %.4f %.4f %.4f | %.4f %.4f %.4f %.4f | %.4f %.4f %.4f %.4f | %.4f %.4f %.4f %.4f\n", wvp[0][0], wvp[0][1], wvp[0][2], wvp[0][3], wvp[1][0], wvp[1][1], wvp[1][2], wvp[1][3], wvp[2][0], wvp[2][1], wvp[2][2], wvp[2][3], wvp[3][0], wvp[3][1], wvp[3][2], wvp[3][3]); g_probeFrame.append(l2, n); }
			{ RenderStateStruct rs; DX8Wrapper::Get_Render_State(rs); n = snprintf(l2, sizeof(l2), "      texture0 %s texture1 %s\n", rs.Textures[0] ? rs.Textures[0]->Get_Full_Path().str() : "-", rs.Textures[1] ? rs.Textures[1]->Get_Full_Path().str() : "-"); g_probeFrame.append(l2, n); }
			for (DWORD i = 0; i < 4; ++i) { BOOL on = FALSE; if (dev->GetLightEnable(i, &on) != S_OK || !on) continue; D3DLIGHT8 L = {}; dev->GetLight(i, &L);
				n = snprintf(l2, sizeof(l2), "      light %lu type %d d %.3f %.3f %.3f a %.3f %.3f %.3f dir %.3f %.3f %.3f pos %.1f %.1f %.1f range %.1f att %.3f %.3f %.3f\n", i, int(L.Type), L.Diffuse.r, L.Diffuse.g, L.Diffuse.b, L.Ambient.r, L.Ambient.g, L.Ambient.b, L.Direction.x, L.Direction.y, L.Direction.z, L.Position.x, L.Position.y, L.Position.z, L.Range, L.Attenuation0, L.Attenuation1, L.Attenuation2);
				g_probeFrame.append(l2, n); }
		}
	}
	if (ok) g_probeLast = px;
	rt->Release();
}
// ZH-TEST pixel probe end
'''
DECL = 'void Probe_After_Draw(const char* kind, unsigned count); // ZH-TEST\n'
files = {
 'dx8wrapper.cpp': [
  ('void DX8Wrapper::Begin_Scene()\n', HELPER + 'void DX8Wrapper::Begin_Scene()\n'),
  ('	DX8CALL(DrawIndexedPrimitive(\n		D3DPT_TRIANGLELIST,\n		0,		// start vertex\n		vertex_count,\n		dyn_ib_access.IndexBufferOffset,\n		polygon_count));\n',
   '	DX8CALL(DrawIndexedPrimitive(\n		D3DPT_TRIANGLELIST,\n		0,		// start vertex\n		vertex_count,\n		dyn_ib_access.IndexBufferOffset,\n		polygon_count));\n	Probe_After_Draw("sorted", polygon_count); // ZH-TEST\n'),
  ('					start_index+render_state.iba_offset,\n					polygon_count));\n',
   '					start_index+render_state.iba_offset,\n					polygon_count));\n				g_probeStart = start_index+render_state.iba_offset; Probe_Geometry(polygon_count); Probe_After_Draw("indexed", polygon_count); // ZH-TEST\n'),
  ('			hr=_Get_D3D_Device8()->Present(nullptr, nullptr, nullptr, nullptr);\n',
   '			hr=_Get_D3D_Device8()->Present(nullptr, nullptr, nullptr, nullptr);\n			{ void Probe_Frame_End(); Probe_Frame_End(); } // ZH-TEST\n'),
 ],
 'Backend/DX8Backend.cpp': [
  ('    device->DrawPrimitiveUP(D3DTypes[type], primitive_count, vertices, stride);\n',
   '    device->DrawPrimitiveUP(D3DTypes[type], primitive_count, vertices, stride);\n    { ' + DECL.strip().replace(' // ZH-TEST','') + ' Probe_After_Draw("up", primitive_count); } // ZH-TEST\n'),
  ('    DX8Wrapper::_Get_D3D_Device8()->DrawPrimitive(D3DPT_POINTLIST, start_vertex, count);\n',
   '    DX8Wrapper::_Get_D3D_Device8()->DrawPrimitive(D3DPT_POINTLIST, start_vertex, count);\n    { ' + DECL.strip().replace(' // ZH-TEST','') + ' Probe_After_Draw("points", count); } // ZH-TEST\n'),
  ('SurfaceClass * Renderer::Get_Back_Buffer()\n{\n',
   'SurfaceClass * Renderer::Get_Back_Buffer()\n{\n    { void Probe_Write_Frame(); Probe_Write_Frame(); } // ZH-TEST\n'),
 ],
 'Backend/DX8Effects.cpp': [
  ('	device->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, vtx, sizeof(QuadVertex));\n',
   '	device->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, vtx, sizeof(QuadVertex));\n	{ ' + DECL.strip().replace(' // ZH-TEST','') + ' Probe_After_Draw("quad", 2); } // ZH-TEST\n'),
 ],
}
for f, edits in files.items():
    p = root + f; raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in edits:
        x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
        assert s.count(x) == 1, (f, x[:60]); s = s.replace(x, y)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
print('pixel-verlauf-dx8', sys.argv[2])
