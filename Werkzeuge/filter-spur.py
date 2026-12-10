"""TEST ONLY, nie einchecken (6g8): wer hat den Filter der Stufe 0 zuletzt gesetzt?
- texture.cpp, TextureClass::Apply(0): merkt sich Texturname und Filterarten in ZhStage0Tag.
- DX8Effects.cpp: jede Zeile, die D3DTSS_MINFILTER der Stufe 0 setzt, merkt sich die Funktion.
- D3D11Backend.cpp: Set_Stage_Filter(0, ...) merkt sich die aufrufende Funktion (__builtin_FUNCTION).
- Beide Backends schreiben in Draw_Motion_Blur vor dem Grundbild den Filter der Stufe 0 (DX8: aus dem Geraet)
  und ZhStage0Tag nach $ZH_FSPUR (die ersten 40 Aufrufe).
Aufruf: python filter-spur.py <engine>"""
import re, sys
root = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/'


def edit(rel, fn):
    p = root + rel
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    s = fn(s)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))


def tex(s):
    a = '\tRenderer::Apply_Texture_Filter(stage, Filter);\n'
    assert s.count(a) == 1
    b = ('\tif (stage == 0) snprintf(ZhStage0Tag, sizeof(ZhStage0Tag), "TextureClass::Apply %s min=%d mag=%d mip=%d", '
         'Get_Full_Path().str(), (int)Filter.Get_Min_Filter(), (int)Filter.Get_Mag_Filter(), (int)Filter.Get_Mip_Mapping()); // ZH-TEST\n')
    s = s.replace(a, b + a)
    i = s.index('void TextureClass::Apply(unsigned int stage)')
    return s[:i] + 'char ZhStage0Tag[300] = "start"; // ZH-TEST\n' + s[i:]


edit('texture.cpp', tex)

log = r'''	{ // ZH-TEST filter-spur
		static int zn = 0;
		const char* zp = getenv("ZH_FSPUR");
		if (zp && zn < 40)
			if (FILE* zf = fopen(zp, zn++ ? "a" : "w"))
			{
				ZH_DEV
				fprintf(zf, "%d %s | %s\n", zn, zdev, ZhStage0Tag);
				fclose(zf);
			}
	}
'''


def dx8(s):
    s = s.replace('namespace {', 'extern char ZhStage0Tag[300]; // ZH-TEST\nnamespace {', 1) if 'namespace {' in s else s
    if 'extern char ZhStage0Tag' not in s:
        i = s.index('\n', s.index('#include "WWMath/matrix4.h"'))
        s = s[:i + 1] + '#include <cstdio>\nextern char ZhStage0Tag[300]; // ZH-TEST\n' + s[i + 1:]
    # every write of stage 0's MINFILTER remembers its function
    out = []; func = '?'
    for line in s.split('\n'):
        m = re.match(r'^(?:void|bool|static void|int|unsigned)\s+[\w:]*?(\w+)\(', line)
        if m: func = m.group(1)
        out.append(line)
        if 'Set_DX8_Texture_Stage_State(0, D3DTSS_MINFILTER' in line:
            ind = line[:len(line) - len(line.lstrip())]
            out.append(ind + 'snprintf(ZhStage0Tag, sizeof(ZhStage0Tag), "DX8Effects %s", "' + func + '"); // ZH-TEST')
    s = '\n'.join(out)
    a = '\tRenderer::Bind_Texture(0, filter.copy);\n\tDX8Wrapper::Set_DX8_Render_State(D3DRS_SRCBLEND, D3DBLEND_SRCALPHA);'
    assert s.count(a) == 1
    dev = ('char zdev[80]; DWORD a = 0, b = 0, c = 0; IDirect3DDevice8* zd = DX8Wrapper::_Get_D3D_Device8(); '
           'zd->GetTextureStageState(0, D3DTSS_MINFILTER, &a); zd->GetTextureStageState(0, D3DTSS_MAGFILTER, &b); '
           'zd->GetTextureStageState(0, D3DTSS_MIPFILTER, &c); snprintf(zdev, sizeof(zdev), "dev min=%lu mag=%lu mip=%lu", a, b, c);')
    return s.replace(a, log.replace('ZH_DEV', dev) + a)


edit('Backend/DX8Effects.cpp', dx8)


def dx11(s):
    a = 'static void Set_Stage_Filter(unsigned stage, TexFilter min, TexFilter mag)\n{\n'
    assert s.count(a) == 1
    s = s.replace(a, 'extern char ZhStage0Tag[300]; // ZH-TEST\nstatic void Set_Stage_Filter(unsigned stage, TexFilter min, TexFilter mag, const char* zfn = __builtin_FUNCTION())\n{\n'
                  '    if (stage == 0) snprintf(ZhStage0Tag, sizeof(ZhStage0Tag), "Set_Stage_Filter from %s", zfn); // ZH-TEST\n')
    a = '    Renderer::Bind_Texture(0, filter.copy);\n    DrawDevice.srcBlend = rhi::BlendFactor::SrcAlpha;'
    assert s.count(a) == 1
    dev = ('char zdev[80]; snprintf(zdev, sizeof(zdev), "dev min=%d mag=%d mip=%d", (int)DrawDevice.stages[0].minFilter, '
           '(int)DrawDevice.stages[0].magFilter, (int)DrawDevice.stages[0].mipFilter);')
    return s.replace(a, log.replace('\t', '    ').replace('ZH_DEV', dev) + a)


edit('Backend/D3D11Backend.cpp', dx11)
print('filter-spur eingespielt')
