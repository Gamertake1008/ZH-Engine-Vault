"""TEST ONLY, nie einchecken (6g8 Bewegungsunschaerfe), in DX8Effects.cpp und D3D11Backend.cpp:
  ZH_MB_LAYERS=n  zeichnet nur die ersten n Schichten (0: nur das Grundbild)
  ZH_MBLOG=datei  schreibt bei jedem Aufruf Quad und UV
  ZH_MB_UV1=1     Grundbild und alle Schichten mit UV 0,0,1,height/720 (Pixel = Texel, Abtastung auf Texelmitten)
Aufruf: python mbtest.py <engine>"""
import sys
root = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/'

pre = r'''	// ZH-TEST mbtest
	RenderMotionBlurDesc zhf = filter;
	if (getenv("ZH_MB_LAYERS")) zhf.layer_count = std::min<unsigned>(zhf.layer_count, (unsigned)atoi(getenv("ZH_MB_LAYERS")));
	if (getenv("ZH_MB_UV1"))
	{
		const float zuv[4] = { 0.0f, 0.0f, 1.0f, float(zhf.quad.height) / 720.0f };
		for (int k = 0; k < 4; ++k) { zhf.quad.uv[k] = zuv[k]; for (unsigned i = 0; i < zhf.layer_count; ++i) zhf.layer_uv[i][k] = zuv[k]; }
	}
	if (const char* zp = getenv("ZH_MBLOG"))
	{
		static int zc = 0;
		if (FILE* zf = fopen(zp, zc++ ? "a" : "w"))
		{
			fprintf(zf, "%d quad=%d,%d,%d,%d uv=%.9g,%.9g,%.9g,%.9g layers=%u colour=%08x\n", zc, zhf.quad.x, zhf.quad.y, zhf.quad.width, zhf.quad.height,
				zhf.quad.uv[0], zhf.quad.uv[1], zhf.quad.uv[2], zhf.quad.uv[3], zhf.layer_count, zhf.layer_colour);
			fclose(zf);
		}
	}
'''


def patch(name, head, ind):
    p = root + name
    raw = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    i = s.index(head)
    j = s.index('\n}\n', i)
    body = s[i:j]
    k = body.index('{\n') + 2
    code = pre.replace('\t', ind)
    nb = body[:k] + code + body[k:].replace('filter.', 'zhf.')
    s = s[:i] + nb + s[j:]
    if crlf:
        s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))


patch('DX8Effects.cpp', 'void Renderer::Draw_Motion_Blur(const RenderMotionBlurDesc & filter)\n', '\t')
patch('D3D11Backend.cpp', 'void Renderer::Draw_Motion_Blur(const RenderMotionBlurDesc & filter)\n', '    ')
print('mbtest eingespielt')
