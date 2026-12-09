# TEST ONLY (Weg 6g1): with ZH_TEST_DUMP_MIPS=<folder> both exe write every level of a texture
# after Renderer::Generate_Mip_Levels as raw rows (mipNNNN_f<format>_<w>x<h>_l<level>.bin), so the
# texture contents of DX8 and DX11 can be compared byte for byte (16- and 32-bit formats).
# Usage: python mip_dump_test.py <engine>; afterwards git checkout of the two backend files.
# In 6g1: all levels of the terrain atlas byte-equal.
import sys
root = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/'
def ed(p, o, n):
    s = open(p, 'rb').read().decode('utf-8')
    nl = '\r\n' if '\r\n' in s else '\n'
    o = o.replace('\n', nl); n = n.replace('\n', nl)
    assert s.count(o) == 1, (p, o)
    open(p, 'wb').write(s.replace(o, n).encode('utf-8'))
ed(root + 'DX8Backend.cpp',
"""	DX8_ErrorCode(D3DXFilterTexture(DX8_Texture(texture), nullptr, 0, D3DX_FILTER_BOX));
""",
"""	DX8_ErrorCode(D3DXFilterTexture(DX8_Texture(texture), nullptr, 0, D3DX_FILTER_BOX));
	static int dump_counter = 0;
	if (const char * dir = getenv("ZH_TEST_DUMP_MIPS"))
	{
		IDirect3DTexture8 * t = static_cast<IDirect3DTexture8*>(DX8_Texture(texture));
		for (UINT l = 0; l < t->GetLevelCount(); ++l)
		{
			D3DSURFACE_DESC d; t->GetLevelDesc(l, &d);
			const unsigned bpp = (d.Format == D3DFMT_A8R8G8B8 || d.Format == D3DFMT_X8R8G8B8) ? 4 :
				(d.Format == D3DFMT_A1R5G5B5 || d.Format == D3DFMT_X1R5G5B5 || d.Format == D3DFMT_R5G6B5 || d.Format == D3DFMT_A4R4G4B4) ? 2 : 0;
			if (bpp == 0) break;
			D3DLOCKED_RECT r;
			if (FAILED(t->LockRect(l, &r, nullptr, D3DLOCK_READONLY))) break;
			char name[600]; sprintf(name, "%s/mip%04d_f%d_%ux%u_l%u.bin", dir, dump_counter, int(d.Format), d.Width, d.Height, l);
			if (FILE * f = fopen(name, "wb")) { for (UINT y = 0; y < d.Height; ++y) fwrite((char*)r.pBits + y * r.Pitch, 1, d.Width * bpp, f); fclose(f); }
			t->UnlockRect(l);
		}
		++dump_counter;
	}
""")
ed(root + 'D3D11Backend.cpp',
"""        Backend_Log("Generate_Mip_Levels failed");
    }
""",
"""        Backend_Log("Generate_Mip_Levels failed");
    }
    static int dump_counter = 0;
    if (const char * dir = getenv("ZH_TEST_DUMP_MIPS"))
    {
        for (uint32_t l = 0; l < t->levelCount(); ++l)
        {
            const uint32_t fmt = t->format();
            const unsigned bpp = (fmt == 21 || fmt == 22) ? 4 : (fmt == 25 || fmt == 24 || fmt == 23 || fmt == 26) ? 2 : 0;
            if (bpp == 0) break;
            const render::LevelLock r = t->lock(0, l, nullptr, 0x10);
            if (!r.bits) break;
            char name[600]; sprintf(name, "%s/mip%04d_f%u_%ux%u_l%u.bin", dir, dump_counter, fmt, t->levelWidth(l), t->levelHeight(l), l);
            if (FILE * f = fopen(name, "wb")) { for (uint32_t y = 0; y < t->levelHeight(l); ++y) fwrite((const char*)r.bits + y * r.pitch, 1, t->levelWidth(l) * bpp, f); fclose(f); }
            t->unlock(0, l);
        }
        ++dump_counter;
    }
""")
print('ok')
