"""Testpatch (nie einchecken), nach netztest-apply.py im Engine-Ordner: der Meteorit kommt frueh, und alle schauen hin.
Umgebung: ZH_METEORIT=<Logikbild der Warnung>, ZH_METEORIT_WEITER=<Bilder bis zum naechsten>, ZH_METEORIT_LOG=1: Ort und Zeit in die Logdatei des Netztests"""
p = 'GeneralsMD/Code/GameEngine/Source/GameLogic/System/RandomEvents.cpp'
t = open(p, encoding='latin-1', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
for a, b in (
    ('#include "PreRTS.h"', '#include "PreRTS.h"\n#include "GameClient/View.h"'),
    ('GameLogicRandomValue( FirstMin, FirstMax );\n', 'GameLogicRandomValue( FirstMin, FirstMax );\n	if (getenv("ZH_METEORIT")) m_nextFrame = atoi(getenv("ZH_METEORIT"));\n'),
    ('GameLogicRandomValue( NextMin, NextMax );\n', 'GameLogicRandomValue( NextMin, NextMax );\n			if (getenv("ZH_METEORIT_WEITER")) m_nextFrame = now + atoi(getenv("ZH_METEORIT_WEITER"));\n'),
    ('	playSound( "JGMeteorAlarm" );\n', '	playSound( "JGMeteorAlarm" );\n	if (TheTacticalView) TheTacticalView->lookAt( &m_place );\n	if (FILE *f = getenv("ZH_NETZTEST_LOG") ? fopen(getenv("ZH_NETZTEST_LOG"), "a") : nullptr) { fprintf(f, "METEORIT Bild %u Ort %.3f %.3f %.3f\\n", TheGameLogic->getFrame(), m_place.x, m_place.y, m_place.z); fclose(f); }\n'),
):
    assert t.count(a) == 1, (a, t.count(a)); t = t.replace(a, b)
open(p, 'w', encoding='latin-1', newline='').write(t.replace('\n', nl))
import sys
if 'ki' in sys.argv:
    r"""Nach ../aod-menue-apply.py: Gefecht gegen Computer (ZH_AODMENUE, ZH_AODKNOPF=ButtonSkirmish, ZH_AODKARTE, ZH_AODSEITEN) so schnell es geht,
    ZH_METEORIT_KI=<letztes Logikbild>,<alle n Bilder ein Foto des Brockens>. menue.txt: Vorrat des Brockens, Laster in seiner Naehe."""
    p = 'Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp'
    t = open(p, encoding='latin-1', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
    a = '		if (getenv("ZH_AODBAUTEN")) {'
    assert t.count(a) == 1
    t = t.replace(a, r'''		if (const char *ki = getenv("ZH_METEORIT_KI"))
		{
			static UnsignedInt letzter = 0; const UnsignedInt jetzt = TheGameLogic->getFrame(); if (letzter == jetzt) return; letzter = jetzt;
			static Int ende = 0, je = 0, nr = 0; if (!ende) sscanf(ki, "%d,%d", &ende, &je);
			TheWritableGlobalData->m_useFpsLimit = FALSE; TheWritableGlobalData->m_framesPerSecondLimit = 1000; TheFramePacer->setFramesPerSecondLimit(1000); TheFramePacer->enableFramesPerSecondLimit(FALSE);
			Object *stein = nullptr; for (Object *z = TheGameLogic->getFirstObject(); z; z = z->getNextObject()) if (z->getTemplate()->getName() == "JudgementMeteorit") stein = z;
			static const NameKeyType key = NAMEKEY("SupplyWarehouseDockUpdate");
			if (stein && getenv("ZH_METEORIT_LASTER")) aodLogik = meteoritLaster;
			static UnsignedInt takt = 0; const Bool neu = jetzt / je != takt; takt = jetzt / je;
			if (stein && !neu) { TheTacticalView->lookAt(stein->getPosition()); TheTacticalView->setZoom(0.9f); }
			if (stein && neu)
			{
				Int laster = 0; for (Object *z = TheGameLogic->getFirstObject(); z; z = z->getNextObject()) if (z->getAIUpdateInterface() && z->getAIUpdateInterface()->getSupplyTruckAIInterface() && sqr(z->getPosition()->x - stein->getPosition()->x) + sqr(z->getPosition()->y - stein->getPosition()->y) < sqr(130.0f)) ++laster;
				SupplyWarehouseDockUpdate *lager = (SupplyWarehouseDockUpdate *)stein->findUpdateModule(key);
				fprintf(f, "Bild %u Vorrat %d Laster %d Geld %u\n", jetzt, lager ? lager->getBoxesStored() : -1, laster, ThePlayerList->getLocalPlayer()->getMoney()->countMoney()); if (nr < 24) bild(("m-" + std::to_string(100 + nr++)).c_str());
			}
			if (!stein && neu) fprintf(f, "Bild %u kein Brocken, Geld %u\n", jetzt, ThePlayerList->getLocalPlayer()->getMoney()->countMoney());
			if ((Int)jetzt >= ende) TheGameEngine->setQuitting(TRUE);
			return;
		}
''' + a)
    # ZH_METEORIT_LASTER=1: stellt neben den Brocken ein Nachschublager mit acht Lastern, einem Chinook und zwei Arbeitern und schickt sie hin
    a = 'static void aodFoto()\n{'
    assert t.count(a) == 1
    t = t.replace(a, r'''static void meteoritLaster()
{
	static Int k = 0; ++k; static std::vector<ObjectID> wer; if (k > 60) return;
	Object *stein = nullptr; for (Object *z = TheGameLogic->getFirstObject(); z; z = z->getNextObject()) if (z->getTemplate()->getName() == "JudgementMeteorit") stein = z;
	if (!stein) return;
	auto stelle = [&](const char *was, Real x, Real y) { const ThingTemplate *v = TheThingFactory->findTemplate(was); fprintf(aodText, "%s %s\n", was, v ? "da" : "FEHLT"); if (!v) return (Object *)nullptr; Object *n = TheThingFactory->newObject(v, ThePlayerList->getLocalPlayer()->getDefaultTeam()); Coord3D q = *stein->getPosition(); q.x += x; q.y += y; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); n->setPosition(&q); return n; };
	if (k == 1)
	{
		if (Object *l = stelle("ChinaSupplyCenter", 260, 0)) { TheTerrainLogic->flattenTerrain(l); TheAI->pathfinder()->addObjectToPathfindMap(l); for (BehaviorModule **m = l->getBehaviorModules(); *m; ++m) if (CreateModuleInterface *c = (*m)->getCreate()) c->onBuildComplete(); }
		if (Object *l = stelle("GLASupplyStash", -260, 0)) { TheTerrainLogic->flattenTerrain(l); TheAI->pathfinder()->addObjectToPathfindMap(l); for (BehaviorModule **m = l->getBehaviorModules(); *m; ++m) if (CreateModuleInterface *c = (*m)->getCreate()) c->onBuildComplete(); }
		for (Int i = 0; i < 8; ++i) if (Object *n = stelle("ChinaVehicleSupplyTruck", -140 + 40 * i, 190)) wer.push_back(n->getID());
		if (Object *n = stelle("AmericaVehicleChinook", 0, -200)) wer.push_back(n->getID());
		for (Int i = 0; i < 2; ++i) if (Object *n = stelle("GLAInfantryWorker", -160, -80 + 40 * i)) wer.push_back(n->getID());
	}
	if (k == 60) for (ObjectID i : wer) if (Object *n = TheGameLogic->findObjectByID(i)) if (n->getAI()) n->getAI()->aiDock(stein, CMD_FROM_PLAYER);
}
''' + a)
    t = t.replace('#include "GameLogic/Module/SpecialPowerModule.h"\n#include "Common/SpecialPower.h"', '#include "GameLogic/Module/SpecialPowerModule.h"\n#include "GameLogic/Module/SupplyWarehouseDockUpdate.h"\n#include "GameLogic/Module/SupplyTruckAIUpdate.h"\n#include "Common/FramePacer.h"\n#include "GameLogic/AIPathfind.h"\n#include "GameLogic/Module/CreateModule.h"\n#include "Common/SpecialPower.h"', 1)
    open(p, 'w', encoding='latin-1', newline='').write(t.replace('\n', nl))
