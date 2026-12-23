# TEST-ONLY Pruefszene Ionen-Raptor (JamTime) und EMP-Zecke (LatchObject), General Mercer, 2026-12-23. Nie committen.
#   python stoer-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht die Judgement-Daten und stoer-testdaten.py (beides mit -mod <Ordner>).
# Start: ZH_FAHR_KARTE=<Karte> ZH_STOER=<ausgabe.txt> generalszh.exe -mute -headless -mod <Ordner>
# ZH_STOER_ART: raptor (Artillerie, Panzer, Turm und eigene werden im Bild 150 beschossen, Schuesse aller werden gezaehlt),
#   zecke (vier Zecken auf Panzer, Haus, zwei auf denselben Panzer). ZH_STOER_LISTE: jedes Bild ab 201 alle Fahrzeuge (Laden).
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Stoerung und Zecke
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Weapon.h"
#include "GameClient/View.h"
#include <cstdio>
#include <cstdlib>
static FILE *s_stOut = nullptr;
struct StPruef { ObjectID id; const char *name; UnsignedInt schuss; Bool lahm; Real leben; };
static std::vector<StPruef> s_st;
static Coord3D s_stMitte;
static Object *stObjekt(const char *kurz, const char *name, Player *p, Real x, Real y)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(name);
	if (!t) { fprintf(s_stOut, "FEHLT %s\n", name); return nullptr; }
	Object *o = TheThingFactory->newObject(t, p->getDefaultTeam());
	Coord3D pos; pos.set(s_stMitte.x + x, s_stMitte.y + y, 0); pos.z = TheTerrainLogic->getGroundHeight(pos.x, pos.y); o->setPosition(&pos);
	if (kurz) s_st.push_back({ o->getID(), kurz, 0, FALSE, o->getBodyModule()->getHealth() });
	return o;
}
static void stUpdate()
{
	const UnsignedInt b = TheGameLogic->getFrame();
	if (const char *liste = getenv("ZH_STOER_LISTE")) if (TheGameLogic->isInGame() && b > 200 && b <= 600)
	{
		static FILE *f = fopen(liste, "w");
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->isKindOf(KINDOF_VEHICLE) || o->getTemplate()->getName().startsWith("JG"))
			fprintf(f, "%u %d %s Leben %.2f gestoert bis %u lahm %d %.2f %.2f\n", b, (Int)o->getID(), o->getTemplate()->getName().str(), o->getBodyModule()->getHealth(), o->getWeaponsJammedUntil(), o->isDisabledByType(DISABLED_EMP), o->getPosition()->x, o->getPosition()->y);
		if (b == 600) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	}
	static const char *out = getenv("ZH_STOER");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	const char *art = getenv("ZH_STOER_ART"); if (!art) art = "raptor"; const Bool raptor = !strcmp(art, "raptor");
	static Player *a = nullptr, *g = nullptr;
	if (b == 30)
	{
		s_stOut = fopen(out, "w"); setvbuf(s_stOut, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		if (!a || !g || !w) { fprintf(s_stOut, "Szene fehlt\n"); TheGameEngine->setQuitting(TRUE); return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); s_stMitte = *w->getLocation();
	}
	if (b < 30 || !s_stOut) return;
	if (b == 32) ThePlayerList->setLocalPlayer(a);
	if (TheTacticalView && !TheGlobalData->m_headless) { if (const char *zoom = getenv("ZH_STOER_ZOOM")) TheTacticalView->setZoom((Real)atof(zoom)); TheTacticalView->lookAt(&s_stMitte); }
	static ObjectID ziel = INVALID_ID, schuetze = INVALID_ID; static ObjectID z[4] = { INVALID_ID, INVALID_ID, INVALID_ID, INVALID_ID };
	if (b == 60)
	{
		ThePartitionManager->revealMapForPlayer(a->getPlayerIndex()); ThePartitionManager->revealMapForPlayer(g->getPlayerIndex());
		if (raptor)
		{
			Object *h = stObjekt(nullptr, "AmericaStrategyCenter", a, 0, 0); h->getBodyModule()->setMaxHealth(100000, FULLY_HEAL); ziel = h->getID();
			stObjekt("G SCUD-Werfer", "GLAVehicleScudLauncher", g, 280, 0); stObjekt("G Raketenbuggy", "GLAVehicleRocketBuggy", g, 230, 90); stObjekt("G Inferno", "ChinaVehicleInfernoCannon", g, 230, -90); stObjekt("G Atomkanone", "ChinaVehicleNukeLauncher", g, 290, -60);
			stObjekt("G Tomahawk", "AmericaVehicleTomahawk", g, 280, 60); stObjekt("G Skorpion (nein)", "GLATankScorpion", g, 110, 60); stObjekt("G Vierling (nein)", "GLAVehicleQuadCannon", g, 110, -60);
			schuetze = stObjekt(nullptr, "AmericaPowerPlant", a, -300, 0)->getID();
			for (const StPruef& u : s_st) if (Object *o = TheGameLogic->findObjectByID(u.id)) o->getAIUpdateInterface()->aiAttackObject(h, 9999, CMD_FROM_PLAYER);
		}
		else
		{
			stObjekt("G Overlord", "ChinaTankOverlord", g, 0, 0); stObjekt("G Skorpion", "GLATankScorpion", g, 0, 100); stObjekt("G Kaserne", "GLABarracks", g, 0, -150); stObjekt("G Nachbar", "GLATankScorpion", g, 25, 100);
			for (const StPruef& u : s_st) if (Object *o = TheGameLogic->findObjectByID(u.id)) if (o->isKindOf(KINDOF_VEHICLE)) o->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP);
			const char *name[4] = { "M Zecke 1", "M Zecke 2", "M Zecke 3", "M Zecke 4" }; const Real y[4] = { 0, 100, 120, -150 };
			for (Int i = 0; i < 4; ++i) z[i] = stObjekt(name[i], "JGZeckeTest", a, -150 - 20 * i, y[i])->getID();
			const Int auf[4] = { 0, 1, 1, 2 };
			for (Int i = 0; i < 4; ++i) { Object *o = TheGameLogic->findObjectByID(z[i]), *opfer = TheGameLogic->findObjectByID(s_st[auf[i]].id); fprintf(s_stOut, "60 %s auf %s angreifbar: %d\n", name[i], s_st[auf[i]].name, (Int)o->getAbleToAttackSpecificObject(ATTACK_NEW_TARGET, opfer, CMD_FROM_PLAYER)); o->getAIUpdateInterface()->aiAttackObject(opfer, 9999, CMD_FROM_PLAYER); }
		}
	}
	if (b < 60) return;
	if (raptor && b == 300)
	{
		const WeaponTemplate *wt = TheWeaponStore->findWeaponTemplate("JGTestStoer"); Object *q = TheGameLogic->findObjectByID(schuetze); fprintf(s_stOut, "300 Stoerwaffe %d\n", wt != nullptr);
		if (wt && q) for (const StPruef& u : s_st) if (Object *o = TheGameLogic->findObjectByID(u.id)) TheWeaponStore->createAndFireTempWeapon(wt, q, o);
	}
	for (StPruef& u : s_st)
	{
		Object *o = TheGameLogic->findObjectByID(u.id);
		if (!o || o->isEffectivelyDead()) { if (u.schuss != 1) fprintf(s_stOut, "%u %-20s weg\n", b, u.name); u.schuss = 1; continue; }
		if (raptor) for (Int i = 0; i < WEAPONSLOT_COUNT; ++i) if (Weapon *w = o->getWeaponInWeaponSlot((WeaponSlotType)i)) if (w->getLastShotFrame() > u.schuss && w->getLastShotFrame() != 0) { u.schuss = w->getLastShotFrame(); fprintf(s_stOut, "%u %-20s schiesst\n", b, u.name); }
		if (raptor && (b == 301 || b == 302)) fprintf(s_stOut, "%u %-20s gestoert bis %u, Reichweite %.0f\n", b, u.name, o->getWeaponsJammedUntil(), o->getWeaponInWeaponSlot(PRIMARY_WEAPON) ? o->getWeaponInWeaponSlot(PRIMARY_WEAPON)->getAttackRange(o) : 0.0f);
		const Bool lahm = o->isDisabledByType(DISABLED_EMP); if (lahm != u.lahm) { u.lahm = lahm; fprintf(s_stOut, "%u %-20s %s\n", b, u.name, lahm ? "GELAEHMT" : "wieder frei"); }
		if (!raptor && o->getBodyModule()->getHealth() != u.leben) { u.leben = o->getBodyModule()->getHealth(); fprintf(s_stOut, "%u %-20s Leben %.1f\n", b, u.name, u.leben); }
	}
	if (b % 100 == 50) fprintf(s_stOut, "%u z%08x\n", b, GetGameLogicRandomSeedCRC());
	if (b == 1000) { fclose(s_stOut); s_stOut = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	stUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
