# TEST ONLY (Weg 6g1): both exe draw the terrain with one input only, to find which part of
# the terrain differs between DX8 and DX11. Usage: python gelaende_teil_test.py <engine> diffuse|tile0
#   diffuse: only the vertex colour (DX8: ps.1.1 "mov r0, v0" instead of the terrain shader)
#   tile0:   only tile 0 ("mov r0, t0")
# Then effekte_aus.py --keep ..., build both exe, multi-check; afterwards git checkout of
# DX8Effects.cpp/DX8Backend.cpp and Terrain.hlsl. In 6g1: diffuse equal, tile0 different
# (cause: trilinear filtering, Plan/DirectX11).
import sys
root = sys.argv[1]; what = sys.argv[2]
def ed(p, o, n):
    s = open(p, 'rb').read().decode('utf-8')
    nl = '\r\n' if '\r\n' in s else '\n'
    o = o.replace('\n', nl); n = n.replace('\n', nl)
    assert s.count(o) == 1, (p, o)
    open(p, 'wb').write(s.replace(o, n).encode('utf-8'))
src = {'diffuse': ('0x90e40000', 'D'), 'tile0': ('0xb0e40000', 't0')}[what]
ed(root + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/DX8Effects.cpp',
"""	if (!terrain.use_clouds && !terrain.use_light_map)
	{
		Renderer::Set_Pixel_Shader(TerrainShader);
		return;
	}
""",
"""	{
		static const DWORD testShader[] = { D3DPS_VERSION(1, 1), 0x00000042, 0xb00f0000, 0x00000001, 0x800f0000, %s, D3DPS_END() };
		static RenderPixelShader test = Renderer::Create_Pixel_Shader("TerrainTest", testShader);
		Renderer::Set_Pixel_Shader(test);
		return;
	}
""" % src[0])
ed(root + '/Core/Libraries/Source/Render/Shaders/Terrain.hlsl',
"""	float4 c = lerp(t0, t1, D.a);
""",
"""	return %s; // TEST ONLY
	float4 c = lerp(t0, t1, D.a);
""" % src[1])
print('ok', what)
