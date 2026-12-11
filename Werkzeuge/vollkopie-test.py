"""TEST ONLY (Zeitrauschen, nach Aufgabe 38): Mit ZH_TEST_FULLCOPY=1 laedt die DX11-exe bei jedem Entsperren eines
dynamischen Puffers den ganzen Spiegel mit WRITE_DISCARD hoch (kein NO_OVERWRITE mehr). Dann kann die GPU nie
Daten lesen, die nach der Zeichnung ueberschrieben wurden. Verschwindet ein Zeitrauschen damit, bricht irgendwo ein
NO_OVERWRITE-Versprechen (ein Bereich wird ueberschrieben, waehrend eine fruehere Zeichnung ihn noch liest).
Nie einchecken.   python vollkopie-test.py <engine> apply|revert"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/Render/Source/BufferResource.cpp'
a = '''	const bool discard = (m_lockFlags & bufferLock::Discard) != 0;
	const bool noOverwrite = !discard && (m_lockFlags & bufferLock::NoOverwrite) != 0;
'''
b = '''	const bool zFull = getenv("ZH_TEST_FULLCOPY") != nullptr; // ZH-TEST fullcopy
	const bool discard = !zFull && (m_lockFlags & bufferLock::Discard) != 0;
	const bool noOverwrite = !zFull && !discard && (m_lockFlags & bufferLock::NoOverwrite) != 0;
'''
c = '#include <cstring>\n'
d = '#include <cstring>\n#include <cstdlib> // ZH-TEST fullcopy\n'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
for x, y in ((a, b), (c, d)):
    if sys.argv[2] != 'apply': x, y = y, x
    assert s.count(x) == 1, x[:50]; s = s.replace(x, y)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('fullcopy', sys.argv[2])
