# TEST-ONLY Pruefszene Kuppel (General Mercer: Aegis-Kuppel, 2026-12-23). Nie committen.
#   python kuppel-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Start: ZH_FAHR_KARTE=<Karte> ZH_KUPPEL=<ausgabe.txt> ZH_KUPPEL_ART=<art> generalszh.exe -mute -headless
# Arten: normal (Panzer, Flak, Scud-Werfer, MiG, Durchfahrt, Landung innen), waffen (22 Waffenarten auf die Kaserne, jeder Treffer mit Schuetze),
#        ausloeser (DomeSpecialPower: Sperrzone, Nebel, Wartezeit, 45 s; mit Mercers Kuppelgenerator oder kuppel-testgebaeude.py; die Liste nennt Gebaeude, die offen stehen),
#        atom, mirv, zwei (zweite Atomrakete 20 Bilder spaeter), scud, strahl, moab, daisy, emp, teppich, artillerie. ZH_KUPPEL_NEBEN=<x>: Ziel daneben.
# Kuppel (Radius 150) erscheint in Bild 100 fuer Mercer (USA); mit ZH_KUPPEL_OHNE=1 erscheint keine (Gegenprobe).
# ZH_KUPPEL_OFFEN=1: statt der Aegis-Kuppel das Gebaeude JudgementMercerSchildkuppel in der Mitte (Szene 700 Bilder spaeter); dazu Art offen
#        (Dauerbeschuss, Bruch und Wiederkehr, Hineinlaufen, Hinausschiessen, von selbst angreifen, Strom weg, Verkauf).
# Bild: [ZH_KUPPEL_ZOOM=1] [ZH_KUPPEL_WINKEL=<Bogenmass>] [ZH_KUPPEL_BLICK=<y neben der Mitte>], Fenster mit -captureFrames.
# ZH_KUPPEL_SPUR=<datei>: jedes Bild Zufallsstand und alle Einheiten. ZH_KUPPEL_LISTE=<datei>: ab Bild 201 bis 421 (Laden), anders mit ZH_KUPPEL_VON/BIS.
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Kuppel
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/ContainModule.h"
#include "GameClient/Drawable.h"
#include "Common/SpecialPower.h"
#include "GameLogic/ObjectCreationList.h"
#include "Common/ActionManager.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameClient/View.h"
#include "Common/Energy.h"
#include "Common/BuildAssistant.h"
#include <cstdio>
#include <cstdlib>
#include <string>
#include <algorithm>
static FILE *s_kuOut = nullptr;
struct KuPruef { ObjectID id; const char *name; Bool draussen; Real tiefste; };
static std::vector<KuPruef> s_ku;
static Coord3D s_kuMitte;
static Object *kuObjekt(const char *kurz, const char *name, Player *p, Real x, Real y, Bool draussen, Real hoch = 0)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(name);
	if (!t) { fprintf(s_kuOut, "FEHLT %s\n", name); return nullptr; }
	Object *o = TheThingFactory->newObject(t, p->getDefaultTeam());
	Coord3D pos; pos.set(s_kuMitte.x + x, s_kuMitte.y + y, 0); pos.z = TheTerrainLogic->getGroundHeight(pos.x, pos.y) + hoch; o->setPosition(&pos);
	if (kurz) s_ku.push_back({ o->getID(), kurz, draussen, 9999.0f });
	return o;
}
static Real kuAbstand(const Object *o) { const Coord3D *p = o->getPosition(); return WWMath::Sqrtf(sqr(p->x - s_kuMitte.x) + sqr(p->y - s_kuMitte.y)); }
static void kuListe(const char *was)
{
	fprintf(s_kuOut, "%u == %s, Kuppeln %d", TheGameLogic->getFrame(), was, (Int)TheDomes->getDomes().size());
	for (const Dome& d : TheDomes->getDomes()) fprintf(s_kuOut, " [%u drin %d, Brecher %d bis %u]", d.id, (Int)d.inside.size(), (Int)d.breaker, d.breakFrame);
	fprintf(s_kuOut, "\n");
	for (const KuPruef& u : s_ku)
	{
		Object *o = TheGameLogic->findObjectByID(u.id);
		if (!o || o->isEffectivelyDead()) { fprintf(s_kuOut, "   %-22s tot%s\n", u.name, ""); continue; }
		fprintf(s_kuOut, "   %-22s Leben %7.1f/%7.1f  Abstand %6.1f  (kleinster %6.1f)  hoch %5.1f%s\n", u.name, o->getBodyModule()->getHealth(), o->getBodyModule()->getMaxHealth(), kuAbstand(o), u.tiefste, o->getHeightAboveTerrain(), o->isDisabled() ? " LAHMGELEGT" : "");
	}
}
static Object *kuFinde(const char *name) { for (const KuPruef& u : s_ku) if (!strcmp(u.name, name)) return TheGameLogic->findObjectByID(u.id); return nullptr; }
static void kuGreifAn(const char *wer, const char *wen) { Object *o = kuFinde(wer), *z = kuFinde(wen); if (o && z && o->getAI()) o->getAI()->aiAttackObject(z, 9999, CMD_FROM_PLAYER); else fprintf(s_kuOut, "KEIN ANGRIFF %s\n", wer); }
static void kuGehe(const char *wer, Real x, Real y) { Object *o = kuFinde(wer); Coord3D z; z.set(s_kuMitte.x + x, s_kuMitte.y + y, 0); z.z = TheTerrainLogic->getGroundHeight(z.x, z.y); if (o && o->getAI()) o->getAI()->aiMoveToPosition(&z, CMD_FROM_PLAYER); }
static void kuUpdate()
{
	static const Bool offen = getenv("ZH_KUPPEL_OFFEN") != nullptr;
	UnsignedInt b = TheGameLogic->getFrame();
	if (const char *liste = getenv("ZH_KUPPEL_LISTE")) if (static const UnsignedInt von = getenv("ZH_KUPPEL_VON") ? atoi(getenv("ZH_KUPPEL_VON")) : 200, bis = getenv("ZH_KUPPEL_BIS") ? atoi(getenv("ZH_KUPPEL_BIS")) : 421; TheGameLogic->isInGame() && b > von && b <= bis)
	{
		static FILE *f = fopen(liste, "w");
		fprintf(f, "%u Kuppeln %d drin %d\n", b, (Int)TheDomes->getDomes().size(), TheDomes->getDomes().empty() ? 0 : (Int)TheDomes->getDomes()[0].inside.size());
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->isKindOf(KINDOF_VEHICLE) || o->isKindOf(KINDOF_FS_BASE_DEFENSE) || o->isKindOf(KINDOF_INFANTRY))
			fprintf(f, "%u %d %s L%.1f %.1f %.1f\n", b, (Int)o->getID(), o->getTemplate()->getName().str(), o->getBodyModule()->getHealth(), o->getPosition()->x, o->getPosition()->y);
		for (const Dome& d : TheDomes->getDomes()) fprintf(f, "%u Kuppel %u Kraft %.3f\n", b, d.id, d.strength);
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getDrawable() && o->getDrawable()->getModelConditionFlags().test(MODELCONDITION_DEPLOYED)) fprintf(f, "%u offen %d %s\n", b, (Int)o->getID(), o->getTemplate()->getName().str());
		if (b == bis) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	}
	static const char *out = getenv("ZH_KUPPEL");
	if (const char *spur0 = getenv("ZH_KUPPEL_SPUR0")) if (TheGameLogic->isInGame() && b <= 2000)
	{
		static FILE *f0 = fopen(spur0, "w"); Int n = 0; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) ++n;
		fprintf(f0, "%u z%08x Objekte %d\n", b, GetGameLogicRandomSeedCRC(), n); fflush(f0);
	}
	static const char *art = getenv("ZH_KUPPEL_ART") ? getenv("ZH_KUPPEL_ART") : "normal";
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	static Player *a = nullptr, *g = nullptr;
	const Bool normal = !strcmp(art, "normal"), waffen = !strcmp(art, "waffen");
	static const char *const ring[] = { "Lazr_AmericaTankCrusader", "AmericaVehicleTomahawk", "ChinaTankDragon", "ChinaVehicleInfernoCannon", "ChinaVehicleNukeLauncher", "GLAVehicleToxinTruck",
		"GLAVehicleRocketBuggy", "AmericaInfantryPathfinder", "ChinaTankOverlord", "ChinaTankGattling", "AmericaVehicleComanche", "AmericaJetAurora", "AmericaJetRaptor", "AmericaJetStealthFighter",
		"ChinaVehicleHelix", "GLAInfantryTunnelDefender", "GLAInfantryJarmenKell", "AmericaInfantryColonelBurton", "ChinaInfantryTankHunter", "ChinaInfantryHacker", "AmericaVehicleMicrowave", "ChinaInfantryBlackLotus" };
	const Int RING = sizeof(ring) / sizeof(ring[0]);
	if (b == 30)
	{
		s_kuOut = fopen(out, "w"); setvbuf(s_kuOut, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		if (!a || !g || !w) { fprintf(s_kuOut, "Szene fehlt\n"); TheGameEngine->setQuitting(TRUE); return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); s_kuMitte = *w->getLocation(); s_kuMitte.x += 60;
	}
	if (b < 30 || !s_kuOut) return;
	const Bool bild = TheTacticalView && !TheGlobalData->m_headless;
	if (b == 32) ThePlayerList->setLocalPlayer(a);
	static ObjectID gen = INVALID_ID; Object *generator = TheGameLogic->findObjectByID(gen);
	if (offen)
	{
		if (b == 35) { for (Int i = 0; i < 8; ++i) kuObjekt(nullptr, "AmericaPowerPlant", a, 900 + 90 * (i % 4), 700 + 90 * (i / 4), FALSE); gen = kuObjekt("M Generator", "JudgementMercerSchildkuppel", a, 0, 0, FALSE)->getID(); }
		static Int war = 0; Int ist = 0; Real kraft = 0, voll = 0; for (const Dome& d : TheDomes->getDomes()) if (d.isOpen() && !d.isDown()) { ist = (Int)d.id; kraft = d.strength; voll = d.maxStrength; }
		if (ist != war || b % 150 == 0) { fprintf(s_kuOut, "%u offene Kuppel %d Kraft %.0f / %.0f\n", b, ist, kraft, voll); war = ist; }
		if (b > 40) { if (b < 740) return; b -= 700; }
	}
	if (bild) { if (const char *zoom = getenv("ZH_KUPPEL_ZOOM")) TheTacticalView->setZoom((Real)atof(zoom)); if (const char *w = getenv("ZH_KUPPEL_WINKEL")) TheTacticalView->setAngle((Real)atof(w)); Coord3D k = s_kuMitte; if (const char *y = getenv("ZH_KUPPEL_BLICK")) k.y += (Real)atof(y); TheTacticalView->lookAt(&k); }
	if (b == 60)
	{
		if (waffen)
		{
			for (Int i = 0; i < RING; ++i)
			{
				const Real w = 6.2831853f * i / RING; const Bool luft = i >= 10 && i <= 14; const Real r = luft ? 420.0f : 205.0f;
				kuObjekt(ring[i], ring[i], g, r * cosf(w), r * sinf(w), !luft, luft ? 100.0f : 0.0f);
			}
		}
		else { kuObjekt("M Patriot", "AmericaPatriotBattery", a, -60, 0, FALSE); kuObjekt("M Crusader", "AmericaTankCrusader", a, 20, -20, FALSE); kuObjekt("M Ranger", "AmericaInfantryRanger", a, 60, 20, FALSE); }
		kuObjekt("M Kaserne", "AmericaBarracks", a, 0, waffen ? (offen ? 60 : 0) : 70, FALSE);
		for (Int i = 0; i < 4; ++i) { kuObjekt(nullptr, "AmericaPowerPlant", a, 900 + 90 * i, 900, FALSE); kuObjekt(nullptr, "ChinaPowerPlant", g, 900 + 90 * i, 1050, FALSE); }
		if (normal)
		{
			kuObjekt("G innen Skorpion", "GLATankScorpion", g, 90, -60, FALSE);
			kuObjekt("G Skorpion", "GLATankScorpion", g, -250, 0, TRUE); kuObjekt("G Flak", "GLAVehicleQuadCannon", g, 0, 250, TRUE); kuObjekt("G Scud-Werfer", "GLAVehicleScudLauncher", g, 330, 60, TRUE);
			kuObjekt("G Rebell zur Mitte", "GLAInfantryRebel", g, -230, -90, TRUE); kuObjekt("G Durchfahrt", "GLATankMarauder", g, -230, -40, TRUE); kuObjekt("G MiG", "ChinaJetMIG", g, 600, -300, FALSE, 100);
			kuObjekt("G Bombenauto", "GLAVehicleBombTruck", g, 0, -260, TRUE); kuObjekt("G Terrorist", "GLAInfantryTerrorist", g, 100, -220, TRUE); kuObjekt("G Lotus", "ChinaInfantryBlackLotus", g, 200, 100, TRUE);
			kuGehe("G Durchfahrt", 280, -40);
		}
	}
	if (b == 100 && !offen && !getenv("ZH_KUPPEL_OHNE") && strcmp(art, "ausloeser")) { TheDomes->create(a, &s_kuMitte, 150.0f, 1000); }
	if (b == 101) kuListe("Kuppel steht");
	if (!strcmp(art, "offen"))
	{
		static ObjectID schuss[10]; Object *k = kuFinde("M Kaserne");
		auto kampf = [&](const char *t, Player *p, Real x, Real y, Bool greif) { Object *o = kuObjekt(nullptr, t, p, x, y, TRUE); if (greif && o->getAI()) o->getAI()->aiAttackObject(k, 9999, CMD_FROM_PLAYER); return o->getID(); };
		auto weg = [&]() { for (ObjectID& i : schuss) { if (Object *o = TheGameLogic->findObjectByID(i)) TheGameLogic->destroyObject(o); i = INVALID_ID; } };
		auto stand = [&](const char *was) { fprintf(s_kuOut, "%u %-34s Kaserne %.0f\n", b, was, k ? k->getBodyModule()->getHealth() : -1.0f); };
		if (b == 105) { k->getBodyModule()->setMaxHealth(100000, FULLY_HEAL); stand("vor dem Dauerbeschuss"); for (Int i = 0; i < 10; ++i) schuss[i] = kampf("ChinaTankBattleMaster", g, 210.0f * cosf(0.6283f * i), 210.0f * sinf(0.6283f * i), TRUE); }
		if (b == 105 || b > 105 && b < 1500) { static Bool da = TRUE; const Bool jetzt = !TheDomes->getDomes().empty(); if (da && !jetzt) stand("KUPPEL GEBROCHEN"); if (!da && jetzt) stand("KUPPEL WIEDER DA"); da = jetzt; }
		if (b == 800) { stand("Beschuss endet"); weg(); }
		if (b == 1500) { stand("vor dem Hineinlaufen"); for (Int i = 0; i < 4; ++i) schuss[i] = kampf("ChinaTankBattleMaster", g, 270, -100.0f + 40.0f * i, FALSE); }
		if (b == 1505) for (Int i = 0; i < 4; ++i) if (Object *o = TheGameLogic->findObjectByID(schuss[i])) { Coord3D z = s_kuMitte; z.x += 100; z.y += -90 + 35 * i; o->getAI()->aiMoveToPosition(&z, CMD_FROM_PLAYER); }
		if (b == 1900) { for (Int i = 0; i < 4; ++i) if (Object *o = TheGameLogic->findObjectByID(schuss[i])) { fprintf(s_kuOut, "%u Panzer innen, Abstand %.0f\n", b, kuAbstand(o)); o->getAI()->aiAttackObject(k, 9999, CMD_FROM_PLAYER); } }
		static Real tief = 1e9f; if (b > 1900 && b <= 2050) tief = min(tief, k->getBodyModule()->getHealth()); if (b == 2050) fprintf(s_kuOut, "%u tiefster Stand der Kaserne %.0f\n", b, tief);
		if (b == 2050) { stand("nach 5 s Schuessen von innen"); weg(); schuss[0] = kampf("GLATankScorpion", g, 230, 0, FALSE); if (Object *z = TheGameLogic->findObjectByID(schuss[0])) { z->getBodyModule()->setMaxHealth(20000, FULLY_HEAL); z->setDisabled(DISABLED_HELD); schuss[1] = kampf("JudgementMercerVanguard", a, 90, 0, FALSE); } }
		if (b == 2055) if (Object *o = TheGameLogic->findObjectByID(schuss[1])) o->getAI()->aiAttackObject(TheGameLogic->findObjectByID(schuss[0]), 9999, CMD_FROM_PLAYER);
		if (b == 2250) { if (Object *o = TheGameLogic->findObjectByID(schuss[0])) fprintf(s_kuOut, "%u Vanguard von innen: Ziel %.0f / 20000\n", b, o->getBodyModule()->getHealth()); weg(); }
		if (b == 2260) { stand("Gegner ohne Befehl davor"); for (Int i = 0; i < 3; ++i) schuss[i] = kampf("ChinaTankBattleMaster", g, 190, -40.0f + 40.0f * i, FALSE); }
		if (b == 2500) { Real kraft = 0; for (const Dome& d : TheDomes->getDomes()) kraft = d.strength; fprintf(s_kuOut, "%u greifen von selbst an: Kraft %.0f\n", b, kraft); weg(); }
		if (b == 2700) { stand("Strom weg"); schuss[0] = kampf("AmericaPowerPlant", a, 700, 700, FALSE); for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == a && o->isKindOf(KINDOF_FS_POWER)) o->setDisabledUntil(DISABLED_HACKED, 740 + 2900); a->getEnergy()->setPowerSabotagedTillFrame(700 + 2900); }
		if (b == 3500 && generator) { stand("Verkauf"); TheBuildAssistant->sellObject(generator); }
		if (b == 3510) fprintf(s_kuOut, "%u Kuppeln nach dem Verkauf %d\n", b, (Int)TheDomes->getDomes().size());
	}
	if (normal)
	{
		if (b == 105) { kuGreifAn("G Skorpion", "M Patriot"); kuGreifAn("G Flak", "M Kaserne"); kuGreifAn("G Scud-Werfer", "M Kaserne"); kuGreifAn("G MiG", "M Kaserne"); kuGreifAn("G innen Skorpion", "M Crusader"); kuGreifAn("G Bombenauto", "M Crusader"); kuGreifAn("G Terrorist", "M Crusader"); kuGehe("G Rebell zur Mitte", 0, 0); }
		if (b == 300) { kuObjekt("G gelandet in Mitte", "GLAInfantryRebel", g, 5, 0, FALSE); kuObjekt("G gelandeter Panzer", "GLATankScorpion", g, -20, -90, FALSE); }
		if (b == 400) if (Object *o = kuFinde("G Skorpion")) kuGreifAn("M Crusader", "G Skorpion");
		if (b == 700) kuGehe("G innen Skorpion", 260, -160);
		if (b == 900) kuGehe("G innen Skorpion", 0, -60);
	}
	else if (waffen)
	{
		Object *k = kuFinde("M Kaserne"); static Real leben = 0; static std::vector<std::string> gemeldet;
		if (b == 105) for (Int i = 0; i < RING; ++i) kuGreifAn(ring[i], "M Kaserne");
		if (b == 105) if (Object *h = kuFinde("ChinaInfantryHacker"))
		{
			const SpecialPowerTemplate *t = TheSpecialPowerStore->findSpecialPowerTemplate(AsciiString("SpecialAbilityHackerDisableBuilding")); SpecialPowerModuleInterface *m = t ? h->getSpecialPowerModule(t) : nullptr;
			fprintf(s_kuOut, "105 Hacker Modul %d\n", m != nullptr); if (m && k) m->doSpecialPowerAtObject(k, 0);
		}
		if (k && b > 101 && b % 50 == 0 && k->isDisabled()) fprintf(s_kuOut, "%u Kaserne LAHMGELEGT\n", b);
		if (k && !k->isEffectivelyDead())
		{
			const Real jetzt = k->getBodyModule()->getHealth();
			if (jetzt < leben - 0.01f)
			{
				const DamageInfo *di = k->getBodyModule()->getLastDamageInfo(); Object *q = di ? TheGameLogic->findObjectByID(di->in.m_sourceID) : nullptr; const std::string n = q ? q->getTemplate()->getName().str() : "?";
				if (std::find(gemeldet.begin(), gemeldet.end(), n) == gemeldet.end()) { gemeldet.push_back(n); fprintf(s_kuOut, "%u TREFFER %s %.1f\n", b, n.c_str(), leben - jetzt); }
				k->getBodyModule()->internalChangeHealth(leben - jetzt);	// bleibt stehen, damit alle drankommen
			}
			leben = k->getBodyModule()->getHealth();
		}
	}
	else if (!strcmp(art, "offen")) {}
	else if (!strcmp(art, "ausloeser"))
	{
		static Object *h = nullptr; static Player *v = nullptr; const SpecialPowerTemplate *t = TheSpecialPowerStore->findSpecialPowerTemplate(AsciiString("JudgementAegisDome"));
		if (b == 60)
		{
			for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (q != a && q != g && q->getDefaultTeam() && q->isPlayableSide() && !v) v = q; }
			h = kuObjekt("M Testgebaeude", TheThingFactory->findTemplate("JGKuppelTest", FALSE) ? "JGKuppelTest" : "JudgementMercerKuppelgenerator", a, -400, 0, FALSE); kuObjekt("G Zentrale", "GLACommandCenter", g, 500, 0, FALSE); kuObjekt("G Kaserne", "GLABarracks", g, 200, 330, FALSE);
			if (v) { v->setPlayerRelationship(a, ALLIES); a->setPlayerRelationship(v, ALLIES); kuObjekt("V Zentrale", "ChinaCommandCenter", v, 0, -400, FALSE); }
			fprintf(s_kuOut, "Verbuendeter %d\n", v != nullptr);
		}
		SpecialPowerModuleInterface *m = h && t ? h->getSpecialPowerModule(t) : nullptr;
		if (b == 90 || b == 110) for (Int k = 0; k < 2; ++k)
		{
			if (!m) { fprintf(s_kuOut, "KEIN MODUL %d %d\n", h != nullptr, t != nullptr); break; }
			if (b == 110) m->setReadyFrame(b); if (k == 1) break;
			static const struct { const char *was; Real x, y; } orte[] = { { "Mitte", 0, 0 }, { "gegnerische Zentrale", 500, 0 }, { "150 vor der Zentrale", 350, 0 }, { "240 davor", 260, 0 }, { "330 davor", 170, 0 }, { "gegnerische Kaserne", 200, 330 }, { "verbuendete Zentrale", 0, -400 }, { "im Nebel", 1500, 1500 }, { "neben der Karte", -9000, 0 } };
			for (const auto& o : orte) { Coord3D z; z.set(s_kuMitte.x + o.x, s_kuMitte.y + o.y, 0); fprintf(s_kuOut, "%u bereit %.2f %-22s erlaubt %d\n", b, m->getPercentReady(), o.was, TheActionManager->canDoSpecialPowerAtLocation(h, &z, CMD_FROM_PLAYER, t, nullptr, 0)); }
		}
		if (b == 111 && m) { m->doSpecialPowerAtLocation(&s_kuMitte, 0, 0); fprintf(s_kuOut, "111 ausgeloest, Kuppeln %d, bereit %.3f, wieder in %d Bildern\n", (Int)TheDomes->getDomes().size(), m->getPercentReady(), (Int)m->getReadyFrame() - (Int)b); }
		if (b == 112 && m) { m->doSpecialPowerAtLocation(&s_kuMitte, 0, 0); fprintf(s_kuOut, "112 nochmal, Kuppeln %d\n", (Int)TheDomes->getDomes().size()); }
	}
	else if (!strcmp(art, "moab"))
	{
		if (b == 60) kuObjekt("G Superwaffe", "AirF_AmericaCommandCenter", g, 1200, 300, TRUE);
		if (b == 110) { const ObjectCreationList *o = TheObjectCreationListStore->findObjectCreationList("SUPERWEAPON_MOAB"); Object *h = kuFinde("G Superwaffe"); fprintf(s_kuOut, "110 MOAB Modul %d\n", o != nullptr);
			Coord3D start = s_kuMitte; start.x += 900; start.z += 200; if (o && h) ObjectCreationList::create(o, h, &start, &s_kuMitte, 0.0f, 0); }
	}
	else if (b == 60 || b == 110 || b == 130)
	{
		struct Sw { const char *art, *haus, *kraft; };
		static const Sw sw[] = { { "atom", "ChinaNuclearMissileLauncher", "SuperweaponNeutronMissile" }, { "mirv", "Nuke_ChinaNuclearMissileLauncher", "JudgementSkyfireProtocol" }, { "zwei", "ChinaNuclearMissileLauncher", "SuperweaponNeutronMissile" }, { "scud", "GLAScudStorm", "SuperweaponScudStorm" }, { "strahl", "AmericaParticleCannonUplink", "SuperweaponParticleUplinkCannon" },
			{ "daisy", "AmericaCommandCenter", "SuperweaponDaisyCutter" }, { "emp", "ChinaCommandCenter", "SuperweaponEMPPulse" }, { "teppich", "ChinaCommandCenter", "Early_SuperweaponChinaCarpetBomb" }, { "artillerie", "ChinaCommandCenter", "SuperweaponArtilleryBarrage" } };
		for (const Sw& s : sw) if (!strcmp(s.art, art))
		{
			if (b == 60) { kuObjekt("G Superwaffe", s.haus, g, 1200, 300, TRUE); if (!strcmp(art, "zwei")) kuObjekt("G Superwaffe 2", s.haus, g, 1200, 500, TRUE); continue; }
			if (b == 130 && strcmp(art, "zwei")) continue;
			Object *haus = kuFinde(b == 130 ? "G Superwaffe 2" : "G Superwaffe"); const SpecialPowerTemplate *t = TheSpecialPowerStore->findSpecialPowerTemplate(AsciiString(s.kraft));
			Coord3D ziel = s_kuMitte; if (getenv("ZH_KUPPEL_NEBEN")) ziel.x += atof(getenv("ZH_KUPPEL_NEBEN")); ziel.z = TheTerrainLogic->getGroundHeight(ziel.x, ziel.y);
			SpecialPowerModuleInterface *mod = haus && t ? haus->getSpecialPowerModule(t) : nullptr;
			if (mod) mod->doSpecialPowerAtLocation(&ziel, 0, COMMAND_FIRED_BY_SCRIPT); fprintf(s_kuOut, "%u %s Modul %d\n", b, s.kraft, mod != nullptr);
		}
	}
	for (KuPruef& u : s_ku) if (Object *o = TheGameLogic->findObjectByID(u.id)) if (!o->isEffectivelyDead()) u.tiefste = min(u.tiefste, kuAbstand(o));
	static Int letzte = -1; Int jetzt = TheDomes->getDomes().empty() ? 0 : TheDomes->getDomes()[0].breaker != INVALID_ID ? 2 : 1;
	if (jetzt != letzte && b > 100) { kuListe(jetzt == 0 ? "KUPPEL WEG" : jetzt == 2 ? "KUPPEL FAENGT SUPERWAFFE" : "Kuppel ganz"); letzte = jetzt; }
	if (const char *spur = getenv("ZH_KUPPEL_SPUR"))
	{
		static FILE *f = fopen(spur, "w"); fprintf(f, "%u z%08x\n", b, GetGameLogicRandomSeedCRC());
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->isKindOf(KINDOF_VEHICLE) || o->isKindOf(KINDOF_FS_BASE_DEFENSE) || o->isKindOf(KINDOF_INFANTRY) || o->isKindOf(KINDOF_PROJECTILE))
			fprintf(f, "  %s %d Spieler %d L%.4f %.6f %.6f %.6f\n", o->getTemplate()->getName().str(), (Int)o->getID(), o->getControllingPlayer()->getPlayerIndex(), o->getBodyModule()->getHealth(), o->getPosition()->x, o->getPosition()->y, o->getPosition()->z);
		fflush(f);
	}
	if (b > 101 && b % 100 == 0 && strcmp(art, "offen")) kuListe("");
	if (b == (!strcmp(art, "offen") ? 3520u : normal || waffen ? 1200u : 2400u)) { fprintf(s_kuOut, "%u z%08x\n", b, GetGameLogicRandomSeedCRC()); fclose(s_kuOut); s_kuOut = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	kuUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
