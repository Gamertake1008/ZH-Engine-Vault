"""TEST ONLY (Zeitrauschen der Baeume, nach Aufgabe 38): Mit ZH_TEST_TREE_BLEND=1 zeichnet die DX11-exe die Baeume mit
eingeschaltetem Blending ONE/ZERO (rechnerisch dasselbe Bild wie ohne Blending). Verschwindet das Rauschen damit,
hielt der Treiber die Baum-Zeichnung ohne Blending fuer reihenfolgeunabhaengig (Out-of-Order-Rasterung) und
mischte bei gleicher Tiefe die Reihenfolge.
Nie einchecken.   python baum-blend-test.py <engine> apply|revert"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp'
a = '''    const DrawShaders shaders = Draw_Shaders(bits);
    const rhi::Pipeline * pipeline = Draw_Pipeline(bits, format, topology, shaders);
    if (pipeline == nullptr)
    {
        return;
    }

    rhi::CommandContext & context = Device->context();
    render::W3DMaterialDraw draw;
'''
b = '''    const DrawShaders shaders = Draw_Shaders(bits);
    const bool zhBlend = ActiveEffect == DrawEffect::Trees && !DrawDevice.blendEnable && getenv("ZH_TEST_TREE_BLEND"); // ZH-TEST treeblend
    const rhi::BlendFactor zhSrc = DrawDevice.srcBlend, zhDst = DrawDevice.dstBlend; // ZH-TEST treeblend
    if (zhBlend) { DrawDevice.blendEnable = true; DrawDevice.srcBlend = rhi::BlendFactor::One; DrawDevice.dstBlend = rhi::BlendFactor::Zero; } // ZH-TEST treeblend
    const rhi::Pipeline * pipeline = Draw_Pipeline(bits, format, topology, shaders);
    if (zhBlend) { DrawDevice.blendEnable = false; DrawDevice.srcBlend = zhSrc; DrawDevice.dstBlend = zhDst; } // ZH-TEST treeblend
    if (pipeline == nullptr)
    {
        return;
    }

    rhi::CommandContext & context = Device->context();
    render::W3DMaterialDraw draw;
'''
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
assert s.count(x) == 1; s = s.replace(x, y)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('treeblend', sys.argv[2])
