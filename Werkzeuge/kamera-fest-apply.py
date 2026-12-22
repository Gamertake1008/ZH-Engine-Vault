"""TEST-ONLY, NIE einchecken (Kollege 2026-12-20). Feste Kamera fuer Replay-Bilder.
ZH_TEST_KAMERA_POS=x,y : die Kamera schaut in jedem Bild auf diesen Kartenpunkt (nur Client, Logik unberuehrt).
ZH_TEST_KAMERA_ZOOM=z  : optional, Zoom (1 = normal, kleiner = naeher).
   python kamera-fest-apply.py <repo>    Zuruecksetzen: git checkout -- .
"""
import os, sys
repo = sys.argv[1]
p = os.path.join(repo, 'GeneralsMD', 'Code', 'GameEngine', 'Source', 'GameClient', 'GameClient.cpp')
t = open(p, encoding='latin-1', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'
KAM = '''// ---- TEST-ONLY feste Kamera ----
#include <cstdlib>
#include <cstdio>
static void zhFesteKamera()
{
	static const char *pos = getenv("ZH_TEST_KAMERA_POS");
	if (!pos || TheTacticalView == nullptr || !TheGameLogic->isInGame())
		return;
	float x = 0, y = 0;
	if (sscanf(pos, "%f,%f", &x, &y) != 2)
		return;
	static const char *zoom = getenv("ZH_TEST_KAMERA_ZOOM");
	if (zoom)
		TheTacticalView->setZoom((Real)atof(zoom));
	Coord3D c; c.x = x; c.y = y; c.z = 0;
	TheTacticalView->lookAt(&c);
}
// ---- Ende TEST-ONLY ----

'''.replace('\n', nl)
anker = 'void GameClient::update()' + nl
assert t.count(anker) == 1
t = t.replace(anker, KAM + anker, 1)
alt = '\t// update display' + nl + '\t{' + nl
assert t.count(alt) == 1
t = t.replace(alt, '\tzhFesteKamera(); // TEST-ONLY' + nl + alt, 1)
open(p, 'w', encoding='latin-1', newline='').write(t)
print('feste Kamera eingespielt')
