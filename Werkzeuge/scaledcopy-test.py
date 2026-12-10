"""TEST ONLY (6g8): ScaledCopy::read fuellt das Ziel vor dem Zeichnen rot (ZH_SC_CLEAR=1) bzw. zeichnet gar nicht (ZH_SC_CLEAR=2).
python scaledcopy-test.py <engine>"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/Render/Source/ScaledCopy.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
a = '\tcontext.setRenderTargets(m_target.get(), nullptr);\n'
assert s.count(a) == 1
s = s.replace(a, a + '\tif (getenv("ZH_SC_CLEAR")) { const float red[4] = { 1, 0, 0, 1 }; context.clearColor(m_target.get(), red); } // ZH-TEST\n')
a = '\tcontext.draw(3, 0);\n'
assert s.count(a) == 1
s = s.replace(a, '\tif (!getenv("ZH_SC_CLEAR") || getenv("ZH_SC_CLEAR")[0] != \'2\') // ZH-TEST\n' + a)
s = s.replace('#include <cstring>\n', '#include <cstring>\n#include <cstdlib>\n', 1)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('scaledcopy-test eingespielt')
