"""TEST ONLY (6g8): D3D11Backend Draw_From_Memory schreibt bei jeder VertexAlpha-Zeichnung den Filter der Stufe 0
nach $ZH_MBDRAW (hoechstens 40 Zeilen).  Aufruf: python mbdraw.py <engine>"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
a = '''    Make_Material_Draw(draw, bits, format);
    Set_Stage_Texture(context, 0, draw.hasTexture[0]);
    Set_Stage_Texture(context, 1, draw.hasTexture[1]);
    render::W3DVertexConstants vertex_constants;
    render::W3DPixelConstants pixel_constants;
    render::w3dMaterialConstants(draw, vertex_constants, pixel_constants);
    std::memcpy(context.map(VertexConstants.get(), rhi::MapMode::WriteDiscard), &vertex_constants, sizeof(vertex_constants));
    context.unmap(VertexConstants.get());
    std::memcpy(context.map(PixelConstants.get(), rhi::MapMode::WriteDiscard), &pixel_constants, sizeof(pixel_constants));
    context.unmap(PixelConstants.get());
    std::memcpy(context.map(ScreenVertices.get()'''
assert s.count(a) == 1
b = a.replace('    Set_Stage_Texture(context, 0, draw.hasTexture[0]);\n', r'''    { // ZH-TEST mbdraw
        static int zn = 0;
        const char* zp = getenv("ZH_MBDRAW");
        if (zp && ActiveEffect == DrawEffect::VertexAlpha && zn < 40)
            if (FILE* zf = fopen(zp, zn++ ? "a" : "w"))
            {
                const DeviceStage& zs = DrawDevice.stages[0];
                fprintf(zf, "draw tex=%p gpu=%p min=%d mag=%d mip=%d u=%d v=%d lod=%u pixelshader=%p\n", (void*)zs.texture,
                    zs.texture ? (void*)zs.texture->gpuTexture() : nullptr, (int)zs.minFilter, (int)zs.magFilter, (int)zs.mipFilter,
                    (int)zs.addressU, (int)zs.addressV, zs.texture ? zs.texture->lod() : 0u, (void*)shaders.pixelShader);
                fclose(zf);
            }
    }
    Set_Stage_Texture(context, 0, draw.hasTexture[0]);
''')
s = s.replace(a, b)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('mbdraw eingespielt')
