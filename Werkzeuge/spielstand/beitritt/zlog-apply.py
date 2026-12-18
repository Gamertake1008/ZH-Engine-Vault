# TEST-ONLY, never commit. ZH_TEST_ZLOG=<file>: log calculateZones and markZonesDirty (frame, next frame).
import sys
p='Core/GameEngine/Source/GameLogic/AI/Pathfinder/PathfindZoneManager.cpp'
r=[('''void PathfindZoneManager::markZonesDirty()  ///< Called when the zones need to be recalculated.
{
''','''void PathfindZoneManager::markZonesDirty()  ///< Called when the zones need to be recalculated.
{
	if (getenv("ZH_TEST_ZLOG")) { FILE *zf = fopen(getenv("ZH_TEST_ZLOG"), "a"); if (zf) { fprintf(zf, "%u dirty next %u\\n", TheGameLogic->getFrame(), m_nextFrameToCalculateZones); fclose(zf); } } // ZLOG TEST-ONLY
'''),('''	m_nextFrameToCalculateZones = 0xffffffff;
}''','''	m_nextFrameToCalculateZones = 0xffffffff;
	if (getenv("ZH_TEST_ZLOG")) { FILE *zf = fopen(getenv("ZH_TEST_ZLOG"), "a"); if (zf) { fprintf(zf, "%u calculate\\n", TheGameLogic->getFrame()); fclose(zf); } } // ZLOG TEST-ONLY
}''')]
b=open(p,'rb').read().decode('latin1'); crlf='\r\n' in b; s=b.replace('\r\n','\n')
for a,c in r:
    if '--revert' in sys.argv: assert s.count(c)==1; s=s.replace(c,a)
    else: assert s.count(a)==1,a; s=s.replace(a,c)
open(p,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('latin1')); print('ok')
