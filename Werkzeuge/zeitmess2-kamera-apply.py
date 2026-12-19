"""TEST-ONLY, NIE einchecken (Kollege 2026-12-18). Nach zeitmess2-apply.py anwenden.
ZH_TEST_KEIN_FF=1: Schnellvorlauf jedes Bild aus. ZH_TEST_KAMERA=2: stattdessen dichteste Einheiten-Ansammlung. ZH_TEST_KAMERA=1: Im Replay springt die Kamera alle 90 Logik-Bilder zur groessten Schlacht
(300er-Gitterzelle mit den meisten Objekten, die in den letzten 90 Bildern Schaden bekamen; Mittelpunkt dieser Objekte).
Nur Client: liest Logik-Objekte, aendert nichts daran (Kamera steht nicht im Replay, beeinflusst die Logik nicht).
   python zeitmess2-kamera-apply.py <repo>
   Zuruecksetzen: git -C <repo> checkout -- GeneralsMD/Code/GameEngine/Source/GameClient/GameClient.cpp"""
import os, sys
repo = sys.argv[1]
p = os.path.join(repo, 'GeneralsMD', 'Code', 'GameEngine', 'Source', 'GameClient', 'GameClient.cpp')
t = open(p, encoding='latin-1', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'

KAM = '''// ---- ZH-Test (TEST-ONLY): Kamera zur groessten Schlacht ----
#include "GameLogic/Object.h"
#include "GameLogic/Module/BodyModule.h"
#include <map>
#include <cstdlib>
#include <cstring>
static void zhTestKamera()
{
	// Schnellvorlauf (Taste F, z. B. Tippen in ein anderes Fenster, waehrend das Spiel den Fokus hat) zeichnet nur jedes 30. Bild:
	static const bool keinFF = getenv("ZH_TEST_KEIN_FF") != nullptr;
	if (keinFF)
		TheWritableGlobalData->m_TiVOFastMode = FALSE;
	static const bool an = getenv("ZH_TEST_KAMERA") != nullptr;
	if (!an || TheTacticalView == nullptr || !TheGameLogic->isInGame())
		return;
	static UnsignedInt s_last = 0;
	const UnsignedInt fr = TheGameLogic->getFrame();
	if (fr < 30 || (fr < s_last + 90 && fr >= s_last))
		return;
	s_last = fr;
	struct Z { Int n = 0; Real x = 0, y = 0, z = 0; };
	std::map<std::pair<Int, Int>, Z> zellen;
	static const bool dichte = strcmp(getenv("ZH_TEST_KAMERA"), "2") == 0;
	for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
	{
		if (dichte)
		{
			// Modus 2: dichteste Ansammlung von Einheiten (Infanterie, Fahrzeuge, Flugzeuge), egal ob beschaedigt
			if (!(o->isKindOf(KINDOF_INFANTRY) || o->isKindOf(KINDOF_VEHICLE) || o->isKindOf(KINDOF_AIRCRAFT)) || o->isEffectivelyDead())
				continue;
		}
		else
		{
			BodyModuleInterface *b = o->getBodyModule();
			const UnsignedInt *ts = b ? b->getLastDamageTimestamp() : nullptr;
			if (ts == nullptr || *ts + 90 < fr)
				continue;
		}
		const Coord3D *p = o->getPosition();
		Z &z = zellen[std::make_pair((Int)(p->x / 300.0f), (Int)(p->y / 300.0f))];
		++z.n; z.x += p->x; z.y += p->y; z.z += p->z;
	}
	const Z *best = nullptr;
	for (auto &kv : zellen)
		if (best == nullptr || kv.second.n > best->n)
			best = &kv.second;
	if (best == nullptr || best->n < 3)
		return;
	Coord3D c;
	c.x = best->x / best->n; c.y = best->y / best->n; c.z = best->z / best->n;
	TheTacticalView->lookAt(&c);
}
// ---- Ende ZH-Test ----

'''.replace('\n', nl)

anker = 'void GameClient::update()' + nl
assert t.count(anker) == 1, anker
t = t.replace(anker, KAM + anker, 1)
alt = '\t// update display' + nl + '\t{' + nl
assert t.count(alt) == 1
t = t.replace(alt, '\tzhTestKamera(); // ZH-Test' + nl + alt, 1)
open(p, 'w', encoding='latin-1', newline='').write(t)
print('eingespielt:', p)
