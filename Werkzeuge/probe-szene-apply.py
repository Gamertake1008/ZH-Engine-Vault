# TEST-ONLY Pruefszene fuer den Probe-Mod (mercer-probe.py), General Mercer, 2026-12-23. Nie committen.
#   python probe-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Start: ZH_FAHR_KARTE=<Karte> ZH_PROBE=<ausgabe.txt> generalszh.exe -mute -headless -mod <Ordner>; ohne -headless mit
# -captureFrames 165,185,205,225,245,265 fuer Bilder der Knopfleisten (Zentrale, Kaserne, Fabrik, Flugplatz, Bulldozer, Rangfenster).
# Baut jede Einheit wie mit dem Knopf, kauft Schilde und Generalspunkte, loest Kuppel, Virus und Scan aus, Ghost nimmt einen Turm,
# die Zecke ein Fahrzeug, der Raptor stoert mit echten Raketen einen SCUD-Werfer.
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Probe-Mod
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameLogic/Module/CreateModule.h"
#include "GameLogic/Damage.h"
#include "Common/BuildAssistant.h"
#include "Common/SpecialPower.h"
#include "Common/Science.h"
#include "Common/Upgrade.h"
#include "Common/Money.h"
#include "GameClient/ControlBar.h"
#include "GameClient/InGameUI.h"
#include "GameClient/View.h"
#include <cstdio>
#include <cstdlib>
#include <map>
static void prUpdate()
{
	static const char *out = getenv("ZH_PROBE");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	const UnsignedInt b = TheGameLogic->getFrame(); const Bool bild = !TheGlobalData->m_headless;
	static FILE *f = nullptr; static Player *a = nullptr, *g = nullptr; static ObjectID haus[5]; static ObjectID scud = INVALID_ID, turm = INVALID_ID, ziel = INVALID_ID;
	static const char *hn[5] = { "AmericaCommandCenter", "AmericaBarracks", "AmericaWarFactory", "AmericaAirfield", "AmericaVehicleDozer" };
	static const char *wer[8] = { "JGPCyborg", "JGPGhost", "JGPZecke", "JGPVanguard", "JGPRailgun", "JGPPhantom", "JGPNaniten", "JGPRaptor" }; static const Int wo[8] = { 1, 1, 1, 2, 2, 2, 2, 3 };
	if (!f && b < 30)	// spaeter hat der Computerspieler seine Punkte schon ausgegeben
	{
		f = fopen(out, "w"); setvbuf(f, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) if (ThePlayerList->getNthPlayer(i)->getSide() == "America") fprintf(f, "%u USA beginnt mit %d Punkten\n", b, ThePlayerList->getNthPlayer(i)->getSciencePurchasePoints());
	}
	if (b == 30 && f)
	{
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			fprintf(f, "Spieler %d %s Punkte %d\n", i, q->getSide().str(), q->getSciencePurchasePoints());
			if (!a && q->getSide() == "America") a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		if (!a || !g) { fprintf(f, "Spieler fehlt\n"); fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); a->getMoney()->deposit(200000); a->setCanBuildUnits(TRUE); a->addSciencePurchasePoints(4);
	}
	if (b < 60 || !f) return;
	const Coord3D m = *TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))->getLocation();
	auto neu = [&](const char *t, Player *p, Real x, Real y) { Object *o = TheThingFactory->newObject(TheThingFactory->findTemplate(t), p->getDefaultTeam()); Coord3D z; z.set(m.x + x, m.y + y, TheTerrainLogic->getGroundHeight(m.x + x, m.y + y)); o->setPosition(&z); if (o->getAIUpdateInterface()) o->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP); return o; };
	auto eins = [&](const char *t, Player *p) { Object *r = nullptr; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->getName() == t && o->getControllingPlayer() == p && !o->isEffectivelyDead()) r = o; return r; };
	if (b == 60)
	{
		static const Real x[5] = { 0, 170, -170, 0, 60 }, y[5] = { 0, 60, 60, 220, 100 };
		for (Int i = 0; i < 5; ++i) { Object *o = neu(hn[i], a, x[i], y[i]); haus[i] = o->getID(); if (i < 4) for (BehaviorModule **k = o->getBehaviorModules(); *k; ++k) if (CreateModuleInterface *c = (*k)->getCreate()) c->onBuildComplete(); }
		neu("AmericaPowerPlant", a, 170, 200); neu("AmericaPowerPlant", a, 230, 200); neu("JGPFarm", a, -170, 220);
	}
	if (b == 62) { ThePlayerList->setLocalPlayer(a); if (bild) TheControlBar->setControlBarSchemeByPlayer(a); }
	if (b == 64) for (const char *s : { "SCIENCE_JudgementSchildKondensatoren", "SCIENCE_JudgementSystemScan", "SCIENCE_JudgementSchildverstaerkung", "SCIENCE_JudgementOverlordVirus" })
		if (!bild) { const Bool ok = a->attemptToPurchaseScience(TheScienceStore->getScienceFromInternalName(AsciiString(s))); fprintf(f, "%u Kauf %s %d, Punkte %d\n", b, s, (Int)ok, a->getSciencePurchasePoints()); }
	if (bild)
	{
		TheTacticalView->lookAt(&m);
		if (b >= 150 && b < 250 && b % 20 == 10) { TheInGameUI->deselectAllDrawables(); if (Object *o = TheGameLogic->findObjectByID(haus[(b - 150) / 20])) TheInGameUI->selectDrawable(o->getDrawable()); }
		if (b == 252) TheControlBar->showPurchaseScience();
		if (b == 300) { TheControlBar->hidePurchaseScience(); for (const char *s : { "SCIENCE_JudgementSystemScan", "SCIENCE_JudgementOverlordVirus" }) a->attemptToPurchaseScience(TheScienceStore->getScienceFromInternalName(AsciiString(s))); }
		if (b >= 310 && b < 470 && b % 20 == 10) { TheInGameUI->deselectAllDrawables(); Object *o = neu(wer[(b - 310) / 20], a, -60.0f + 15.0f * ((b - 310) / 20), -110); TheInGameUI->selectDrawable(o->getDrawable()); }
		if (b == 480) { TheInGameUI->deselectAllDrawables(); if (Object *o = TheGameLogic->findObjectByID(haus[0])) TheInGameUI->selectDrawable(o->getDrawable()); }
		if (b == 520) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); }
		return;
	}
	if (b == 70) for (Int i = 0; i < 8; ++i)
	{
		Object *h = TheGameLogic->findObjectByID(haus[wo[i]]); const ThingTemplate *t = TheThingFactory->findTemplate(wer[i]); ProductionUpdateInterface *p = h->getProductionUpdateInterface();
		const Int kann = (Int)TheBuildAssistant->canMakeUnit(h, t); fprintf(f, "%u %s baubar %d (0 = ja), in Auftrag %d\n", b, wer[i], kann, (Int)p->queueCreateUnit(t, p->requestUniqueUnitID()));
	}
	if (b == 80) { Object *d = TheGameLogic->findObjectByID(haus[4]); fprintf(f, "%u Farm baubar %d (0 = ja)\n", b, (Int)TheBuildAssistant->canMakeUnit(d, TheThingFactory->findTemplate("JGPFarm"))); }
	const UpgradeTemplate *schild = TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild");
	if (b == 1000) for (Int i = 0; i < 8; ++i)
	{
		Object *o = eins(wer[i], a); if (!o) { fprintf(f, "%u %s NICHT GEBAUT\n", b, wer[i]); continue; }
		fprintf(f, "%u %s da, Schildkauf %d\n", b, wer[i], (Int)(o->getProductionUpdateInterface() && TheUpgradeCenter->canAffordUpgrade(a, schild) && o->getProductionUpdateInterface()->queueUpgrade(schild)));
	}
	if (b == 1500) for (Int i = 0; i < 8; ++i) if (Object *o = eins(wer[i], a)) fprintf(f, "%u %s Schild %.0f / %.0f, Leben %.0f, getarnt %d\n", b, wer[i], o->getBodyModule()->getShield(), o->getBodyModule()->getMaxShield(), o->getBodyModule()->getHealth(), (Int)o->testStatus(OBJECT_STATUS_STEALTHED));
	Object *z = TheGameLogic->findObjectByID(haus[0]);
	if (b % 200 == 0) { static const DWORD t0 = timeGetTime(); fprintf(f, "%u ... %.1f s\n", b, (timeGetTime() - t0) * 0.001); }
	auto zaeh = [&](Object *o) { o->getBodyModule()->setMaxHealth(20000, FULLY_HEAL); return o; };
	if (b == 1010) for (Int i = 0; i < 8; ++i) if (Object *o = eins(wer[i], a)) o->getAIUpdateInterface()->setAttitude(ATTITUDE_PASSIVE);	// SLEEP faehrt nicht
	if (b >= 1600 && b % 100 == 50) for (const char *w : { "JGPRaptor", "JGPZecke" }) if (Object *o = eins(w, a)) { const Object *q = TheGameLogic->findObjectByID(w[3] == 'R' ? scud : ziel); if (q) fprintf(f, "%u %s Abstand %.0f, Leben %.0f\n", b, w, sqrtf(ThePartitionManager->getDistanceSquared(o, q, FROM_CENTER_2D)), o->getBodyModule()->getHealth()); }
	if (b == 1600)
	{
		Region3D k; TheTerrainLogic->getExtent(&k); fprintf(f, "Karte %.0f x %.0f, Start %.0f %.0f\n", k.hi.x, k.hi.y, m.x, m.y);
		scud = zaeh(neu("GLAVehicleScudLauncher", g, 330, 420))->getID(); turm = neu("GLAStingerSite", g, 330, 0)->getID(); ziel = zaeh(neu("GLATankScorpion", g, 60, 420))->getID();
		for (Int i = 0; i < 4; ++i) zaeh(neu("GLAVehicleTechnical", g, 150.0f + 20 * i, 430))->setDisabled(DISABLED_HELD);
		for (const char *w : { "JGPRaptor", "JGPGhost", "JGPZecke" }) if (Object *o = eins(w, a)) { fprintf(f, "%u %s greift an\n", b, w); if (w[3] == 'R') o->getAIUpdateInterface()->aiAttackObject(TheGameLogic->findObjectByID(scud), 9999, CMD_FROM_PLAYER); else if (w[3] == 'Z') o->getAIUpdateInterface()->aiAttackObject(TheGameLogic->findObjectByID(ziel), 9999, CMD_FROM_PLAYER); else o->doSpecialPowerAtObject(TheSpecialPowerStore->findSpecialPowerTemplate("SpecialAbilityJudgementGhost"), TheGameLogic->findObjectByID(turm), 0); }
	}
	for (Int i = 0; i < 3; ++i)
	{
		static const char *kraft[3] = { "JudgementAegisDome", "JudgementOverlordVirus", "JudgementSystemScan" }; static const Real zx[3] = { 0, 180, 700 }, zy[3] = { 0, 430, 500 }; static Bool war[3];
		const SpecialPowerTemplate *sp = TheSpecialPowerStore->findSpecialPowerTemplate(kraft[i]); SpecialPowerModuleInterface *s = z->getSpecialPowerModule(sp); if (!s) { if (b == 100) fprintf(f, "%s FEHLT\n", kraft[i]); continue; }
		if (s->isReady() && !war[i]) { war[i] = TRUE; fprintf(f, "%u %s bereit\n", b, kraft[i]); }
		if (b == 2000 + 100u * i) { Coord3D p; p.set(m.x + zx[i], m.y + zy[i], TheTerrainLogic->getGroundHeight(m.x + zx[i], m.y + zy[i])); z->doSpecialPowerAtLocation(sp, &p, 0, 0, FALSE); fprintf(f, "%u %s ausgeloest, noch bereit %d\n", b, kraft[i], (Int)s->isReady()); }
	}
	static UnsignedInt stoer = 0; static Int tb = -1, lahm = -1;
	static Int schuss = -1; static Real sl = -1;
	if (b >= 1600) if (Object *o = eins("JGPRaptor", a)) if (const Weapon *w = o->getWeaponInWeaponSlot(PRIMARY_WEAPON)) if ((Int)w->getRemainingAmmo() != schuss) { schuss = w->getRemainingAmmo(); fprintf(f, "%u Raptor hat noch %d Raketen\n", b, schuss); }
	if (Object *o = TheGameLogic->findObjectByID(scud)) if (o->getBodyModule()->getHealth() != sl) { sl = o->getBodyModule()->getHealth(); fprintf(f, "%u SCUD Leben %.0f, Reichweite %.0f\n", b, sl, o->getWeaponInWeaponSlot(PRIMARY_WEAPON) ? o->getWeaponInWeaponSlot(PRIMARY_WEAPON)->getAttackRange(o) : -1.0f); }
	if (Object *o = TheGameLogic->findObjectByID(scud)) { if (o->getWeaponsJammedUntil() > stoer) { stoer = o->getWeaponsJammedUntil(); fprintf(f, "%u SCUD gestoert bis %u, Leben %.0f\n", b, stoer, o->getBodyModule()->getHealth()); } } else if (scud != INVALID_ID) { fprintf(f, "%u SCUD tot\n", b); scud = INVALID_ID; }
	if (Object *o = TheGameLogic->findObjectByID(turm)) { const Int w = o->getControllingPlayer() == a; if (w != tb) { tb = w; fprintf(f, "%u Turm gehoert %s\n", b, w ? "MERCER" : "GLA"); } }
	if (Object *o = TheGameLogic->findObjectByID(ziel)) { const Int w = o->isDisabledByType(DISABLED_EMP); if (w != lahm) { lahm = w; fprintf(f, "%u Skorpion gelaehmt %d, Leben %.0f\n", b, w, o->getBodyModule()->getHealth()); } }
	if (b == 2250) { Int n = 0; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->getName().startsWith("GLAVehicleTechnical") &&	// hat Bauvarianten
		 o->getControllingPlayer() == a) ++n; fprintf(f, "%u Virus hat %d Technicals\n", b, n); }
	if (b == 2300) { const UnsignedInt v = a->getMoney()->countMoney(); fprintf(f, "%u Geld %u\n", b, v); }
	if (b == 2600) { fprintf(f, "%u Geld %u\n", b, a->getMoney()->countMoney()); fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	prUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
