"""TEST ONLY (Kantenrest MSAA): W3DMaterial.hlsl interpoliert uv0/uv1 (und mit 'alle' auch die Farben) mit
'centroid', also an einer Stelle im bedeckten Teil des Pixels statt in der Pixelmitte. Prueft, ob der
NVIDIA-D3D8-Treiber bei Kantenglaettung die Texturkoordinaten so anfasst. Nie einchecken.
  python centroid-test.py <engine> apply|revert [alle]"""
import sys
E, mode = sys.argv[1], sys.argv[2]; alle = len(sys.argv) > 3
P = E + '/Core/Libraries/Source/Render/Shaders/W3DMaterial.hlsl'
ED = [('	float3 uv0      : TEXCOORD0;', '	centroid float3 uv0      : TEXCOORD0; // ZH-TEST centroid'),
      ('	float3 uv1      : TEXCOORD1;', '	centroid float3 uv1      : TEXCOORD1; // ZH-TEST centroid')]
if alle:
    ED += [('	float4 diffuse  : COLOR0;', '	centroid float4 diffuse  : COLOR0; // ZH-TEST centroid'),
           ('	float4 specular : COLOR1;', '	centroid float4 specular : COLOR1; // ZH-TEST centroid')]
raw = open(P, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
for a, b in ED:
    if mode == 'apply': assert s.count(a) == 1, a; s = s.replace(a, b)
    else: assert s.count(b) == 1, b; s = s.replace(b, a)
if crlf: s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8')); print(mode, 'ok')
