"""TEST-ONLY, NIE einchecken (Kollege 2026-12-22). GLA-Infanterie pruefen; spielt zuerst gla-luft-apply.py ein.
   python gla-inf-apply.py <repo>      Zuruecksetzen: git checkout -- .
ZH_INF_LOG=<Datei>  Bild 30: Kasernen, Parade (y 1250 neue, ab 1290 alte Figuren je Fraktion); Bild 40: Bauauftraege;
                    Bild 1000/1010: Hauptwaffe auf je ein Ziel; Bild 1600/1610: Zweitwaffe, Ladungen; Bild 2300: Aufruestungen
ZH_INF_WUSEL=1      statt dessen 400 Kaempfer (Bildrate)"""
import sys, subprocess
repo = sys.argv[1]
subprocess.check_call([sys.executable, 'D:/ZH-Messung/werkzeuge/gla-luft-apply.py', repo])
p = repo + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
s = open(p, 'rb').read().decode('latin-1'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
def r(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
r('void GameLogic::update()\n{\n', r'''#include "Common/SpecialPower.h"
#include "Common/Upgrade.h"
static void zhInf()
{
	static const char *log = getenv("ZH_INF_LOG"); static FILE *f = nullptr; if (!log || !TheGameLogic->isInGame()) return;
	if (!f) { f = fopen(log, "w"); if (!f) return; setvbuf(f, nullptr, _IONBF, 0); }
	static const char *V[] = { "", "Chem_", "Slth_", "Demo_" };
	static const char *N[] = { "MgSchuetze", "Moerser", "Loewe", "Sprueher", "Giftwerfer", "Skorpion", "Scharfschuetze", "Schatten", "Phantom", "Grenadier", "Fasslaeufer", "Sprengmeister" };
	static const char *A[] = { "Rebel", "TunnelDefender", "Terrorist", "JarmenKell", "Hijacker", "Saboteur", "Worker", "StingerSoldier", "AngryMobNexus" };
	static const char *Z1[] = { "AmericaInfantryRanger", "AmericaBarracks", "AmericaInfantryRanger", "AmericaInfantryRanger", "AmericaInfantryRanger", "AmericaInfantryRanger", "AmericaInfantryRanger", "AmericaInfantryRanger", "AmericaInfantryRanger", "AmericaTankCrusader", "AmericaBarracks", "AmericaTankCrusader" };
	static const char *Z2[] = { "", "AmericaTankCrusader", "AmericaTankCrusader", "", "AmericaInfantryRanger", "AmericaInfantryRanger", "", "Slth_GLAInfantryRebel", "AmericaTankCrusader", "AmericaInfantryRanger", "", "AmericaBarracks" };
	static ObjectID kas[4], u[12], z[12]; static Player *p = nullptr, *g = nullptr; const UnsignedInt b = TheGameLogic->getFrame(); AsciiString n;
	if (b == 30)
	{
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue; if (q->getSide().compareNoCase("Civilian") == 0) g = q; else if (q->getPlayerType() == PLAYER_HUMAN && !p && q->getSide().compareNoCase("Observer") != 0) p = q; }
		if (!p || !g) { fprintf(f, "KEINE SPIELER\n"); return; }
		p->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(p, ENEMIES); p->getMoney()->deposit(200000);
		if (getenv("ZH_INF_WUSEL")) { for (Int i = 0; i < 400; ++i) { n.format("%sGLAInfantry%s", V[i % 4], A[(i / 4) % 4 == 3 ? 6 : (i / 4) % 4]); zhNeu(n.str(), p, 1000.f + 14.f * (i % 25), 1200.f + 14.f * (i / 25), 0.7f); } return; }
		for (Int v = 0; v < 4; ++v)
		{
			static const char *G[] = { "GLABarracks", "GLAArmsDealer", "GLAPalace" };
			for (Int k = 0; k < 3; ++k) { n.format("%s%s", V[v], G[k]); Object *o = zhNeu(n.str(), p, 600.f + 420.f * v + 130.f * k, 900.f, -0.785f); if (o && !k) kas[v] = o->getID(); if (!o) fprintf(f, "FEHLT %s\n", n.str()); }
			for (Int k = 0; k < 9; ++k) { n.format("%sGLAInfantry%s", V[v], A[k]); if (TheThingFactory->findTemplate(n, FALSE)) zhNeu(n.str(), p, 1000.f + (k == 8 ? 230.f : 24.f * k), 1205.f - 30.f * v, -1.2f); }
		}
		for (Int i = 0; i < 12; ++i) { n.format("%sJudgementGlaInf%s", V[i / 3], N[i]); Object *o = zhNeu(n.str(), p, 1000.f + 26.f * i, 1245.f, -1.2f); fprintf(f, "PARADE %s %s\n", n.str(), o ? "da" : "FEHLT"); }
	}
	static ObjectID rad[28], rei[28], fah[4], bau[4]; static std::vector<ObjectID> tot;
	if (p && g && getenv("ZH_INF_SZENE")) // Motorraeder, Fahne hissen, Stinger-Stellung, Sterben
	{
		if (b == 30)
		{
			if (const UpgradeTemplate *t = TheUpgradeCenter->findUpgrade("Upgrade_InfantryCaptureBuilding")) p->addUpgrade(t, UPGRADE_STATUS_COMPLETE);
			for (Int v = 0; v < 4; ++v)
			{
				for (Int k = 0; k < 7; ++k) { n.format("%sGLAVehicleCombatBike", V[v]); Object *o = zhNeu(n.str(), p, 1000.f + 30.f * k, 1500.f - 32.f * v, -1.2f); rad[v * 7 + k] = o ? o->getID() : INVALID_ID; n.format("%sGLAInfantry%s", V[v], A[k]); Object *q = TheThingFactory->findTemplate(n, FALSE) ? zhNeu(n.str(), p, 1000.f + 30.f * k, 1490.f - 32.f * v, -1.2f) : nullptr; rei[v * 7 + k] = q ? q->getID() : INVALID_ID; }
				Object *h = zhNeu("AmericaBarracks", g, 1000.f + 160.f * v, 1750.f, 0.f); bau[v] = h ? h->getID() : INVALID_ID; n.format("%sGLAInfantryRebel", V[v]); Object *o = zhNeu(n.str(), p, 1000.f + 160.f * v, 1690.f, 1.57f); fah[v] = o ? o->getID() : INVALID_ID;
				n.format("%sGLAStingerSite", V[v]); if (!zhNeu(n.str(), p, 1000.f + 70.f * v, 1330.f, -1.2f)) fprintf(f, "FEHLT %s\n", n.str());
				for (Int k = 0; k < 8; ++k) { if (k < 5) n.format("%sGLAInfantry%s", V[v], A[k]); else n.format("%sJudgementGlaInf%s", V[v], N[v * 3 + k - 5]); if (TheThingFactory->findTemplate(n, FALSE)) if (Object *q = zhNeu(n.str(), p, 1400.f + 24.f * k, 1330.f - 30.f * v, -1.2f)) tot.push_back(q->getID()); }
			}
		}
		if (b == 40) for (Int i = 0; i < 28; ++i) { Object *o = TheGameLogic->findObjectByID(rei[i]), *q = TheGameLogic->findObjectByID(rad[i]); if (o && q && o->getAI()) o->getAI()->aiEnter(q, CMD_FROM_PLAYER); }
		if (b == 40) for (Int v = 0; v < 4; ++v) { Object *o = TheGameLogic->findObjectByID(fah[v]), *q = TheGameLogic->findObjectByID(bau[v]); if (o && q) o->doSpecialPowerAtObject(TheSpecialPowerStore->findSpecialPowerTemplate("SpecialAbilityRebelCaptureBuilding"), q, COMMAND_FIRED_BY_SCRIPT); }
		if (b == 300) for (size_t i = 0; i < tot.size(); ++i) if (Object *o = TheGameLogic->findObjectByID(tot[i])) o->kill();
		if (b == 290 || b == 900) { for (Int i = 0; i < 28; ++i) if (Object *q = TheGameLogic->findObjectByID(rad[i])) fprintf(f, "%u RAD %s mit %s\n", b, q->getTemplate()->getName().str(), q->getContain() && q->getContain()->getContainCount() ? (*q->getContain()->getContainedItemsList()->begin())->getTemplate()->getName().str() : "-"); for (Int v = 0; v < 4; ++v) if (Object *q = TheGameLogic->findObjectByID(bau[v])) fprintf(f, "%u GEBAEUDE %d erobert %d\n", b, v, (int)(q->getControllingPlayer() == p)); }
	}
	if (!p || !g || getenv("ZH_INF_WUSEL")) return;
	if (b == 3000) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (strstr(o->getTemplate()->getName().str(), "JudgementGlaInf")) TheGameLogic->destroyObject(o);
	if (b == 3720) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (strstr(o->getTemplate()->getName().str(), "JudgementGlaInf")) fprintf(f, "%u GEBAUT %s\n", b, o->getTemplate()->getName().str());
	if (b == 40 || b == 3010) for (Int i = b == 40 ? 0 : 2; i < 12; i += b == 40 ? 1 : 3)
	{
		Object *o = TheGameLogic->findObjectByID(kas[i / 3]); if (!o) continue; n.format("%sJudgementGlaInf%s", V[i / 3], N[i]); const ThingTemplate *t = TheThingFactory->findTemplate(n, FALSE); if (!t) continue; ProductionUpdateInterface *pu = o->getProductionUpdateInterface();
		fprintf(f, "%u Auftrag %s baubar %d angenommen %d Preis %d\n", b, n.str(), (int)TheBuildAssistant->canMakeUnit(o, t), (int)pu->queueCreateUnit(t, pu->requestUniqueUnitID()), t->calcCostToBuild(p));
	}
	if (b == 1000 || b == 1600) for (Int i = 0; i < 12; ++i)
	{
		const char *Z = b == 1000 ? Z1[i] : Z2[i]; if (Object *q = TheGameLogic->findObjectByID(z[i])) TheGameLogic->destroyObject(q); z[i] = INVALID_ID; if (!*Z) continue;
		const Real x = 480.f + 125.f * i;
		if (b == 1000) { n.format("%sJudgementGlaInf%s", V[i / 3], N[i]); Object *o = zhNeu(n.str(), p, x, 1500.f, 1.57f); u[i] = o ? o->getID() : INVALID_ID; }
		Object *q = zhNeu(Z, g, x, i == 7 && b == 1600 ? 1570.f : 1600.f, 0.f); if (q) { z[i] = q->getID(); if (!q->isKindOf(KINDOF_STRUCTURE)) q->setDisabled(DISABLED_HELD); }
	}
	if (b == 1610) for (Int i = 0; i < 12; ++i) if (Object *o = TheGameLogic->findObjectByID(u[i])) o->attemptHealing(9999.f, nullptr);
	if (b == 1010 || b == 1610) for (Int i = 0; i < 12; ++i)
	{
		Object *o = TheGameLogic->findObjectByID(u[i]), *q = TheGameLogic->findObjectByID(z[i]); if (!o || !q || !o->getAI()) continue;
		if (b == 1610 && (i == 2 || i == 5 || i == 8)) o->setWeaponLock(SECONDARY_WEAPON, LOCKED_TEMPORARILY);
		if (b == 1610 && i == 11) o->doSpecialPowerAtObject(TheSpecialPowerStore->findSpecialPowerTemplate("Demo_SpecialAbilityDemoKellTimedCharges"), q, COMMAND_FIRED_BY_SCRIPT);
		else o->getAI()->aiAttackObject(q, NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER);
	}
	static ObjectID haus = INVALID_ID, hw = INVALID_ID; // Kanister raeumen besetzte Gebaeude
	if (b == 1950) { Object *h = zhNeu("AmericanShop01", g, 980.f, 1850.f, 0.f), *w = zhNeu("Chem_JudgementGlaInfGiftwerfer", p, 980.f, 1730.f, 1.57f); if (h && w) { haus = h->getID(); hw = w->getID(); for (Int i = 0; i < 5; ++i) if (Object *q = zhNeu("GLAInfantryRebel", g, 960.f + 10.f * i, 1800.f, 0.f)) if (h->getContain()->isValidContainerFor(q, TRUE)) h->getContain()->addToContain(q); } }
	if (b == 1960) { Object *h = TheGameLogic->findObjectByID(haus), *w = TheGameLogic->findObjectByID(hw); if (h && w) w->getAI()->aiAttackObject(h, NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER); }
	if (b >= 1960 && b < 2500 && b % 60 == 0) { Object *h = TheGameLogic->findObjectByID(haus), *w = TheGameLogic->findObjectByID(hw); fprintf(f, "%u HAUS Besatzung %d Werfer %s\n", b, h ? (int)h->getContain()->getContainCount() : -1, w ? "lebt" : "weg"); }
	if (b == 1900) if (Object *o = TheGameLogic->findObjectByID(u[8])) { Object *q = zhNeu("AmericaBarracks", g, 480.f + 125.f * 8, 1650.f, 0.f); if (q) { z[8] = q->getID(); o->doSpecialPowerAtObject(TheSpecialPowerStore->findSpecialPowerTemplate("Demo_SpecialAbilityKellRemoteCharges"), q, COMMAND_FIRED_BY_SCRIPT); } }
	if (b == 2250) if (Object *o = TheGameLogic->findObjectByID(u[8])) o->doSpecialPower(TheSpecialPowerStore->findSpecialPowerTemplate("Demo_SpecialAbilityKellRemoteCharges"), COMMAND_FIRED_BY_SCRIPT);
	if (b == 2300) { static const char *U[] = { "Upgrade_GLAAPBullets", "Upgrade_GLAAPRockets", "Chem_Upgrade_GLAAnthraxGamma", "Demo_Upgrade_SuicideBomb", "Upgrade_GLACamouflage" }; for (Int i = 0; i < 5; ++i) if (const UpgradeTemplate *t = TheUpgradeCenter->findUpgrade(U[i])) p->addUpgrade(t, UPGRADE_STATUS_COMPLETE); else fprintf(f, "FEHLT %s\n", U[i]); }
	if (b == 2310) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (strstr(o->getTemplate()->getName().str(), "JudgementGlaInf") && o->getPosition()->y > 1240.f && o->getPosition()->y < 1250.f)
	{
		fprintf(f, "AUFGERUESTET %s Leiste %s", o->getTemplate()->getName().str(), o->getCommandSetString().str()); for (Int k = 0; k < 3; ++k) if (Weapon *w = o->getWeaponInWeaponSlot((WeaponSlotType)k)) fprintf(f, " %d:%s %.0f", k, w->getName().str(), w->getPrimaryDamageRadius(o)); fprintf(f, " Bonus %d getarnt %d\n", (int)o->testWeaponBonusCondition(WEAPONBONUSCONDITION_PLAYER_UPGRADE), (int)o->testStatus(OBJECT_STATUS_STEALTHED));
	}
	if (b >= 1000 && b % 20 == 0 && b < 3300) for (Int i = 0; i < 12; ++i)
	{
		Object *o = TheGameLogic->findObjectByID(u[i]), *q = TheGameLogic->findObjectByID(z[i]); if (!o && !q) continue; Weapon *w = o ? o->getCurrentWeapon() : nullptr;
		fprintf(f, "%u %s %s L%.0f Ziel %.0f %s M%d%s%s Zwei %d Zielentdeckt %d fahrerlos %d\n", b, N[i], o ? "lebt" : "weg", o ? o->getBodyModule()->getHealth() : 0.f, q ? q->getBodyModule()->getHealth() : -1.f, w ? w->getName().str() : "-", w ? (int)w->getRemainingAmmo() : -1, o && o->testStatus(OBJECT_STATUS_STEALTHED) ? " getarnt" : "", o && o->testStatus(OBJECT_STATUS_IS_ATTACKING) ? " greift an" : "", o && o->getWeaponInWeaponSlot(SECONDARY_WEAPON) ? (int)o->getWeaponInWeaponSlot(SECONDARY_WEAPON)->getRemainingAmmo() : -1, q ? (int)q->testStatus(OBJECT_STATUS_DETECTED) : 0, q ? (int)q->isDisabledByType(DISABLED_UNMANNED) : 0);
	}
}
void GameLogic::update()
{
''')
r('strstr(n, "Fass") && !strstr(n, "bomber")', 'strstr(n, "Fass") && !strstr(n, "Fasslaeufer") && !strstr(n, "bomber")')
r('	if (b == 1) for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q', r'''	if (b == 4000 && getenv("ZH_GLA_KI")) // Palast und Geld fuer die KI: Kommandos sehen
	{
		std::map<Player *, Coord3D> wo; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) { const char *n = o->getTemplate()->getName().str(); if (strstr(n, "GLABarracks") && o->getControllingPlayer()->getPlayerType() == PLAYER_COMPUTER) wo[o->getControllingPlayer()] = *o->getPosition(); }
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (!wo.count(q)) continue; const AsciiString s = q->getSide(); AsciiString n; n.format("%sGLAPalace", s == "GLAToxinGeneral" ? "Chem_" : s == "GLAStealthGeneral" ? "Slth_" : s == "GLADemolitionGeneral" ? "Demo_" : ""); zhNeu(n.str(), q, wo[q].x - 110.f, wo[q].y + 110.f, 0.f); q->getMoney()->deposit(30000); fprintf(f, "%u PALAST %s Spieler %d\n", b, n.str(), i); }
	}
	if (b == 1) for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q''')
r('	zhGla(); // TEST-ONLY\n', '	zhGla(); // TEST-ONLY\n	zhInf(); // TEST-ONLY\n')
open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
# Zeit fuer die Figuren (Skins) je Bild: ZH_INF_ZEIT=<Datei>
p = repo + '/Core/Libraries/Source/WWVegas/WW3D2/meshrenderer.cpp'
s = open(p, 'rb').read().decode('latin-1'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
r('/** Deforms a skin and writes', """// TEST-ONLY
#include <windows.h>
#include <stdlib.h>
static double zhT() { static LARGE_INTEGER f; if (!f.QuadPart) QueryPerformanceFrequency(&f); LARGE_INTEGER t; QueryPerformanceCounter(&t); return t.QuadPart * 1000.0 / f.QuadPart; }
static double zhSchreib = 0, zhGanz = 0; static unsigned zhEcken = 0, zhNetze = 0, zhAufrufe = 0;
static void zhZeit()
{
	static const char *d = getenv("ZH_INF_ZEIT"); static FILE *f = nullptr; static unsigned bild = 0, bilder = 0; static double start = 0; if (!d) return;
	if (WW3D::Get_Frame_Count() == bild) return; bild = WW3D::Get_Frame_Count(); if (++bilder % 100) return; if (!f) f = fopen(d, "w"); const double t = zhT();
	fprintf(f, "Bild %.2f ms, Skins ganz %.2f, davon schreiben %.2f, Ecken %u, Netze %u, Aufrufe %u\\n", (t - start) / 100, zhGanz / 100, zhSchreib / 100, zhEcken / 100, zhNetze / 100, zhAufrufe / 100); fflush(f);
	start = t; zhGanz = zhSchreib = 0; zhEcken = zhNetze = zhAufrufe = 0;
}
struct ZhGanz { double t = zhT(); ~ZhGanz() { zhGanz += zhT() - t; ++zhAufrufe; zhZeit(); } };

/** Deforms a skin and writes""")
r('	AnythingToRender=false;\n\n	Renderer::Set_Vertex_Buffer(nullptr);	// Free up the reference to the current vertex buffer\n														// (in case it is the dynamic, which may have to be resized)\n\n	//', '	AnythingToRender=false;\n	ZhGanz zhGanzesRendern;\n\n	Renderer::Set_Vertex_Buffer(nullptr);	// Free up the reference to the current vertex buffer\n														// (in case it is the dynamic, which may have to be resized)\n\n	//')
r('				Write_Deformed_Skin(dest_verts+vertex_offset,', '				const double zht = zhT(); zhEcken += mesh_vertex_count; ++zhNetze;\n				Write_Deformed_Skin(dest_verts+vertex_offset,')
r('mesh_vertex_count, mesh->Get_Container()->Get_HTree());\n\n', 'mesh_vertex_count, mesh->Get_Container()->Get_HTree());\n				zhSchreib += zhT() - zht;\n\n')
open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
print('GLA-Infanterie-Test eingespielt')
