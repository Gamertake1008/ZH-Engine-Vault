"""TEST-ONLY, nie einchecken: ZH_TEST_PMUL=<n> vervielfacht die Partikel je Ausstoss (Stresstest Sortier-Topf)."""
import sys
p = sys.argv[1] + '/Core/GameEngine/Source/GameClient/System/ParticleSys.cpp'
t = open(p, 'rb').read().decode('latin-1')
nl = '\r\n' if '\r\n' in t else '\n'
a = 'count *= m_countCoeff;'
assert t.count(a) == 1
t = t.replace(a, a + nl + '\t\t\t\t\tstatic const int zhMul = getenv("ZH_TEST_PMUL") ? atoi(getenv("ZH_TEST_PMUL")) : 1; count *= zhMul; // ZH-Test TEST-ONLY')
open(p, 'wb').write(t.encode('latin-1'))
print('eingespielt')
