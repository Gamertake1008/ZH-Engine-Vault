# TEST-ONLY Schau-Szene fuer eigene Modelle (General Mercer, 2026-12-23). Nie committen.
#   python modell-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Start: ZH_FAHR_KARTE=<Karte> ZH_MODELLE=<Objekt>[,<Objekt>...] generalszh.exe -mute -win -captureFrames 150,... -captureDir <Ordner>
# Je Objekt eine Reihe nebeneinander: heil, beschaedigt (50 %), fast zerstoert (15 %), Baustelle bei 55 % (nur Gebaeude); fuer den ersten USA-Spieler.
# [ZH_MODELL_SCHNEE=1] [ZH_MODELL_NACHT=1] [ZH_MODELL_ZOOM=0.5] [ZH_MODELL_WINKEL=<Bogenmass>] [ZH_MODELL_ABSTAND=70] [ZH_MODELL_ENDE=<Bild>] [ZH_MODELL_AUSBAU=1] ab Bild 150: Tor 1 geht auf, Kraftwerk ausgebaut
import sys
repo = sys.argv[1]

def ed(p, old, new):
    p = repo + '/' + p
    s = open(p, 'rb').read().decode('latin-1')
    crlf = '\r\n' in s
    o = old.replace('\n', '\r\n') if crlf else old
    n = new.replace('\n', '\r\n') if crlf else new
    assert s.count(o) == 1, (p, old[:60], s.count(o))
    open(p, 'wb').write(s.replace(o, n).encode('latin-1'))

L = 'GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Schau-Szene
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameClient/View.h"
#include <cstdio>
#include <cstdlib>
#include <string>
static void moUpdate()
{
	static const char *liste = getenv("ZH_MODELLE");
	const UnsignedInt b = TheGameLogic->getFrame();
	if (!liste || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame() || b < 30) return;
	auto zahl = [](const char *n, Real sonst) { const char *w = getenv(n); return w ? (Real)atof(w) : sonst; };
	static Coord3D mitte; static Player *a = nullptr;
	if (b == 30)
	{
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (!a && q->getDefaultTeam() && q->getSide().startsWith("America")) a = q; }
		Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		if (!a || !w) { TheGameEngine->setQuitting(TRUE); return; }
		mitte = *w->getLocation(); mitte.x += 60;
		if (getenv("ZH_MODELL_SCHNEE")) TheWritableGlobalData->m_weather = WEATHER_SNOWY;
		if (getenv("ZH_MODELL_NACHT")) { TheWritableGlobalData->setTimeOfDay(TIME_OF_DAY_NIGHT); TheGameClient->setTimeOfDay(TIME_OF_DAY_NIGHT); }
		return;
	}
	if (b == 32) ThePlayerList->setLocalPlayer(a);
	if (b == 35)
	{
		std::string l = liste; Int zeile = 0; const Real d = zahl("ZH_MODELL_ABSTAND", 70);
		for (Int i = 0; i < 12; ++i)	// Strom, sonst stehen die Anlagen still
			if (const ThingTemplate *t = TheThingFactory->findTemplate("AmericaPowerPlant")) { Object *o = TheThingFactory->newObject(t, a->getDefaultTeam()); Coord3D p = mitte; p.x += 900 + 90 * (i % 4); p.y += 700 + 90 * (i / 4); p.z = TheTerrainLogic->getGroundHeight(p.x, p.y); o->setPosition(&p); }
		while (!l.empty())
		{
			const size_t k = l.find(','); const std::string name = l.substr(0, k); l = k == std::string::npos ? "" : l.substr(k + 1);
			const ThingTemplate *t = TheThingFactory->findTemplate(name.c_str());
			if (!t) { fprintf(stderr, "FEHLT %s\n", name.c_str()); continue; }
			for (Int s = 0; s < (t->isKindOf(KINDOF_STRUCTURE) ? 4 : 3); ++s)
			{
				Object *o = TheThingFactory->newObject(t, a->getDefaultTeam());
				Coord3D p; p.set(mitte.x + (s - 1.5f) * d, mitte.y - zeile * d, 0); p.z = TheTerrainLogic->getGroundHeight(p.x, p.y); o->setPosition(&p); o->setOrientation(o->getTemplate()->getPlacementViewAngle());
				BodyModuleInterface *k2 = o->getBodyModule();
				if (s == 1 || s == 2)
				{
					DamageInfo di; di.in.m_damageType = DAMAGE_UNRESISTABLE; di.in.m_deathType = DEATH_NORMAL; di.in.m_sourceID = INVALID_ID; di.in.m_amount = k2->getMaxHealth() * (s == 1 ? 0.5f : 0.85f); o->attemptDamage(&di);
				}
				if (s == 3)
				{
					o->setStatus(MAKE_OBJECT_STATUS_MASK(OBJECT_STATUS_UNDER_CONSTRUCTION)); o->setConstructionPercent(55.0f);
					o->setModelConditionState(MODELCONDITION_AWAITING_CONSTRUCTION); o->setModelConditionState(MODELCONDITION_PARTIALLY_CONSTRUCTED); o->setModelConditionState(MODELCONDITION_ACTIVELY_BEING_CONSTRUCTED);
				}
			}
			++zeile;
		}
	}
	if (b == 150 && getenv("ZH_MODELL_AUSBAU"))	// Tor auf, Steuerstaebe ausgefahren
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
			if (o->getControllingPlayer() == a && o->isKindOf(KINDOF_STRUCTURE) && !o->testStatus(OBJECT_STATUS_UNDER_CONSTRUCTION)) { o->setModelConditionState(MODELCONDITION_POWER_PLANT_UPGRADED); o->setModelConditionState(MODELCONDITION_DOOR_1_OPENING); }
	if (TheTacticalView && !TheGlobalData->m_headless) { TheTacticalView->setZoom(zahl("ZH_MODELL_ZOOM", 0.5f)); TheTacticalView->setAngle(zahl("ZH_MODELL_WINKEL", 0)); Coord3D k = mitte; k.y += zahl("ZH_MODELL_BLICK", 0); TheTacticalView->lookAt(&k); }
	if (b >= (UnsignedInt)zahl("ZH_MODELL_ENDE", 400)) TheGameEngine->setQuitting(TRUE);
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	moUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
