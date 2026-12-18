# TEST-ONLY, never commit. ZH_TEST_THLOG=<file> ZH_TEST_THLOG_ID=<id>: log setOrientation / setTransformMatrix of that object.
import sys
p='GeneralsMD/Code/GameEngine/Source/Common/Thing/Thing.cpp'
helper='''#include "GameLogic/GameLogic.h" // THLOG TEST-ONLY
#include "GameLogic/Object.h" // THLOG TEST-ONLY
#include <intrin.h> // THLOG TEST-ONLY
static void thlogTest(const Thing *t, const char *what, float a, const Matrix3D &m) { if (!getenv("ZH_TEST_THLOG")) return; const Object *o = AsObject(t); if (!o || (unsigned)o->getID() != (unsigned)atoi(getenv("ZH_TEST_THLOG_ID"))) return; FILE *f = fopen(getenv("ZH_TEST_THLOG"), "a"); if (!f) return; unsigned ab, m0, m1; float m00 = m[0][0], m01 = m[0][1]; memcpy(&ab, &a, 4); memcpy(&m0, &m00, 4); memcpy(&m1, &m01, 4); fprintf(f, "%u %s a=%08x m00=%08x m01=%08x pos=%.3f,%.3f,%.3f\\n", TheGameLogic->getFrame(), what, ab, m0, m1, m.Get_X_Translation(), m.Get_Y_Translation(), m.Get_Z_Translation()); fclose(f); } // THLOG TEST-ONLY
'''
r=[('''//=============================================================================
void Thing::setOrientation( Real angle )
''', helper+'''//=============================================================================
void Thing::setOrientation( Real angle )
'''),('''	m_cachedAngle = normalizeAngle(angle);
	m_cachedPos = pos;
''','''	m_cachedAngle = normalizeAngle(angle);
	m_cachedPos = pos;
	{ char rb[64]; snprintf(rb, sizeof(rb), "setOrientation ra=%llx", (unsigned long long)((char*)_ReturnAddress() - (char*)GetModuleHandleA(nullptr))); thlogTest(this, rb, angle, m_transform); } // THLOG TEST-ONLY
'''),('''	m_cachedAngle = m_transform.Get_Z_Rotation();
''','''	m_cachedAngle = m_transform.Get_Z_Rotation();
	thlogTest(this, "setTransformMatrix", m_cachedAngle, m_transform); // THLOG TEST-ONLY
''')]
b=open(p,'rb').read().decode('latin1'); crlf='\r\n' in b; s=b.replace('\r\n','\n')
for a,c in r:
    if '--revert' in sys.argv: assert s.count(c)==1; s=s.replace(c,a)
    else: assert s.count(a)==1,a; s=s.replace(a,c)
open(p,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('latin1')); print('ok')
