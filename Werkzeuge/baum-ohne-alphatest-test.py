"""TEST ONLY (Zeitrauschen, nach Aufgabe 38): Mit ZH_TEST_TREE_NODISCARD=1 zeichnet die DX11-exe die Baeume ohne
Alpha-Test (Pixel-Shader ohne discard). Das Bild der Baumraender aendert sich; es geht nur darum, ob das Zeitrauschen
an den Alpha-Test (spaeter Tiefentest) gebunden ist.
Nie einchecken.   python baum-ohne-alphatest-test.py <engine> apply|revert"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp'
a = '''static void Draw_Indexed(uint32_t applied_bits, rhi::Topology topology, unsigned index_count, unsigned first_index)
{
    const uint32_t bits = Device_Bits(applied_bits);
'''
b = '''static void Draw_Indexed(uint32_t applied_bits, rhi::Topology topology, unsigned index_count, unsigned first_index)
{
    const uint32_t bits = Device_Bits(applied_bits) & ((ActiveEffect == DrawEffect::Trees && getenv("ZH_TEST_TREE_NODISCARD")) ? ~render::w3d::MASK_ALPHATEST : ~0u); // ZH-TEST nodiscard
'''
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
assert s.count(x) == 1; s = s.replace(x, y)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('nodiscard', sys.argv[2])
