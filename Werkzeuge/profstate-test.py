"""TEST ONLY (6g8): DX8 Copy_Back_Buffer_Scaled schreibt vor dem Zeichnen die ersten 5 Male Geraetezustaende nach ZH_PROFSTATE.
python profstate-test.py <engine>"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/DX8Effects.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
a = '\tdevice->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, vtx, sizeof(QuadVertex));\n'
assert s.count(a) == 1
s = s.replace(a, r'''	if (const char* zp = getenv("ZH_PROFSTATE")) // ZH-TEST
	{
		static int zn = 0;
		if (zn++ < 5)
			if (FILE* zf = fopen(zp, zn > 1 ? "a" : "w"))
			{
				static const D3DRENDERSTATETYPE rs[] = { D3DRS_COLORWRITEENABLE, D3DRS_ALPHABLENDENABLE, D3DRS_SRCBLEND, D3DRS_DESTBLEND, D3DRS_ALPHATESTENABLE,
					D3DRS_ALPHAREF, D3DRS_ALPHAFUNC, D3DRS_ZENABLE, D3DRS_ZFUNC, D3DRS_STENCILENABLE, D3DRS_CULLMODE, D3DRS_FOGENABLE };
				static const char* rn[] = { "cwrite", "blend", "src", "dst", "atest", "aref", "afunc", "zenable", "zfunc", "stencil", "cull", "fog" };
				fprintf(zf, "%d", zn);
				for (int k = 0; k < 12; ++k) { DWORD v = 0; device->GetRenderState(rs[k], &v); fprintf(zf, " %s=%lu", rn[k], (unsigned long)v); }
				DWORD mn = 0, mg = 0, mp = 0; device->GetTextureStageState(0, D3DTSS_MINFILTER, &mn); device->GetTextureStageState(0, D3DTSS_MAGFILTER, &mg); device->GetTextureStageState(0, D3DTSS_MIPFILTER, &mp);
				D3DSURFACE_DESC bd = {}; IDirect3DSurface8* bb = nullptr; device->GetBackBuffer(0, D3DBACKBUFFER_TYPE_MONO, &bb); if (bb) { bb->GetDesc(&bd); bb->Release(); }
				fprintf(zf, " min=%lu mag=%lu mip=%lu backbuffer=%d\n", mn, mg, mp, (int)bd.Format);
				fclose(zf);
			}
	}
''' + a)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('profstate eingespielt')
