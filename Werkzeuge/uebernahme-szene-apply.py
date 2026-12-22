# TEST-ONLY Pruefszene Uebernahme auf Zeit (General Mercer: Ghost, Overlord-Virus, 2026-12-23). Nie committen.
#   python uebernahme-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht nur die Original-Daten. Start: ZH_FAHR_KARTE=<Karte> ZH_UEBER=<ausgabe.txt> generalszh.exe -mute -headless
# Ablauf (Bild): 60 aufstellen, 100 alles fuer 300 Bilder uebernehmen, 110 Verkauf/Einsteigen/zweite Uebernahme versuchen,
# 190 ein Fahrzeug verliert den Fahrer (gehoert dann niemandem), 400 alles zurueck, 500 noch einmal uebernehmen,
# 520 der Besitzer hat nur noch Verliehenes und darf nicht verloren haben, 540 er gibt auf: auch das Verliehene stirbt.
# ZH_UEBER_SPUR=<datei>: jedes Bild Zufallsstand und alle Einheiten; ZH_UEBER_OHNE=1: ohne die Uebernahme;
# ZH_UEBER_KI=1: beide Seiten sind Computergegner (sie verkaufen sonst alles Eroberte).
# ZH_UEBER_LISTE=<datei>: jedes Bild ab 201 Besitzer, Leben und Ort aller Pruef-Objekte (Speichern bei 200 und Laden, bis 420).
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Uebernahme
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/ContainModule.h"
#include "GameLogic/Module/SlavedUpdate.h"
#include "Common/BuildAssistant.h"
#include "Common/Energy.h"
#include <cstdio>
#include <cstdlib>
static FILE *s_ueOut = nullptr;
struct UePruef { ObjectID id; const char *name; };
static std::vector<UePruef> s_ue;
static Object *ueObjekt(const char *kurz, const char *name, Player *p, Real x, Real y, Real hoch = 0)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(name);
	if (!t) { fprintf(s_ueOut, "FEHLT %s\n", name); return nullptr; }
	Object *o = TheThingFactory->newObject(t, p->getDefaultTeam());
	Coord3D pos; pos.set(x, y, TheTerrainLogic->getGroundHeight(x, y) + hoch); o->setPosition(&pos);
	if (kurz) s_ue.push_back({ o->getID(), kurz });
	return o;
}
static void ueListe(const char *was, Player *a, Player *g)
{
	fprintf(s_ueOut, "%u == %s (Strom Mercer %d/%d, Besitzer %d/%d, erobert %d/%d)\n", TheGameLogic->getFrame(), was, a->getEnergy()->getProduction(), a->getEnergy()->getConsumption(), g->getEnergy()->getProduction(), g->getEnergy()->getConsumption(), a->getScoreKeeper()->getTotalFactionBuildingsCaptured(), g->getScoreKeeper()->getTotalFactionBuildingsCaptured());
	for (const UePruef& u : s_ue)
	{
		Object *o = TheGameLogic->findObjectByID(u.id);
		if (!o || o->isEffectivelyDead()) { fprintf(s_ueOut, "   %-20s tot\n", u.name); continue; }
		Int eigen = 0, fremd = 0; Player *p = o->getControllingPlayer();
		for (Object *k = TheGameLogic->getFirstObject(); k; k = k->getNextObject()) for (BehaviorModule **m = k->getBehaviorModules(); *m; ++m)
			if (SlavedUpdateInterface *s = (*m)->getSlavedUpdateInterface()) if (s->getSlaverID() == u.id && !k->isEffectivelyDead()) { if (k->getControllingPlayer() == p) ++eigen; else ++fremd; }
		ContainModuleInterface *c = o->getContain(); Int innen = c ? c->getContainCount() : 0; const char *innenVon = "";
		if (c && c->getContainedItemsList() && !c->getContainedItemsList()->empty()) innenVon = c->getContainedItemsList()->front()->getControllingPlayer() == p ? " gleiche Seite" : " ANDERE SEITE";
		fprintf(s_ueOut, "   %-20s %-9s %s%s%s drin %d%s, Sklaven %d (fremd %d)\n", u.name, p == a ? "MERCER" : p == g ? "Besitzer" : "niemand", o->isDisabledByType(DISABLED_UNMANNED) ? "ohne Fahrer " : "",
			o->testStatus(OBJECT_STATUS_SOLD) ? "WIRD VERKAUFT " : "", TheTakeovers->isTakenOver(u.id) ? "geliehen," : "", innen, innenVon, eigen, fremd);
	}
}
static void ueUpdate()
{
	const UnsignedInt b = TheGameLogic->getFrame();
	if (const char *liste = getenv("ZH_UEBER_LISTE")) if (TheGameLogic->isInGame() && b > 200 && b <= 421)
	{
		static FILE *f = fopen(liste, "w"); Int n = 0;
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject(), ++n) if (o->isKindOf(KINDOF_VEHICLE) || o->isKindOf(KINDOF_FS_BASE_DEFENSE) || o->isKindOf(KINDOF_INFANTRY))
			fprintf(f, "%u %d %s Spieler %d Ende %u L%.2f %.3f %.3f\n", b, (Int)o->getID(), o->getTemplate()->getName().str(), o->getControllingPlayer()->getPlayerIndex(), TheTakeovers->getEndFrame(o->getID()), o->getBodyModule()->getHealth(), o->getPosition()->x, o->getPosition()->y);
		if (b == 421) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	}
	static const char *out = getenv("ZH_UEBER");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	static Player *a = nullptr, *g = nullptr; static Coord3D m;
	if (b == 30)
	{
		s_ueOut = fopen(out, "w"); setvbuf(s_ueOut, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			fprintf(s_ueOut, "SPIELER %d %s typ%d ki%d\n", i, q->getSide().str(), (int)q->getPlayerType(), q->isSkirmishAIPlayer());
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		if (!a || !g || !w) { fprintf(s_ueOut, "Szene fehlt\n"); TheGameEngine->setQuitting(TRUE); return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); m = *w->getLocation();
	}
	if (b < 30 || !s_ueOut) return;
	if (b == 40 && getenv("ZH_UEBER_KI")) { a->setPlayerType(PLAYER_COMPUTER, TRUE); g->setPlayerType(PLAYER_COMPUTER, TRUE); fprintf(s_ueOut, "40 beide sind jetzt Computergegner: %d %d\n", a->isSkirmishAIPlayer(), g->isSkirmishAIPlayer()); }
	if (b == 60 || b == 490)
	{
		s_ue.clear();
		ueObjekt("Stinger-Stellung", "GLAStingerSiteNoHole", g, m.x, m.y); ueObjekt("Patriot", "AmericaPatriotBattery", g, m.x + 60, m.y);
		Object *bunker = ueObjekt("Bunker mit 2", "ChinaBunker", g, m.x + 120, m.y);
		for (Int i = 0; i < 2; ++i) if (Object *r = ueObjekt(nullptr, "GLAInfantryRebel", g, m.x + 120, m.y + 40)) bunker->getContain()->addToContain(r);
		ueObjekt("Tunnel (nein)", "GLATunnelNetworkNoSpawn", g, m.x + 180, m.y); ueObjekt("Skorpion", "GLATankScorpion", g, m.x, m.y + 60); ueObjekt("Motorrad", "GLAVehicleCombatBike", g, m.x + 30, m.y + 60);
		Object *tech = ueObjekt("Technical mit 2", "GLAVehicleTechnical", g, m.x + 60, m.y + 60);
		for (Int i = 0; i < 2; ++i) if (Object *r = ueObjekt(nullptr, "GLAInfantryRebel", g, m.x + 60, m.y + 80)) tech->getContain()->addToContain(r);
		Object *over = ueObjekt("Overlord+Gatling", "ChinaTankOverlord", g, m.x + 90, m.y + 60); if (const UpgradeTemplate *u = TheUpgradeCenter->findUpgrade("Upgrade_ChinaOverlordGattlingCannon")) over->giveUpgrade(u);
		Object *hum = ueObjekt("Humvee+Drohne", "AmericaVehicleHumvee", g, m.x + 120, m.y + 60); if (const UpgradeTemplate *u = TheUpgradeCenter->findUpgrade("Upgrade_AmericaBattleDrone")) hum->giveUpgrade(u);
		ueObjekt("Scud-Werfer", "GLAVehicleScudLauncher", g, m.x + 150, m.y + 60); ueObjekt("Bulldozer (nein)", "AmericaVehicleDozer", g, m.x + 180, m.y + 60); ueObjekt("Comanche (nein)", "AmericaVehicleComanche", g, m.x + 60, m.y + 130, 60);
	}
	if (b == 99) ueListe("vorher", a, g);
	if (const char *spur = getenv("ZH_UEBER_SPUR"))	// jedes Bild: Zufallsstand, Lage und Leben aller Objekte
	{
		static FILE *f = fopen(spur, "w");
		fprintf(f, "%u z%08x\n", b, GetGameLogicRandomSeedCRC());
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->isKindOf(KINDOF_VEHICLE) || o->isKindOf(KINDOF_FS_BASE_DEFENSE) || o->isKindOf(KINDOF_INFANTRY) || o->isKindOf(KINDOF_PROJECTILE))
			fprintf(f, "  %s %d von %d Spieler %d L%.4f %.6f %.6f %.6f w%.6f\n", o->getTemplate()->getName().str(), (Int)o->getID(), (Int)o->getProducerID(), o->getControllingPlayer()->getPlayerIndex(), o->getBodyModule()->getHealth(), o->getPosition()->x, o->getPosition()->y, o->getPosition()->z, o->getOrientation());
		fflush(f);
	}
	if ((b == 100 || b == 500) && !getenv("ZH_UEBER_OHNE"))
	{
		fprintf(s_ueOut, "%u uebernommen:", b); for (const UePruef& u : s_ue) if (TheTakeovers->takeOver(TheGameLogic->findObjectByID(u.id), a, 300)) fprintf(s_ueOut, " %s;", u.name); fprintf(s_ueOut, "\n");
		ueListe("direkt danach", a, g);
	}
	if (b == 110)
	{
		Object *patriot = TheGameLogic->findObjectByID(s_ue[1].id), *skorpion = TheGameLogic->findObjectByID(s_ue[4].id), *chinook = ueObjekt(nullptr, "AmericaVehicleChinook", a, m.x - 200, m.y - 200);
		TheBuildAssistant->sellObject(patriot); fprintf(s_ueOut, "110 Verkauf %s\n", patriot->testStatus(OBJECT_STATUS_SOLD) ? "GEHT (falsch)" : "geht nicht (richtig)");
		fprintf(s_ueOut, "110 in den eigenen Chinook: %s\n", chinook->getContain()->isValidContainerFor(skorpion, TRUE) ? "GEHT (falsch)" : "geht nicht (richtig)");
		fprintf(s_ueOut, "110 zweite Uebernahme: %s\n", TheTakeovers->takeOver(skorpion, g, 100) ? "GEHT (falsch)" : "geht nicht (richtig)");
		chinook->kill();
	}
	if (b == 190) if (Object *o = TheGameLogic->findObjectByID(s_ue[9].id)) { o->setDisabled(DISABLED_UNMANNED); o->setTeam(ThePlayerList->getNeutralPlayer()->getDefaultTeam()); }
	if (b == 399) ueListe("kurz vor dem Ende", a, g);
	if (b == 401) ueListe("zurueck", a, g);
	if (b == 470) { ueListe("spaeter", a, g); for (const UePruef& u : s_ue) if (Object *o = TheGameLogic->findObjectByID(u.id)) o->kill(); }
	if (b == 520)
	{
		std::vector<Object *> weg; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == g) weg.push_back(o);
		for (Object *o : weg) o->kill();
		fprintf(s_ueOut, "520 Besitzer hat nur noch Verliehenes: Gebaeude %d Einheiten %d ueberhaupt %d (alle 1 = richtig)\n", g->hasAnyBuildings(), g->hasAnyUnits(), g->hasAnyObjects());
	}
	if (b == 540) { ueListe("vor dem Aufgeben", a, g); g->killPlayer(); ueListe("Besitzer hat aufgegeben", a, g); fprintf(s_ueOut, "540 danach: Gebaeude %d Einheiten %d ueberhaupt %d (alle 0 = richtig)\n", g->hasAnyBuildings(), g->hasAnyUnits(), g->hasAnyObjects()); }
	if (b % 100 == 50) fprintf(s_ueOut, "%u z%08x\n", b, GetGameLogicRandomSeedCRC());
	if (b == 560) { fclose(s_ueOut); s_ueOut = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	ueUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
