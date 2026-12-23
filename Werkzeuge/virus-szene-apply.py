# TEST-ONLY Pruefszene Overlord-Virus (General Mercer, TakeoverSpecialPower, 2026-12-23). Nie committen.
#   python virus-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht die Judgement-Daten und kuppel-testgebaeude.py (beides mit -mod <Ordner>).
# Start: ZH_FAHR_KARTE=<Karte> ZH_VIRUS=<ausgabe.txt> generalszh.exe -mute -headless -mod <Ordner>
# ZH_VIRUS_ART: normal (3 naechste Fahrzeuge, wer hinausfaehrt entkommt, Immune), kuppel (Ziele in einer gegnerischen
#   Kuppel), tot (Mercer verliert vor dem Einschlag), bruecke (Feld auf der ersten Bruecke der Karte),
#   ghost (SPECIAL_TAKEOVER_TURRET: JGGhostTest dreht die Patriot fuer 10 s um, dann noch einmal, dabei verkauft sie der Gegner),
#   scan (System-Scan auf eine gegnerische Basis mit vollen Bauschlangen und einem Getarnten, Ende Bild 740)
# Ablauf (Bild): 60 aufstellen, 110 ausloesen, 200 Einschlag, 650 alles zurueck, 700 Ende.
# ZH_VIRUS_ZOOM/_WINKEL/_BLICK: Kamera fuer Bilder (-captureFrames). ZH_VIRUS_LISTE=<datei>: jedes Bild ab 151 alle
# Fahrzeuge und Felder (Speichern bei 150 und Laden).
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Virus
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "Common/SpecialPower.h"
#include "Common/Science.h"
#include "Common/ActionManager.h"
#include "Common/BuildAssistant.h"
#include "Common/Upgrade.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/SystemScanUpdate.h"
#include "GameClient/View.h"
#include <cstdio>
#include <cstdlib>
static FILE *s_viOut = nullptr;
struct ViPruef { ObjectID id; const char *name; };
static std::vector<ViPruef> s_vi;
static Coord3D s_viMitte;
static Object *viObjekt(const char *kurz, const char *name, Player *p, Real x, Real y, Real hoch = 0)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(name);
	if (!t) { fprintf(s_viOut, "FEHLT %s\n", name); return nullptr; }
	Object *o = TheThingFactory->newObject(t, p->getDefaultTeam());
	Coord3D pos; pos.set(s_viMitte.x + x, s_viMitte.y + y, 0); pos.z = TheTerrainLogic->getGroundHeight(pos.x, pos.y) + hoch; o->setPosition(&pos);
	if (kurz) s_vi.push_back({ o->getID(), kurz });
	return o;
}
static void viListe(const char *was, Player *a, Player *g)
{
	fprintf(s_viOut, "%u == %s, Felder %d, geliehen %d\n", TheGameLogic->getFrame(), was, (Int)TheTakeovers->getFields().size(), (Int)TheTakeovers->getTakeovers().size());
	for (const ViPruef& u : s_vi)
	{
		Object *o = TheGameLogic->findObjectByID(u.id);
		if (!o || o->isEffectivelyDead()) { fprintf(s_viOut, "   %-26s tot\n", u.name); continue; }
		const Coord3D *p = o->getPosition(); const Player *b = o->getControllingPlayer();
		fprintf(s_viOut, "   %-26s %-8s Abstand %6.1f bis %u\n", u.name, b == a ? "MERCER" : b == g ? "Gegner" : "?", WWMath::Sqrtf(sqr(p->x - s_viMitte.x) + sqr(p->y - s_viMitte.y)), TheTakeovers->getEndFrame(u.id));
	}
}
static void viUpdate()
{
	const UnsignedInt b = TheGameLogic->getFrame();
	if (const char *liste = getenv("ZH_VIRUS_LISTE")) if (TheGameLogic->isInGame() && b > 150 && b <= 721)
	{
		static FILE *f = fopen(liste, "w");
		for (const SystemScanUpdate *t : SystemScanUpdate::getScans()) fprintf(f, "%u SCAN %d %.3f %.3f R%.1f %u-%u\n", b, (Int)t->getID(), t->getMiddle()->x, t->getMiddle()->y, t->getRadius(), t->getStartFrame(), t->getEndFrame());
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (ProductionUpdateInterface *p = o->getProductionUpdateInterface()) if (p->getProductionCount()) fprintf(f, "%u BAU %d %d %.2f\n", b, (Int)o->getID(), (Int)p->getProductionCount(), p->firstProduction()->getPercentComplete());
		for (const TakeoverField& t : TheTakeovers->getFields()) fprintf(f, "%u FELD %u Spieler %d %.3f %.3f R%.1f %u-%u %u %d\n", b, t.id, t.player, t.center.x, t.center.y, t.radius, t.startFrame, t.strikeFrame, t.frames, t.maxTargets);
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->isKindOf(KINDOF_VEHICLE))
			fprintf(f, "%u %d %s Spieler %d Ende %u L%.2f %.3f %.3f\n", b, (Int)o->getID(), o->getTemplate()->getName().str(), o->getControllingPlayer()->getPlayerIndex(), TheTakeovers->getEndFrame(o->getID()), o->getBodyModule()->getHealth(), o->getPosition()->x, o->getPosition()->y);
		if (b == 721) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	}
	static const char *out = getenv("ZH_VIRUS");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	const char *art = getenv("ZH_VIRUS_ART"); if (!art) art = "normal";
	static Player *a = nullptr, *g = nullptr;
	if (b == 30)
	{
		s_viOut = fopen(out, "w"); setvbuf(s_viOut, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		if (!a || !g || !w) { fprintf(s_viOut, "Szene fehlt\n"); TheGameEngine->setQuitting(TRUE); return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); s_viMitte = *w->getLocation();
		if (!strcmp(art, "bruecke"))
		{
			Bridge *br = TheTerrainLogic->getFirstBridge(); if (!br) { fprintf(s_viOut, "keine Bruecke\n"); TheGameEngine->setQuitting(TRUE); return; }
			const BridgeInfo *i = br->peekBridgeInfo(); s_viMitte.x = (i->from.x + i->to.x) * 0.5f; s_viMitte.y = (i->from.y + i->to.y) * 0.5f; s_viMitte.z = br->getBridgeHeight(&s_viMitte, nullptr);
			fprintf(s_viOut, "Bruecke %.0f %.0f hoch %.0f, Boden %.0f\n", s_viMitte.x, s_viMitte.y, s_viMitte.z, TheTerrainLogic->getGroundHeight(s_viMitte.x, s_viMitte.y));
		}
	}
	if (b < 30 || !s_viOut) return;
	const Bool bild = TheTacticalView && !TheGlobalData->m_headless;
	if (b == 32) ThePlayerList->setLocalPlayer(getenv("ZH_VIRUS_GEGNER") ? g : a);
	if (bild) { if (const char *zoom = getenv("ZH_VIRUS_ZOOM")) TheTacticalView->setZoom((Real)atof(zoom)); if (const char *w = getenv("ZH_VIRUS_WINKEL")) TheTacticalView->setAngle((Real)atof(w)); Coord3D k = s_viMitte; if (const char *y = getenv("ZH_VIRUS_BLICK")) k.y += (Real)atof(y); TheTacticalView->lookAt(&k); }
	if (b == 60)
	{
		a->grantScience(TheScienceStore->getScienceFromInternalName("SCIENCE_JudgementOverlordVirus"));
		viObjekt("M Testgebaeude", "JGKuppelTest", a, -400, 0); viObjekt(nullptr, "AmericaPowerPlant", a, -400, 150);
		if (strcmp(art, "bruecke"))
		{
			viObjekt("G Skorpion 95 (nein)", "GLATankScorpion", g, 0, -90); viObjekt("G Skorpion 60 (ja)", "GLATankScorpion", g, -20, 57); viObjekt("G Skorpion 45 (ja)", "GLATankScorpion", g, 0, 45);
			viObjekt("G Overlord 25 (ja)", "ChinaTankOverlord", g, -25, 0); viObjekt("G faehrt hinaus (nein)", "GLATankScorpion", g, 40, 10); viObjekt("G faehrt hinein (Vierter)", "GLAVehicleTechnical", g, 200, 60);
			viObjekt("G Bulldozer (nein)", "AmericaVehicleDozer", g, 15, -25); viObjekt("G Comanche (nein)", "AmericaVehicleComanche", g, -10, 20, 80); viObjekt("G Stellung (nein)", "GLAStingerSiteNoHole", g, 30, -45);
			viObjekt("M Panzer (eigener)", "AmericaTankPaladin", a, -45, -45);
			if (Object *x = viObjekt("G Skorpion draussen (nein)", "GLATankScorpion", g, -125, 0)) (void)x;
		}
		else { viObjekt("G Skorpion Bruecke", "GLATankScorpion", g, 0, 0); viObjekt("G Skorpion Bruecke 2", "GLATankScorpion", g, 30, 0); for (const ViPruef& u : s_vi) if (Object *o = TheGameLogic->findObjectByID(u.id)) if (o->isKindOf(KINDOF_VEHICLE)) { Coord3D p = *o->getPosition(); p.z = s_viMitte.z + 1; o->setPosition(&p); o->setLayer(TheTerrainLogic->getHighestLayerForDestination(&p)); } }
		// Niemand soll in den ersten Sekunden sterben.
		for (const ViPruef& u : s_vi) if (Object *o = TheGameLogic->findObjectByID(u.id)) if (AIUpdateInterface *ai = o->getAIUpdateInterface()) if (!strstr(u.name, "faehrt")) ai->setAttitude(ATTITUDE_SLEEP);
	}
	if (!strcmp(art, "ghost"))
	{
		static ObjectID gid = INVALID_ID; const SpecialPowerTemplate *gk = TheSpecialPowerStore->findSpecialPowerTemplate("SpecialAbilityJudgementGhost");
		if (b == 70)
		{
			ThePartitionManager->revealMapForPlayer(a->getPlayerIndex());
			for (const ViPruef& u : s_vi) if (Object *o = TheGameLogic->findObjectByID(u.id)) if (o->isKindOf(KINDOF_VEHICLE)) TheGameLogic->destroyObject(o);
			s_vi.clear(); viObjekt("G Patriot", "AmericaPatriotBattery", g, 0, 0); viObjekt("G Kraftwerk", "AmericaPowerPlant", g, 100, 200); viObjekt("G Stinger", "GLAStingerSiteNoHole", g, 90, 0); viObjekt("G Tunnel", "GLATunnelNetworkNoSpawn", g, 0, 120); viObjekt("G Kaserne", "GLABarracks", g, 200, 120);
			viObjekt("G Panzer", "GLATankScorpion", g, 0, -120); viObjekt("M Patriot", "AmericaPatriotBattery", a, -300, -100); gid = viObjekt("M Ghost", "JGGhostTest", a, -300, 0)->getID();
			for (const ViPruef& u : s_vi) if (Object *o = TheGameLogic->findObjectByID(u.id)) if (o->isKindOf(KINDOF_VEHICLE)) o->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP);
		}
		Object *gh = TheGameLogic->findObjectByID(gid); if (b < 80) return;
		if ((b == 109 || b == 899) && gh && gk) if (SpecialPowerModuleInterface *gm = gh->getSpecialPowerModule(gk)) gm->setReadyFrame(b);
		if (b == 109 && gh && gk) for (const ViPruef& u : s_vi) fprintf(s_viOut, "109 Ghost auf %-14s %d\n", u.name, TheActionManager->canDoSpecialPowerAtObject(gh, TheGameLogic->findObjectByID(u.id), CMD_FROM_PLAYER, gk, 0, TRUE));
		if ((b == 110 || b == 900) && gh && gk) gh->doSpecialPowerAtObject(gk, TheGameLogic->findObjectByID(s_vi[0].id), 0);
		if (b % 30 == 0 && gh && !gh->isEffectivelyDead()) fprintf(s_viOut, "%u Ghost Abstand %.0f Leben %.0f %s%s\n", b, WWMath::Sqrtf(sqr(gh->getPosition()->x - s_viMitte.x) + sqr(gh->getPosition()->y - s_viMitte.y)), gh->getBodyModule()->getHealth(), gh->testStatus(OBJECT_STATUS_STEALTHED) ? "getarnt" : "sichtbar", gh->testStatus(OBJECT_STATUS_DETECTED) ? " ENTDECKT" : "");
		if (b == 950) if (Object *o = TheGameLogic->findObjectByID(s_vi[0].id)) TheBuildAssistant->sellObject(o);
		static Int wer = -1; Object *pa = TheGameLogic->findObjectByID(s_vi[0].id); const Int jetzt = !pa ? 0 : pa->getControllingPlayer() == a ? 1 : 2;
		if (jetzt != wer) { fprintf(s_viOut, "%u Patriot gehoert jetzt %s (bis %u), Ghost Abstand %.0f\n", b, jetzt == 0 ? "niemandem (weg)" : jetzt == 1 ? "MERCER" : "Gegner", pa ? TheTakeovers->getEndFrame(pa->getID()) : 0, gh ? WWMath::Sqrtf(sqr(gh->getPosition()->x - s_viMitte.x) + sqr(gh->getPosition()->y - s_viMitte.y)) : -1.0f); wer = jetzt; }
		if (b == 1200) { fprintf(s_viOut, "1200 Ghost %s\n", !gh || gh->isEffectivelyDead() ? "tot" : "lebt"); fclose(s_viOut); s_viOut = nullptr; TheGameEngine->setQuitting(TRUE); }
		return;
	}
	if (!strcmp(art, "scan"))
	{
		const SpecialPowerTemplate *sk = TheSpecialPowerStore->findSpecialPowerTemplate("JudgementSystemScan");
		if (b == 61)
		{
			for (const ViPruef& u : s_vi) if (Object *o = TheGameLogic->findObjectByID(u.id)) if (o->isKindOf(KINDOF_VEHICLE)) TheGameLogic->destroyObject(o);
			Object *haus = TheGameLogic->findObjectByID(s_vi[0].id); s_vi.clear(); s_vi.push_back({ haus->getID(), "M Testgebaeude" });
			a->grantScience(TheScienceStore->getScienceFromInternalName("SCIENCE_JudgementSystemScan")); g->getMoney()->deposit(100000); a->getMoney()->deposit(100000); a->setCanBuildUnits(TRUE); g->setCanBuildUnits(TRUE);
			viObjekt("G Waffenfabrik", "ChinaWarFactory", g, 70, 60); viObjekt("G Kaserne", "ChinaBarracks", g, -110, 40); viObjekt("G Propaganda", "ChinaPropagandaCenter", g, -30, -110); viObjekt("G Kaserne fern", "ChinaBarracks", g, 60, 380); viObjekt(nullptr, "ChinaPowerPlant", g, 420, 420); viObjekt(nullptr, "ChinaPowerPlant", g, 520, 420);
			viObjekt("G Jarmen Kell", "GLAInfantryJarmenKell", g, 130, -60); viObjekt("G Jarmen Kell fern", "GLAInfantryJarmenKell", g, 330, 60); viObjekt("M Kaserne", "AmericaBarracks", a, 130, -190);
			for (Int i = 5; i < 7; ++i) TheGameLogic->findObjectByID(s_vi[i].id)->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP);
		}
		if (b == 70 || b == 90)
		{
			struct { Int wer; const char *was; Int zahl; } bau[] = { { 1, "ChinaTankBattleMaster", 3 }, { 1, "ChinaTankGattling", 2 }, { 1, "ChinaTankDragon", 3 }, { 2, "ChinaInfantryRedguard", 2 }, { 2, "ChinaInfantryTankHunter", 2 }, { 4, "ChinaInfantryRedguard", 2 }, { 7, "AmericaInfantryRanger", 2 } };
			if (b == 70) for (const auto& x : bau) if (Object *o = TheGameLogic->findObjectByID(s_vi[x.wer].id)) for (Int i = 0; i < x.zahl; ++i) { ProductionUpdateInterface *p = o->getProductionUpdateInterface(); const ThingTemplate *t = TheThingFactory->findTemplate(x.was); if (!p || !t || !p->queueCreateUnit(t, p->requestUniqueUnitID())) fprintf(s_viOut, "nicht gebaut: %s\n", x.was); }
			if (b == 70) if (Object *o = TheGameLogic->findObjectByID(s_vi[3].id)) for (const char *n : { "Upgrade_Nationalism", "Upgrade_ChinaSubliminalMessaging" }) { const UpgradeTemplate *u = TheUpgradeCenter->findUpgrade(n); ProductionUpdateInterface *p = o->getProductionUpdateInterface(); if (!u || !p || !p->queueUpgrade(u)) fprintf(s_viOut, "nicht erforscht: %s\n", n); }
			return;
		}
		Object *haus = b > 61 ? TheGameLogic->findObjectByID(s_vi[0].id) : nullptr; SpecialPowerModuleInterface *sm = haus && sk ? haus->getSpecialPowerModule(sk) : nullptr;
		if (b == 109 || b == 115 || b == 141 || b == 690 || b == 712)
		{
			fprintf(s_viOut, "%u Scans %d\n", b, (Int)SystemScanUpdate::getScans().size());
			for (const ViPruef& u : s_vi) if (Object *o = TheGameLogic->findObjectByID(u.id)) { ProductionUpdateInterface *p = o->getProductionUpdateInterface(); fprintf(s_viOut, "   %-20s Schlange %d, gescannt fuer Mercer %d Gegner %d, Nebel %d, %s%s\n", u.name, p ? (Int)p->getProductionCount() : -1, SystemScanUpdate::isScannedFor(o, a), SystemScanUpdate::isScannedFor(o, g), (Int)o->getShroudedStatus(a->getPlayerIndex()), o->testStatus(OBJECT_STATUS_STEALTHED) ? "getarnt" : "offen", o->testStatus(OBJECT_STATUS_DETECTED) ? " ENTDECKT" : ""); }
		}
		if (b == 110) { fprintf(s_viOut, "110 Modul %d\n", sm != nullptr); if (sm) { sm->setReadyFrame(b); const Bool darf = TheActionManager->canDoSpecialPowerAtLocation(haus, &s_viMitte, CMD_FROM_PLAYER, sk, nullptr, 0); sm->doSpecialPowerAtLocation(&s_viMitte, 0, 0); fprintf(s_viOut, "110 im Nebel erlaubt %d, wieder in %d Bildern\n", darf, (Int)sm->getReadyFrame() - (Int)b); } }
		if (b > 110) { static size_t n = 99; if (SystemScanUpdate::getScans().size() != n) { n = SystemScanUpdate::getScans().size(); fprintf(s_viOut, "%u Scans jetzt %d\n", b, (Int)n); } }
		if (b % 100 == 50) fprintf(s_viOut, "%u z%08x\n", b, GetGameLogicRandomSeedCRC());
		if (b == 740) { fclose(s_viOut); s_viOut = nullptr; TheGameEngine->setQuitting(TRUE); }
		return;
	}
	if (b == 100 && !strcmp(art, "kuppel")) { TheDomes->create(g, &s_viMitte, 150.0f, 400); }
	Object *h = b >= 60 && !s_vi.empty() ? TheGameLogic->findObjectByID(s_vi[0].id) : nullptr;
	const SpecialPowerTemplate *kraft = TheSpecialPowerStore->findSpecialPowerTemplate("JudgementOverlordVirus");
	SpecialPowerModuleInterface *m = h && kraft ? h->getSpecialPowerModule(kraft) : nullptr;
	if (b == 110)
	{
		fprintf(s_viOut, "110 Modul %d, Faehigkeit %d\n", m != nullptr, kraft != nullptr);
		if (m) { m->setReadyFrame(b); const Bool darf = TheActionManager->canDoSpecialPowerAtLocation(h, &s_viMitte, CMD_FROM_PLAYER, kraft, nullptr, 0); m->doSpecialPowerAtLocation(&s_viMitte, 0, 0);
			fprintf(s_viOut, "110 erlaubt %d, ausgeloest, Felder %d, wieder in %d Bildern\n", darf, (Int)TheTakeovers->getFields().size(), (Int)m->getReadyFrame() - (Int)b); }
	}
	if (b == 112 && strcmp(art, "bruecke"))
	{
		Coord3D weg = s_viMitte; weg.x += 290; weg.y += 10; if (Object *o = TheGameLogic->findObjectByID(s_vi[5].id)) o->getAIUpdateInterface()->aiMoveToPosition(&weg, CMD_FROM_PLAYER);
		Coord3D hin = s_viMitte; hin.x += 30; hin.y += 10; if (Object *o = TheGameLogic->findObjectByID(s_vi[6].id)) o->getAIUpdateInterface()->aiMoveToPosition(&hin, CMD_FROM_PLAYER);
	}
	if (b == 150 && !strcmp(art, "tot")) a->killPlayer();
	if (b == 199) viListe("kurz vor dem Einschlag", a, g);
	if (b == 201) viListe("Einschlag", a, g);
	if (b == 230 && bild) for (const Takeover& t : TheTakeovers->getTakeovers()) if (Object *o = TheGameLogic->findObjectByID(t.object)) if (AIUpdateInterface *ai = o->getAIUpdateInterface()) { Coord3D z = *o->getPosition(); z.x += 60; z.y += 30; ai->aiMoveToPosition(&z, CMD_FROM_PLAYER); }
	if (b == 649) viListe("kurz vor dem Ende", a, g);
	if (b == 652) viListe("zurueck", a, g);
	if (b % 100 == 50) fprintf(s_viOut, "%u z%08x\n", b, GetGameLogicRandomSeedCRC());
	if (b == 700) { fclose(s_viOut); s_viOut = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	viUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
W = 'Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DGroundFx.cpp'
ed(W, 'void W3DGroundFx::render( RenderInfoClass &rinfo )\n{\n', r"""// TEST-ONLY Kosten des Bodenbilds: ZH_BODEN_ZEIT=<datei>, je 60 Bilder Mittel und Hoechstwert in Mikrosekunden
#include <cstdio>
#include <cstdlib>
struct BodenZeit
{
	LARGE_INTEGER an; size_t *ecken; static size_t s_ecken;
	BodenZeit() { QueryPerformanceCounter(&an); }
	~BodenZeit()
	{
		static const char *datei = getenv("ZH_BODEN_ZEIT"); if (!datei) return; static FILE *f = fopen(datei, "w"); static double summe = 0, hoch = 0; static int n = 0;
		LARGE_INTEGER aus, takt; QueryPerformanceCounter(&aus); QueryPerformanceFrequency(&takt); const double us = (aus.QuadPart - an.QuadPart) * 1e6 / takt.QuadPart; summe += us; if (us > hoch) hoch = us;
		if (++n == 60) { fprintf(f, "Bild %u Mittel %.0f us, hoechstens %.0f us, Zellen %d\n", TheGameLogic->getFrame(), summe / n, hoch, (int)(s_ecken / 5)); fflush(f); summe = hoch = 0; n = 0; }
		s_ecken = 0;
	}
};
size_t BodenZeit::s_ecken = 0;
void W3DGroundFx::render( RenderInfoClass &rinfo )
{
	BodenZeit bodenZeit;
""")
ed(W, '	SortingRendererClass::Flush();	// the particles behind them first\n', '	SortingRendererClass::Flush();	// the particles behind them first\n	BodenZeit::s_ecken = m_vertices.size(); // TEST-ONLY\n')
print('ok')
