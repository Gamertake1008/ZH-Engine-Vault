"""TEST ONLY, nie einchecken (6g8 Bewegungsunschaerfe): schreibt beim ersten Draw_Motion_Blur mit
Schichten den Zustand der Stufe 0 und die Filterdaten nach $ZH_MBDIAG (DX8: aus dem Geraet gelesen,
DX11: DrawDevice).  Aufruf: python mbdiag.py <engine>"""
import sys
root = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/'


def patch(name, anchor, code):
    p = root + name
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    assert s.count(anchor) == 1, (name, s.count(anchor))
    s = s.replace(anchor, code + anchor)
    if crlf:
        s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))


common = r'''
	{ // ZH-TEST mbdiag
		static bool zhDone = false;
		const char* zhPath = getenv("ZH_MBDIAG");
		if (!zhDone && zhPath && filter.layer_count > 0)
		{
			zhDone = true;
			FILE* zf = fopen(zhPath, "w");
			if (zf)
			{
				fprintf(zf, "additive=%d no_setup=%d layers=%u layer_colour=%08x quad=%d,%d,%d,%d colour=%08x uv=%.9g,%.9g,%.9g,%.9g\n",
					(int)filter.additive, (int)filter.no_setup, filter.layer_count, filter.layer_colour, filter.quad.x, filter.quad.y,
					filter.quad.width, filter.quad.height, filter.quad.colour, filter.quad.uv[0], filter.quad.uv[1], filter.quad.uv[2], filter.quad.uv[3]);
				for (unsigned zi = 0; zi < filter.layer_count; ++zi)
					fprintf(zf, "layer%u uv=%.9g,%.9g,%.9g,%.9g\n", zi, filter.layer_uv[zi][0], filter.layer_uv[zi][1], filter.layer_uv[zi][2], filter.layer_uv[zi][3]);
				if (filter.copy)
				{
					TextureFilterClass& tf = filter.copy->Get_Filter();
					fprintf(zf, "copy %dx%d mips=%u texfilter min=%d mag=%d mip=%d u=%d v=%d\n", filter.copy->Get_Width(), filter.copy->Get_Height(),
						filter.copy->Get_Mip_Level_Count(), (int)tf.Get_Min_Filter(), (int)tf.Get_Mag_Filter(), (int)tf.Get_Mip_Mapping(),
						(int)tf.Get_U_Addr_Mode(), (int)tf.Get_V_Addr_Mode());
				}
				ZH_MBDIAG_BACKEND
				fclose(zf);
			}
		}
	}
'''

dx8 = common.replace('ZH_MBDIAG_BACKEND', r'''{
					IDirect3DDevice8* zd = DX8Wrapper::_Get_D3D_Device8();
					static const D3DTEXTURESTAGESTATETYPE ts[] = { D3DTSS_COLOROP, D3DTSS_COLORARG1, D3DTSS_COLORARG2, D3DTSS_ALPHAOP,
						D3DTSS_ALPHAARG1, D3DTSS_ALPHAARG2, D3DTSS_MINFILTER, D3DTSS_MAGFILTER, D3DTSS_MIPFILTER, D3DTSS_ADDRESSU,
						D3DTSS_ADDRESSV, D3DTSS_TEXCOORDINDEX, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTSS_MIPMAPLODBIAS, D3DTSS_MAXMIPLEVEL };
					static const char* tn[] = { "colorop", "colorarg1", "colorarg2", "alphaop", "alphaarg1", "alphaarg2", "min", "mag", "mip",
						"addru", "addrv", "tci", "ttf", "lodbias", "maxmip" };
					for (int st = 0; st < 2; ++st)
						for (int k = 0; k < 15; ++k) { DWORD v = 0; zd->GetTextureStageState(st, ts[k], &v); fprintf(zf, "stage%d %s=%lu\n", st, tn[k], (unsigned long)v); }
					static const D3DRENDERSTATETYPE rs[] = { D3DRS_ALPHABLENDENABLE, D3DRS_SRCBLEND, D3DRS_DESTBLEND, D3DRS_ALPHATESTENABLE,
						D3DRS_ALPHAREF, D3DRS_ZFUNC, D3DRS_ZWRITEENABLE, D3DRS_SHADEMODE, D3DRS_DITHERENABLE, D3DRS_FOGENABLE, D3DRS_COLORWRITEENABLE };
					static const char* rn[] = { "blend", "src", "dst", "atest", "aref", "zfunc", "zwrite", "shade", "dither", "fog", "cwrite" };
					for (int k = 0; k < 11; ++k) { DWORD v = 0; zd->GetRenderState(rs[k], &v); fprintf(zf, "rs %s=%lu\n", rn[k], (unsigned long)v); }
				}''')

dx11 = common.replace('ZH_MBDIAG_BACKEND', r'''for (int st = 0; st < 2; ++st)
				{
					const DeviceStage& s = DrawDevice.stages[st];
					fprintf(zf, "stage%d tex=%p min=%d mag=%d mip=%d addru=%d addrv=%d aniso=%u\n", st, (void*)s.texture, (int)s.minFilter,
						(int)s.magFilter, (int)s.mipFilter, (int)s.addressU, (int)s.addressV, s.maxAnisotropy);
				}
				fprintf(zf, "rs blend=%d src=%d dst=%d atest=%d aref=%u zfunc=%d zwrite=%d fog=%d cwrite=%d effect=%d detail=%u/%u coloring=%d\n",
					(int)DrawDevice.blendEnable, (int)DrawDevice.srcBlend, (int)DrawDevice.dstBlend, (int)DrawDevice.alphaTest,
					DrawDevice.alphaReference, (int)DrawDevice.depthFunc, (int)DrawDevice.depthWrite, (int)DrawDevice.fogOn,
					(int)DrawDevice.colorWrite, (int)ActiveEffect, DrawDevice.detailColorFunc, DrawDevice.detailAlphaFunc, (int)DrawDevice.coloring);''')

patch('DX8Effects.cpp', '\tRenderer::Bind_Texture(0, nullptr);\n\tRenderer::Invalidate_Cached_Render_States();\n}\n\n// W3DShaderManager::startRenderToTexture', dx8)
patch('D3D11Backend.cpp', '    Renderer::Bind_Texture(0, nullptr);\n    Renderer::Invalidate_Cached_Render_States();\n}\n\n// W3DShaderManager::startRenderToTexture', dx11)
print('mbdiag eingespielt')
