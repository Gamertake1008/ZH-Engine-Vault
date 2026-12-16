# TEST-ONLY Pruefszene MIRV (Kollege 2026-12-16). Nie committen.
# Start: ZH_FAHR_KARTE=<Karte> ZH_MIRV_SZENE=<ausgabe.txt> [ZH_MIRV_KLICKS=1] generalszh.exe -mod <Ordner mit MIRV-Daten>
# Bild 30: Silo des Nuklear-Generals bei Player_1_Start (Spieler SkirmishAmerica), 8 GLA-Gebaeude um Player_2_Start
# (Spieler SkirmishGLA, verfeindet). Bild 60 Fähigkeit bereit; Bild 400 Abschuss auf Player_2_Start, mit KLICKS drei
# feste Nebenziele, sonst automatisch. Alle 15 Bilder Lage der Sprengkoepfe, am Ende Gebaeude-Zustand. Ende Bild 2400.
import sys
repo = sys.argv[1]

def ed(p, old, new):
    p = repo + '/' + p
    s = open(p, 'rb').read().decode('utf-8')
    crlf = '\r\n' in s
    o = old.replace('\n', '\r\n') if crlf else old
    n = new.replace('\n', '\r\n') if crlf else new
    assert s.count(o) == 1, (p, old[:60], s.count(o))
    open(p, 'wb').write(s.replace(o, n).encode('utf-8'))

L = 'GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene MIRV
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameLogic/Module/OCLSpecialPower.h"
#include "GameLogic/Module/BodyModule.h"
#include "Common/SpecialPower.h"
#include "GameClient/View.h"
#include "Common/Energy.h"
#include "GameClient/GameText.h"
#include "Common/AudioEventRTS.h"
#include "Common/GameAudio.h"
#include "Common/FileSystem.h"
#include "Common/Registry.h"
#include <map>
#include <cstdio>
#include <cstdlib>
static FILE *s_mirvOut = nullptr;
static ObjectID s_mirvSilo = INVALID_ID;
static Coord3D s_mirvZiel, s_mirvStrahlZiel;
static ObjectID s_mirvStrahl[3] = { INVALID_ID, INVALID_ID, INVALID_ID };
static ObjectID s_mirvEinheiten[5] = { INVALID_ID, INVALID_ID, INVALID_ID, INVALID_ID, INVALID_ID };
static std::map<ObjectID, Coord3D> s_mirvKoepfe;
static Object *mirvObjekt(const char *name, Team *team, Coord3D pos, Real angle)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(name);
	if (!t) { if (s_mirvOut) fprintf(s_mirvOut, "fehlt %s\n", name); return nullptr; }
	Object *o = TheThingFactory->newObject(t, team);
	if (!o) return nullptr;
	o->setOrientation(angle);
	pos.z = TheTerrainLogic->getGroundHeight(pos.x, pos.y);
	o->setPosition(&pos);
	return o;
}
static Player *mirvSpieler(const char *name)
{
	Player *p = ThePlayerList->findPlayerWithNameKey(TheNameKeyGenerator->nameToKey(name));
	return (p && p->getDefaultTeam()) ? p : nullptr;
}
static void mirvUpdate()
{
	const char *out = getenv("ZH_MIRV_SZENE");
	if (!out) return;
	if (!TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	UnsignedInt now = TheGameLogic->getFrame();
	if (now == 30) {
		s_mirvOut = fopen(out, "w"); if (s_mirvOut) setvbuf(s_mirvOut, nullptr, _IONBF, 0);
		Waypoint *w1 = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		Waypoint *w2 = TheTerrainLogic->getWaypointByName(AsciiString("Player_2_Start"));
		Player *a = mirvSpieler("SkirmishAmerica"), *g = mirvSpieler("SkirmishGLA");
		if (!w1 || !w2 || !a || !g) { if (s_mirvOut) fprintf(s_mirvOut, "Szene fehlt w1=%d w2=%d a=%d g=%d\n", w1 != 0, w2 != 0, a != 0, g != 0); TheGameEngine->setQuitting(TRUE); return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES);
		Object *silo = mirvObjekt("Nuke_ChinaNuclearMissileLauncher", a->getDefaultTeam(), *w1->getLocation(), 0);
		if (silo) s_mirvSilo = silo->getID();
		for (Int i = 0; i < 3; ++i) { Coord3D pp = *w1->getLocation(); pp.x += 120.0f; pp.y += -90.0f + 90.0f * i; mirvObjekt("ChinaPowerPlant", a->getDefaultTeam(), pp, 0); }
		s_mirvZiel = *w2->getLocation();
		const char *geb[8] = { "GLACommandCenter", "GLABarracks", "GLASupplyStash", "GLAArmsDealer", "GLABlackMarket", "GLAPalace", "GLAScudStorm", "GLATunnelNetwork" };
		for (Int i = 0; i < 8; ++i) {
			Real r = i == 0 ? 0.0f : (i < 5 ? 130.0f : 190.0f), wink = i * 0.9f;
			Coord3D pos; pos.set(s_mirvZiel.x + r * Cos(wink), s_mirvZiel.y + r * Sin(wink), 0);
			Object *o = mirvObjekt(geb[i], g->getDefaultTeam(), pos, 0);
			if (o && s_mirvOut) fprintf(s_mirvOut, "gebaeude %s id=%d x=%.0f y=%.0f\n", geb[i], (Int)o->getID(), o->getPosition()->x, o->getPosition()->y);
		}
		{
			const char *typ[5] = { "GLAVehicleRadarVan", "GLAVehicleRadarVan", "GLAInfantryWorker", "ChinaVehicleSupplyTruck", "GLAVehicleRadarVan" };
			Player *wer[5] = { g, g, g, a, g };
			for (Int i = 0; i < 5; ++i) {
				Real wink = 0.4f + 1.25f * i;
				Coord3D pos; pos.set(s_mirvZiel.x + 330.0f * Cos(wink), s_mirvZiel.y + 330.0f * Sin(wink), 0);
				Object *o = mirvObjekt(typ[i], wer[i]->getDefaultTeam(), pos, 0);
				if (o) { s_mirvEinheiten[i] = o->getID(); fprintf(s_mirvOut, "einheit %s %s id=%d\n", typ[i], wer[i] == a ? "eigen" : "feind", (Int)o->getID()); }
			}
		}
		{
			Player *verb = mirvSpieler("SkirmishChina");
			if (verb) { a->setPlayerRelationship(verb, ALLIES); verb->setPlayerRelationship(a, ALLIES); verb->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(verb, ENEMIES); }
			fprintf(s_mirvOut, "verbuendeter=%d\n", verb != 0);
			Player *wer2[3] = { a, verb ? verb : a, g };
			const char *typ2[3] = { "ChinaVehicleSupplyTruck", "ChinaVehicleSupplyTruck", "GLAVehicleRadarVan" };
			for (Int i = 0; i < 3; ++i) {
				Coord3D pos; pos.set(s_mirvZiel.x - 40.0f + 40.0f * i, s_mirvZiel.y + 370.0f, 0);
				Object *o = mirvObjekt(typ2[i], wer2[i]->getDefaultTeam(), pos, 0);
				if (o) { s_mirvStrahl[i] = o->getID(); fprintf(s_mirvOut, "strahlprobe %d %s id=%d\n", i, i == 0 ? "eigen" : (i == 1 ? "verbuendet" : "feind"), (Int)o->getID()); }
			}
			Coord3D t; t.set(s_mirvZiel.x, s_mirvZiel.y + 420.0f, 0); s_mirvStrahlZiel = t;
		}
		if (s_mirvOut) fprintf(s_mirvOut, "ziel x=%.0f y=%.0f silo=%d\n", s_mirvZiel.x, s_mirvZiel.y, (Int)s_mirvSilo);
	}
	Object *silo = TheGameLogic->findObjectByID(s_mirvSilo);
	const SpecialPowerTemplate *sp = TheSpecialPowerStore->findSpecialPowerTemplate("JudgementSkyfireProtocol");
	SpecialPowerModuleInterface *m = (silo && sp) ? silo->getSpecialPowerModule(sp) : nullptr;
	if (now == 60 && s_mirvOut) {
		fprintf(s_mirvOut, "silo=%d vorlage=%d modul=%d nebenziele=%d radius=%.0f\n", silo != 0, sp != 0, m != 0, m ? m->getExtraTargetCount() : -1, m ? m->getExtraTargetRadius() : -1.0f);
		if (m) m->setReadyFrame(now);
		{
			const char *lab[4] = { "GUI:JudgementSkyfireProtocol", "OBJECT:JudgementMirvSilo", "CONTROLBAR:JudgementSkyfire", "CONTROLBAR:NeutronMissile" };
			for (Int i = 0; i < 4; ++i) { AsciiString a8; a8.translate(TheGameText->fetch(lab[i])); fprintf(s_mirvOut, "text %s = %s\n", lab[i], a8.str()); }
			if (silo) { AsciiString a8; a8.translate(silo->getTemplate()->getDisplayName()); fprintf(s_mirvOut, "silo heisst %s\n", a8.str()); }
			{
				AudioEventRTS ev("JudgementSkyfireAnsage");
				TheAudio->getInfoForAudioEvent(&ev);
				fprintf(s_mirvOut, "ton info=%d", ev.getAudioEventInfo() != nullptr);
				if (ev.getAudioEventInfo()) { ev.generateFilename(); fprintf(s_mirvOut, " datei=%s da=%d", ev.getFilename().str(), TheFileSystem->doesFileExist(ev.getFilename().str())); }
				fprintf(s_mirvOut, " sprache=%s\n", GetRegistryLanguage().str());
			}
		}
	}
	if (now >= 60 && now < 400 && now % 60 == 0 && m && s_mirvOut)
		fprintf(s_mirvOut, "bild %d bereit=%d prozent=%.2f bereitbild=%u aus=%d strom=%d\n", now, m->isReady(), m->getPercentReady(), m->getReadyFrame(), silo->isDisabled(), silo->getControllingPlayer()->getEnergy()->hasSufficientPower());
	if (now == 400 && m) {
		fprintf(s_mirvOut, "bereit=%d\n", m->isReady());
		if (getenv("ZH_MIRV_KLICKS")) {
			Coord3D t[3];
			for (Int i = 0; i < 3; ++i) { t[i] = s_mirvZiel; t[i].x += 150.0f * Cos(2.1f * i); t[i].y += 150.0f * Sin(2.1f * i); }
			t[2] = s_mirvStrahlZiel;	// 420 vom Hauptziel: wird auf 210 begrenzt
			OCLSpecialPower::setPendingExtraTargets(t, 3);
		}
		m->doSpecialPowerAtLocation(&s_mirvZiel, INVALID_ANGLE, 0);
		OCLSpecialPower::setPendingExtraTargets(nullptr, 0);
		fprintf(s_mirvOut, "abschuss bild %d bereit danach=%d\n", now, m->isReady());
	}
	if (now >= 400 && now % 5 == 0 && s_mirvOut) {
		std::map<ObjectID, Coord3D> jetzt;
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) {
			const AsciiString &n = o->getTemplate()->getName();
			if (n.startsWith("JudgementMirv") && !n.startsWith("JudgementMirvStrahlung")) jetzt[o->getID()] = *o->getPosition();
			if (n == "JudgementMirvStrahlung" && s_mirvKoepfe.find(o->getID()) == s_mirvKoepfe.end()) { fprintf(s_mirvOut, "strahlung bild %d x=%.0f y=%.0f\n", now, o->getPosition()->x, o->getPosition()->y); s_mirvKoepfe[o->getID()] = *o->getPosition(); }
		}
		for (std::map<ObjectID, Coord3D>::iterator it = jetzt.begin(); it != jetzt.end(); ++it) {
			if (s_mirvKoepfe.find(it->first) == s_mirvKoepfe.end()) { Object *o = TheGameLogic->findObjectByID(it->first); fprintf(s_mirvOut, "kopf %d %s erscheint bild %d\n", (Int)it->first, o->getTemplate()->getName().str(), now); }
			s_mirvKoepfe[it->first] = it->second;
		}
		for (std::map<ObjectID, Coord3D>::iterator it = s_mirvKoepfe.begin(); it != s_mirvKoepfe.end(); ) {
			Object *o = TheGameLogic->findObjectByID(it->first);
			if (!o) { fprintf(s_mirvOut, "kopf %d weg bild %d x=%.0f y=%.0f\n", (Int)it->first, now, it->second.x, it->second.y); s_mirvKoepfe.erase(it++); }
			else ++it;
		}
		if (TheTacticalView && !TheGlobalData->m_headless) TheTacticalView->lookAt(&s_mirvZiel);
	}
	if ((now == 760 || now == 800 || now == 850 || now == 950) && s_mirvOut)
		for (Int i = 0; i < 5; ++i) { Object *o = TheGameLogic->findObjectByID(s_mirvEinheiten[i]); fprintf(s_mirvOut, "bild %d einheit %d emp=%d lebt=%d\n", now, i, o ? (Int)o->isDisabledByType(DISABLED_EMP) : -1, o ? (Int)!o->isEffectivelyDead() : 0); }
	if ((now == 700 || now == 1000 || now == 1400 || now == 1900) && s_mirvOut)
		for (Int i = 0; i < 3; ++i) { Object *o = TheGameLogic->findObjectByID(s_mirvStrahl[i]); fprintf(s_mirvOut, "bild %d strahlprobe %d leben=%.0f\n", now, i, (o && o->getBodyModule()) ? o->getBodyModule()->getHealth() : -1.0f); }
	if (now == 2400) {
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
			if (o->getTemplate()->getName().startsWith("GLA") && o->getBodyModule() && o->isKindOf(KINDOF_STRUCTURE))
				fprintf(s_mirvOut, "ende %s id=%d leben=%.0f/%.0f tot=%d\n", o->getTemplate()->getName().str(), (Int)o->getID(), o->getBodyModule()->getHealth(), o->getBodyModule()->getMaxHealth(), o->isEffectivelyDead());
		fclose(s_mirvOut); s_mirvOut = nullptr; TheGameEngine->setQuitting(TRUE);
	}
}
// TEST-ONLY Ende
void GameLogic::update()
{
	mirvUpdate(); // TEST-ONLY
''')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
