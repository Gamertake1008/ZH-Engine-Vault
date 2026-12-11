"""TEST ONLY (Zeitrauschen der Baeume, nach Aufgabe 38): Der Material-Pixel-Shader mit Alpha-Test schreibt die Tiefe
selbst (SV_Depth = SV_Position.z). Dann darf der Treiber Pixel einer Zeichnung nicht mehr in anderer Reihenfolge
in den Tiefenpuffer bringen (keine Out-of-Order-Rasterung, kein fruehes Z). Verschwindet das Rauschen damit, hat
der Treiber die Reihenfolge bei gleicher Tiefe umgestellt. Gilt fuer alle Zeichnungen mit Alpha-Test, nur zum Messen.
Nie einchecken.   python tiefe-schreiben-test.py <engine> apply|revert"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/Render/Shaders/W3DMaterial.hlsl'
a = '''float4 psMain(VSOut pin) : SV_Target
{
	return shade(pin);
}
'''
b = '''#ifdef ALPHA_TEST // ZH-TEST depthout
struct ZhOut { float4 c : SV_Target; float d : SV_Depth; };
ZhOut psMain(VSOut pin) { ZhOut o; o.c = shade(pin); o.d = pin.position.z; return o; }
#else
float4 psMain(VSOut pin) : SV_Target
{
	return shade(pin);
}
#endif
'''
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
assert s.count(x) == 1; s = s.replace(x, y)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('depthout', sys.argv[2])
