"""TEST ONLY (Aufgabe 35/36): Mit ZH_TEST_ZBIAS_NV=1 rechnet DX11 (und das Pruefwerkzeug) ZBIAS wie D3D8 auf NVIDIA:
1 Einheit je Stufe + Stufe/4 x Steigung. Nie einchecken.   python zbias-nv-test.py <engine>   (zurueck: git checkout -- .)"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/Render/Include/Render/W3DMaterial.h'
t = open(p, encoding='utf-8', newline='').read()
a = 'inline int32_t zbiasDepthBias(uint32_t zbias) { return -2 * int32_t(zbias); }'
b = 'inline float zbiasSlopeScale(uint32_t zbias) { return zbias == 0 ? 0.0f : -(0.25f + 0.125f * float(zbias)); }'
assert t.count(a) == 1 and t.count(b) == 1
t = t.replace(a, 'inline int32_t zbiasDepthBias(uint32_t zbias) { return (std::getenv("ZH_TEST_ZBIAS_NV") ? -1 : -2) * int32_t(zbias); } // ZH-TEST')
t = t.replace(b, 'inline float zbiasSlopeScale(uint32_t zbias) { if (std::getenv("ZH_TEST_ZBIAS_NV")) return -0.25f * float(zbias); return zbias == 0 ? 0.0f : -(0.25f + 0.125f * float(zbias)); } // ZH-TEST')
if '#include <cstdlib>' not in t:
    i = t.index('#include'); t = t[:i] + '#include <cstdlib> // ZH-TEST\n' + t[i:]
open(p, 'w', encoding='utf-8', newline='').write(t); print('eingespielt:', p)
