# TEST-ONLY Schau-Szene fuer eigene Modelle (General Mercer, 2026-12-23). Nie committen.
#   python modell-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Start: ZH_FAHR_KARTE=<Karte> ZH_MODELLE=<Objekt>[,<Objekt>...] generalszh.exe -mute -win -captureFrames 150,... -captureDir <Ordner>
# Je Objekt eine Reihe nebeneinander: heil, beschaedigt (50 %), fast zerstoert (15 %), Baustelle bei 55 % (nur Gebaeude); fuer den ersten USA-Spieler.
# [ZH_MODELL_NURHEIL=1] [ZH_MODELL_USA=1: AmericaSupplyCenter zum Vergleich] [ZH_MODELL_SCHNEE=1] [ZH_MODELL_NACHT=1] [ZH_MODELL_ZOOM=0.5] [ZH_MODELL_WINKEL=<Bogenmass>] [ZH_MODELL_ABSTAND=70] [ZH_MODELL_BLICKX=<Kamera nach rechts>] [ZH_MODELL_ENDE=<Bild>] [ZH_MODELL_AUSBAU=1] ab Bild 150: Tor 1 geht auf, Kraftwerk ausgebaut
# [ZH_MODELL_BETRIEB=<Protokoll>] Zentrale, Kaserne, Waffenfabrik bauen ab Bild 60 je eine Einheit, dazu Reparatur und Heilung; Orte im Mass des Gebaeudes (+x = Ausfahrt); [ZH_MODELL_WERK=Schwerfabrik] die zweite statt der ersten Waffenfabrik; [ZH_MODELL_BAU=Atlas] was sie baut (Atlas und SuperMech brauchen ein Strategiezentrum in ZH_MODELLE)
#   Flugplatz: baut vier Flugzeuge (Bild 60 bis etwa 2300), schickt sie bei ZH_MODELL_START (2400) los, sie kommen allein zurueck; Nachschub: Transporter sammeln an einem Lager 420 entfernt
# [ZH_MODELL_PLAN=1] Strategiezentrum: drei heile nebeneinander, ab Bild 60 je ein Schlachtplan (Bombardement, Stellung halten, Suchen); ZH_MODELL_WECHSEL=<Bild>: danach packt jedes ein und nimmt den naechsten
# [ZH_MODELL_FEIND=<Objekt>:<Abstand>[,...]] je Reihe ein Feind vor jedem fertigen Gebaeude (Richtung +x des Gebaeudes); Protokoll in ZH_MODELL_BETRIEB: Leben und Turmwinkel
# [ZH_MODELL_VERRAT=1] die Flieger von ZH_MODELL_FLUG sind eigene, das erste Objekt bekommt den Befehl, den ersten davon abzuschiessen
# [ZH_MODELL_LUFTLOG=<Datei>] alle 5 Bilder Leben der Flieger, Geschosse, Munition und Ziel der eigenen Einheiten
# [ZH_MODELL_FLUG=<Bild>:<Objekt>:<Anzahl>:<Abstand>[,...]] gegnerische Hubschrauber im Schwarm, fliegen ueber das erste Objekt hinweg
# [ZH_MODELL_ZIELEN=<Bild>:<CommandButton>] waehlt dann den ersten Eigenen und beginnt mit diesem Knopf zu zielen
# [ZH_MODELL_OCL=<Bild>:<ObjectCreationList>:<vor>] ruft dann eine Verstaerkung vom Kartenrand an diese Stelle
# [ZH_MODELL_KUPPEL=<Bild>] jeder Kuppelgenerator ruft dann eine Kuppel 260 vor sich (45 s = 1350 Bilder); [ZH_MODELL_ABRISS=<Bild>] zerstoert alles Aufgestellte und deckt die Karte auf
# [ZH_MODELL_HOCH=<Hoehe>] stellt alles so hoch in die Luft (Hubschrauber: 100)
# [ZH_MODELL_SCHILDPROBE=<Protokoll>] mit ZH_MODELL_SCHILD und einem fernen Feind: bei Bild 400 je 100 Schaden aus 0, 60, 85, 95 und 180 Grad
# [ZH_MODELL_DREH=<Bogenmass>] Ausrichtung aller Objekte; [ZH_MODELL_FAHR=<Bild>:<Strecke>[,...]] Fahrzeuge fahren ab diesem Bild so weit geradeaus (minus: wenden)
# [ZH_MODELL_ZIEL=<Bild>:<vor>:<seitlich>[,...]] die eigenen Einheiten beschiessen ab diesem Bild die Stelle am Boden; [ZH_MODELL_FEINDFAHR=<Bild>:<vor>:<seitlich>[,...]] die Feinde fahren; [ZH_MODELL_SICHT=1] ganze Karte aufgedeckt; [ZH_MODELL_FEINDSTROM=1] die Feinde haben Kraftwerke (Schildkuppel)
# [ZH_MODELL_LISTE=<Datei>] alle 10 Bilder Leben und Ort von allem, zum Vergleich vor und nach dem Laden
# [ZH_MODELL_FARBEN=<RRGGBB>[,...]] je Reihe eine Spielerfarbe; [ZH_MODELL_SCHILD=1] mit gekauftem Schild, [ZH_MODELL_FEINDSCHILD=1] auch der Feind; [ZH_MODELL_BESATZUNG=<Objekt>:<Zahl>] sitzt in den eigenen; [ZH_MODELL_ANGRIFF=<Bild>] eigene warten und greifen erst dann auf Befehl an; [ZH_MODELL_FEINDHILFE=<Objekt>:<Bild>] ein Helfer des Feindes daneben, ein Gebaeude repariert ihn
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
#include "GameLogic/Module/BodyModule.h"\n#include "GameLogic/Module/ContainModule.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/CreateModule.h"
#include "GameLogic/Module/SpecialPowerUpdateModule.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameClient/ControlBar.h"
#include "Common/SpecialPower.h"
#include <vector>
#include <map>
#include <algorithm>
#include "GameLogic/Module/SupplyTruckAIUpdate.h"
#include "GameLogic/ObjectCreationList.h"
#include "GameClient/InGameUI.h"
#include "Common/BuildAssistant.h"
#include "GameClient/Drawable.h"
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
	static Coord3D mitte; static Player *a = nullptr; static std::vector<ObjectID> eigene, feinde;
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
			for (Int s = 0; s < (getenv("ZH_MODELL_NURHEIL") ? 1 : getenv("ZH_MODELL_PLAN") ? 3 : t->isKindOf(KINDOF_STRUCTURE) ? 4 : 3); ++s)
			{
				Object *o = TheThingFactory->newObject(t, a->getDefaultTeam());
				Coord3D p; p.set(mitte.x + (s - 1.5f) * d, mitte.y - zeile * d, 0); p.z = TheTerrainLogic->getGroundHeight(p.x, p.y); p.z += zahl("ZH_MODELL_HOCH", 0); o->setPosition(&p); o->setOrientation(zahl("ZH_MODELL_DREH", o->getTemplate()->getPlacementViewAngle()));
				if (s != 3) for (BehaviorModule **m = o->getBehaviorModules(); *m; ++m) if (CreateModuleInterface *c = (*m)->getCreate()) c->onBuildComplete();	// sonst kennt der Spieler das Lager nicht
				BodyModuleInterface *k2 = o->getBodyModule();
				if (s != 3) eigene.push_back(o->getID());
				if (const char *fb = getenv("ZH_MODELL_FARBEN"))
				{
					std::string e = fb; for (Int q = 0; q < zeile && e.find(',') != std::string::npos; ++q) e = e.substr(e.find(',') + 1);
					o->setCustomIndicatorColor((Color)(0xFF000000 | strtoul(e.c_str(), nullptr, 16)));
				}
				if (const char *bs = getenv("ZH_MODELL_BESATZUNG")) if (ContainModuleInterface *co = o->getContain())
				{
					const std::string e = bs; const size_t dp = e.find(':'); const ThingTemplate *bt = TheThingFactory->findTemplate(e.substr(0, dp).c_str());
					for (Int q = 0; bt && q < atoi(e.c_str() + dp + 1); ++q) { Object *m = TheThingFactory->newObject(bt, a->getDefaultTeam()); m->setPosition(&p); if (co->isValidContainerFor(m, TRUE)) co->addToContain(m); else fprintf(stderr, "KEIN PLATZ fuer %d\n", q + 1); }
				}
				if (getenv("ZH_MODELL_SCHILD")) if (const UpgradeTemplate *u = TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild")) o->giveUpgrade(u);
				if (s != 3) if (const char *fl = getenv("ZH_MODELL_FEIND"))
				{
					std::string e = fl; for (Int q = 0; q < zeile && e.find(',') != std::string::npos; ++q) e = e.substr(e.find(',') + 1);
					e = e.substr(0, e.find(',')); const size_t dp = e.find(':'); const Real weit = (Real)atof(e.substr(dp + 1).c_str()), w = o->getOrientation();
					Player *g = nullptr; for (Int q = 0; q < ThePlayerList->getPlayerCount(); ++q) { Player *z = ThePlayerList->getNthPlayer(q); if (!g && z != a && z != ThePlayerList->getNeutralPlayer() && z->getDefaultTeam()) g = z; }
					if (g) { a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); }
					const ThingTemplate *ft = TheThingFactory->findTemplate(e.substr(0, dp).c_str());
					if (g && ft) { Object *z = TheThingFactory->newObject(ft, g->getDefaultTeam()); Coord3D q = p; q.x += weit * cos(w); q.y += weit * sin(w); q.z = TheTerrainLogic->getGroundHeight(q.x, q.y) + (ft->isKindOf(KINDOF_AIRCRAFT) ? 90 : 0); z->setPosition(&q); z->setOrientation(w); feinde.push_back(z->getID());
						if (getenv("ZH_MODELL_FEINDSCHILD")) if (const UpgradeTemplate *u = TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild")) z->giveUpgrade(u);
						if (getenv("ZH_MODELL_FEINDSTROM")) for (BehaviorModule **m = z->getBehaviorModules(); *m; ++m) if (CreateModuleInterface *c = (*m)->getCreate()) c->onBuildComplete();
						for (Int i = 0; getenv("ZH_MODELL_FEINDSTROM") && i < 8; ++i) if (const ThingTemplate *kw = TheThingFactory->findTemplate("AmericaPowerPlant")) { Object *k3 = TheThingFactory->newObject(kw, g->getDefaultTeam()); Coord3D r = mitte; r.x += 900 + 90 * (i % 4); r.y += 1000 + 90 * (i / 4); r.z = TheTerrainLogic->getGroundHeight(r.x, r.y); k3->setPosition(&r); } }
					else feinde.push_back(INVALID_ID);
				}
				if (!getenv("ZH_MODELL_PLAN") && (s == 1 || s == 2))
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
	if (getenv("ZH_MODELL_PLAN") && (b == 60 || b == (UnsignedInt)zahl("ZH_MODELL_WECHSEL", 0)))
		for (size_t i = 0; i < eigene.size(); ++i) if (Object *o = TheGameLogic->findObjectByID(eigene[i]))
			for (BehaviorModule **m = o->getBehaviorModules(); *m; ++m) if (SpecialPowerUpdateInterface *u = (*m)->getSpecialPowerUpdateInterface())
			{
				static const UnsignedInt wahl[] = { OPTION_ONE, OPTION_TWO, OPTION_THREE };
				u->initiateIntentToDoSpecialPower(TheSpecialPowerStore->findSpecialPowerTemplate("SpecialAbilityChangeBattlePlans"), nullptr, o->getPosition(), nullptr, wahl[(i + (b == 60 ? 0 : 1)) % 3]);
			}
	if (b == 400 && getenv("ZH_MODELL_SCHILDPROBE")) if (FILE *f = fopen(getenv("ZH_MODELL_SCHILDPROBE"), "w"))	// je 100 Schaden vom Feind aus fuenf Richtungen
	{
		Object *o = TheGameLogic->findObjectByID(eigene[0]), *z = TheGameLogic->findObjectByID(feinde[0]);
		if (o && z) for (Int grad : { 0, 60, 85, 95, 180 })
		{
			const Real w = o->getOrientation() + grad * PI / 180, sv = o->getBodyModule()->getShield(), lv = o->getBodyModule()->getHealth();
			Coord3D q = *o->getPosition(), alt = *z->getPosition(); q.x += 100 * cos(w); q.y += 100 * sin(w); z->setPosition(&q);
			DamageInfo di; di.in.m_damageType = DAMAGE_ARMOR_PIERCING; di.in.m_deathType = DEATH_NORMAL; di.in.m_sourceID = z->getID(); di.in.m_amount = 100; o->attemptDamage(&di); z->setPosition(&alt);
			fprintf(f, "%d Grad: Schild %.0f -> %.0f, Leben %.0f -> %.0f\n", grad, sv, o->getBodyModule()->getShield(), lv, o->getBodyModule()->getHealth());
		}
		fclose(f);
	}
	if (const char *fa = getenv("ZH_MODELL_FAHR"))
		for (std::string e = fa; !e.empty(); e = e.find(',') == std::string::npos ? "" : e.substr(e.find(',') + 1))
			if (b == (UnsignedInt)atof(e.c_str()))
				for (size_t i = 0; i < eigene.size(); ++i) if (Object *o = TheGameLogic->findObjectByID(eigene[i])) if (AIUpdateInterface *ai = o->getAIUpdateInterface())
				{
					const Real weit = (Real)atof(e.substr(e.find(':') + 1).c_str()), w = o->getOrientation();
					Coord3D q = *o->getPosition(); q.x += weit * cos(w); q.y += weit * sin(w); q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); ai->aiMoveToPosition(&q, CMD_FROM_PLAYER);
				}
	if (!a && b > 35) if (Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))) { mitte = *w->getLocation(); mitte.x += 60; }	// aus einem Spielstand
	if (const char *li = getenv("ZH_MODELL_LISTE"))	// alle 10 Bilder alles, was lebt: vor und nach dem Laden gleich?
	{
		static FILE *lf = fopen(li, "w");
		if (lf && b % 10 == 0) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getBodyModule()) fprintf(lf, "%u %d %s %a %a %a %a\n", b, (Int)o->getID(), o->getTemplate()->getName().str(), o->getBodyModule()->getHealth(), o->getPosition()->x, o->getPosition()->y, o->getOrientation());
		if (lf) fflush(lf);
	}
	if (b == 40 && getenv("ZH_MODELL_SICHT")) ThePartitionManager->revealMapForPlayerPermanently(ThePlayerList->getLocalPlayer()->getPlayerIndex());
	if (const char *an = getenv("ZH_MODELL_ANGRIFF"))
		for (size_t i = 0; i < eigene.size() && i < feinde.size(); ++i) if (Object *o = TheGameLogic->findObjectByID(eigene[i])) if (AIUpdateInterface *ai = o->getAIUpdateInterface())
		{
			Object *z = TheGameLogic->findObjectByID(feinde[i]); if (b == 36) ai->setAttitude(ATTITUDE_PASSIVE);
			if (z && b == (UnsignedInt)atof(an)) ai->aiAttackObject(z, 9999, CMD_FROM_PLAYER);
		}
	if (const char *fh = getenv("ZH_MODELL_FEINDHILFE"))
	{
		const std::string e = fh; const size_t dp = e.find(':');
		Object *z = b == (UnsignedInt)atof(e.substr(dp + 1).c_str()) && !feinde.empty() ? TheGameLogic->findObjectByID(feinde[0]) : nullptr;
		const ThingTemplate *t = z ? TheThingFactory->findTemplate(e.substr(0, dp).c_str()) : nullptr;
		if (t)
		{
			Object *o = TheThingFactory->newObject(t, z->getTeam()); Coord3D q = *z->getPosition(); q.y += t->isKindOf(KINDOF_STRUCTURE) ? 140 : 40; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); o->setPosition(&q); o->setOrientation(0);
			for (BehaviorModule **m = o->getBehaviorModules(); *m; ++m) if (CreateModuleInterface *c = (*m)->getCreate()) c->onBuildComplete();
			if (t->isKindOf(KINDOF_STRUCTURE)) z->getAIUpdateInterface()->aiGetRepaired(o, CMD_FROM_PLAYER);
		}
	}
	for (const char *was : { "ZH_MODELL_ZIEL", "ZH_MODELL_FEINDFAHR" }) if (const char *zi = getenv(was))
		for (std::string e = zi; !e.empty(); e = e.find(',') == std::string::npos ? "" : e.substr(e.find(',') + 1))
			if (b == (UnsignedInt)atof(e.c_str()))
			{
				Real vor = 0, seit = 0; sscanf(e.c_str(), "%*d:%f:%f", &vor, &seit); const Bool ziel = was[10] == 'Z';
				const std::vector<ObjectID> &wer = ziel ? eigene : feinde;
				for (size_t i = 0; i < wer.size(); ++i) if (Object *o = TheGameLogic->findObjectByID(wer[i])) if (AIUpdateInterface *ai = o->getAIUpdateInterface())
				{
					const Real w = o->getOrientation(); Coord3D q = *o->getPosition(); q.x += vor * cos(w) - seit * sin(w); q.y += vor * sin(w) + seit * cos(w); q.z = TheTerrainLogic->getGroundHeight(q.x, q.y);
					if (ziel) ai->aiAttackPosition(&q, NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER); else ai->aiMoveToPosition(&q, CMD_FROM_PLAYER);
				}
			}
	if (const char *lk = getenv("ZH_MODELL_LUFTLOG"))	// Leben, Abstand und Hoehe der Flieger, dazu die Waffe der eigenen Einheiten
	{
		static FILE *lf = fopen(lk, "w"); static std::map<ObjectID, Real> alt;
		if (lf && b % 5 == 0) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
		{
			Object *e = eigene.empty() ? nullptr : TheGameLogic->findObjectByID(eigene[0]); if (!e) break;
			const Real dx = o->getPosition()->x - e->getPosition()->x, dy = o->getPosition()->y - e->getPosition()->y;
			if (o->isKindOf(KINDOF_AIRCRAFT) && std::find(eigene.begin(), eigene.end(), o->getID()) == eigene.end())
			{
				const Real l = o->getBodyModule()->getHealth(); auto it = alt.find(o->getID());
				if (it == alt.end() || it->second != l || b % 30 == 0) fprintf(lf, "%u Flieger %s %d Leben %.1f/%.1f Abstand %.0f hoch %.0f%s\n", b, o->getTemplate()->getName().str(), (Int)o->getID(), l, o->getBodyModule()->getMaxHealth(), sqrtf(dx * dx + dy * dy), o->getHeightAboveTerrain(), o->isEffectivelyDead() ? " TOT" : "");
				alt[o->getID()] = l;
			}
			else if (o->isKindOf(KINDOF_PROJECTILE)) fprintf(lf, "%u Geschoss %d Abstand %.0f hoch %.0f\n", b, (Int)o->getID(), sqrtf(dx * dx + dy * dy), o->getHeightAboveTerrain());
			else if (std::find(eigene.begin(), eigene.end(), o->getID()) != eigene.end()) if (const Weapon *w = o->getCurrentWeapon())
			{
				Object *z = o->getAIUpdateInterface() ? o->getAIUpdateInterface()->getCurrentVictim() : nullptr;
				fprintf(lf, "%u Eigene %d Munition %u Zustand %d Ziel %d Leben %.0f\n", b, (Int)o->getID(), w->getRemainingAmmo(), (Int)w->getStatus(), z ? (Int)z->getID() : 0, o->getBodyModule()->getHealth());
			}
		}
		if (lf) fflush(lf);
	}
	static ObjectID opfer = INVALID_ID;	// ZH_MODELL_VERRAT: 20 Bilder nach dem Erscheinen
	if (getenv("ZH_MODELL_VERRAT") && opfer != INVALID_ID && !eigene.empty() && b == (UnsignedInt)atof(getenv("ZH_MODELL_FLUG")) + 20)
		if (Object *o = TheGameLogic->findObjectByID(eigene[0])) if (Object *z = TheGameLogic->findObjectByID(opfer)) o->getAIUpdateInterface()->aiForceAttackObject(z, NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER);
	if (const char *fg = getenv("ZH_MODELL_FLUG"))	// Gegnerische Flieger im Schwarm, fliegen ueber das erste Objekt hinweg
		for (std::string e = fg; !e.empty(); e = e.find(',') == std::string::npos ? "" : e.substr(e.find(',') + 1))
			if (b == (UnsignedInt)atof(e.c_str())) if (Object *o = eigene.empty() ? nullptr : TheGameLogic->findObjectByID(eigene[0]))
			{
				char n[128] = ""; Int zahlF = 1; Real weit = 400; sscanf(e.c_str(), "%*d:%127[^:]:%d:%f", n, &zahlF, &weit);
				Player *g = nullptr; for (Int q = 0; q < ThePlayerList->getPlayerCount(); ++q) { Player *z = ThePlayerList->getNthPlayer(q); if (!g && z != a && z != ThePlayerList->getNeutralPlayer() && z->getDefaultTeam()) g = z; }
				if (getenv("ZH_MODELL_VERRAT")) g = a; else if (g) { a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); }
				const ThingTemplate *ft = TheThingFactory->findTemplate(n); if (!ft) fprintf(stderr, "FEHLT %s\n", n);
				const Real w = o->getOrientation(), c = cos(w), s = sin(w);
				for (Int i = 0; g && ft && i < zahlF; ++i)
				{
					Object *z = TheThingFactory->newObject(ft, g->getDefaultTeam()); const Real v = weit + 45 * (i / 3), y = 45 * (i % 3 - 1);
					Coord3D q = *o->getPosition(); q.x += v * c - y * s; q.y += v * s + y * c; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y) + 100; z->setPosition(&q); z->setOrientation(w + PI);
					q = *o->getPosition(); q.x -= 500 * c + y * s; q.y -= 500 * s - y * c; if (AIUpdateInterface *ai = z->getAIUpdateInterface()) ai->aiMoveToPosition(&q, CMD_FROM_PLAYER);
					if (i == 0) opfer = z->getID();
				}
			}
	if (b == (UnsignedInt)zahl("ZH_MODELL_ABRISS", 0)) ThePartitionManager->revealMapForPlayerPermanently(ThePlayerList->getLocalPlayer()->getPlayerIndex());
	if (const char *kn = getenv("ZH_MODELL_ZIELEN"))	// den ersten Eigenen waehlen und seinen Knopf druecken, der ein Ziel braucht
	{
		char n[128] = ""; Int wann = 0; sscanf(kn, "%d:%127s", &wann, n);
		Object *o = eigene.empty() ? nullptr : TheGameLogic->findObjectByID(eigene[0]);
		if (o && b == (UnsignedInt)wann)
		{
			TheInGameUI->selectDrawable(o->getDrawable()); const CommandButton *k = TheControlBar->findCommandButton(n); if (!k) fprintf(stderr, "FEHLT %s\n", n);
			TheInGameUI->setGUICommand(k);
		}
	}
	if (const char *oc = getenv("ZH_MODELL_OCL"))	// Verstaerkung vom Kartenrand rufen, etwa den Exosuit-Abwurf
	{
		char n[128] = ""; Int wann = 0; Real vor = 0; sscanf(oc, "%d:%127[^:]:%f", &wann, n, &vor);
		Object *o = eigene.empty() ? nullptr : TheGameLogic->findObjectByID(eigene[0]);
		if (o && b == (UnsignedInt)wann)
		{
			const ObjectCreationList *l = TheObjectCreationListStore->findObjectCreationList(n); if (!l) fprintf(stderr, "FEHLT %s\n", n);
			Coord3D z = *o->getPosition(); z.x += vor; z.z = TheTerrainLogic->getGroundHeight(z.x, z.y); const Coord3D r = TheTerrainLogic->findClosestEdgePoint(o->getPosition());
			ObjectCreationList::create(l, o, &r, &z, 0.0f);
		}
	}
	if (b == (UnsignedInt)zahl("ZH_MODELL_KUPPEL", 0) || b == (UnsignedInt)zahl("ZH_MODELL_ABRISS", 0))
		for (size_t i = 0; i < eigene.size(); ++i) if (Object *o = TheGameLogic->findObjectByID(eigene[i]))
		{
			if (b == (UnsignedInt)zahl("ZH_MODELL_ABRISS", 0)) { o->kill(); continue; }
			Coord3D q = *o->getPosition(); q.x += 260 * cos(o->getOrientation()); q.y += 260 * sin(o->getOrientation()); q.z = TheTerrainLogic->getGroundHeight(q.x, q.y);
			for (BehaviorModule **m = o->getBehaviorModules(); *m; ++m) if (SpecialPowerModuleInterface *u = (*m)->getSpecialPower()) u->doSpecialPowerAtLocation(&q, 0, 0);
		}
	// Echter Betrieb: das heile Gebaeude jeder Reihe baut eine Einheit, ein beschaedigter Vanguard laesst sich reparieren, ein verletzter Cyborg heilen
	static const char *lp = getenv("ZH_MODELL_BETRIEB"); if (lp)
	{
		static FILE *f = fopen(lp, "w"); static ObjectID haus[3] = {}, gast[2] = {};
		static const char *hn[] = { "Zentrale", "Kaserne", getenv("ZH_MODELL_WERK") ? getenv("ZH_MODELL_WERK") : "Waffenfabrik" }, *en[] = { "Bulldozer", "Cyborg", getenv("ZH_MODELL_BAU") ? getenv("ZH_MODELL_BAU") : "Vanguard" };
		auto tt = [](const char *n) { if (getenv("ZH_MODELL_USA")) { if (!strcmp(n, "Nachschub")) return TheThingFactory->findTemplate("AmericaSupplyCenter"); if (!strcmp(n, "Transporter")) return TheThingFactory->findTemplate("AmericaVehicleChinook"); } return TheThingFactory->findTemplate((std::string("JudgementMercer") + n).c_str()); };
		if (b == 60)
		{
			a->getMoney()->deposit(100000); a->setCanBuildUnits(TRUE); a->setCanBuildBase(TRUE); for (const char *sc : { "SCIENCE_JudgementSuperMech", "SCIENCE_JudgementSonne" }) a->grantScience(TheScienceStore->getScienceFromInternalName(sc));
			for (Int i = 0; i < 3; ++i) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
				if (o->getTemplate() == tt(hn[i]) && o->getBodyModule()->getHealth() == o->getBodyModule()->getMaxHealth() && !o->testStatus(OBJECT_STATUS_UNDER_CONSTRUCTION)) haus[i] = o->getID();
			for (Int i = 0; i < 3; ++i) if (Object *o = TheGameLogic->findObjectByID(haus[i])) { ProductionUpdateInterface *pu = o->getProductionUpdateInterface(); fprintf(f, "%u %s Auftrag %s kann %d, moeglich %d, Spieler %d: %d\n", b, hn[i], en[i], (Int)TheBuildAssistant->canMakeUnit(o, tt(en[i])), (Int)TheBuildAssistant->isPossibleToMakeUnit(o, tt(en[i])), (Int)a->canBuild(tt(en[i])), pu ? (Int)pu->queueCreateUnit(tt(en[i]), pu->requestUniqueUnitID()) : -1); }
			for (Int i = 0; i < 2; ++i) if (Object *h = TheGameLogic->findObjectByID(haus[i ? 1 : 2]))
			{
				Object *o = TheThingFactory->newObject(tt(i ? "Cyborg" : "Vanguard"), a->getDefaultTeam()); Coord3D q = *h->getPosition(); const Real w = h->getOrientation(); q.x += 150 * cos(w) - 60 * sin(w); q.y += 150 * sin(w) + 60 * cos(w); q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); o->setPosition(&q); gast[i] = o->getID();
				DamageInfo di; di.in.m_damageType = DAMAGE_UNRESISTABLE; di.in.m_deathType = DEATH_NORMAL; di.in.m_sourceID = INVALID_ID; di.in.m_amount = o->getBodyModule()->getMaxHealth() * 0.6f; o->attemptDamage(&di);
				if (i) o->getAIUpdateInterface()->aiGetHealed(h, CMD_FROM_PLAYER); else o->getAIUpdateInterface()->aiGetRepaired(h, CMD_FROM_PLAYER);
			}
		}
		if (b > 60 && b % 15 == 0) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
		{
			Int nr = -1, g = 0; for (Int i = 0; i < 3; ++i) if (o->getTemplate() == tt(en[i])) nr = i;
			if (o->getID() == gast[0]) { nr = 2; g = 1; } if (o->getID() == gast[1]) { nr = 1; g = 1; }
			Object *h = nr >= 0 ? TheGameLogic->findObjectByID(haus[nr]) : nullptr; if (!h) continue;
			const Real w = h->getOrientation(), dx = o->getPosition()->x - h->getPosition()->x, dy = o->getPosition()->y - h->getPosition()->y;	// Ort im Mass des Gebaeudes
			fprintf(f, "%u %s%s %.0f %.0f hoch %.1f Leben %.0f drin %d Tor %d%d%d\n", b, g ? "Gast " : "neu ", o->getTemplate()->getName().str(), dx * cos(w) + dy * sin(w), dy * cos(w) - dx * sin(w), o->getHeightAboveTerrain(), o->getBodyModule()->getHealth(), o->getContainedBy() ? 1 : 0,
				(Int)h->getDrawable()->getModelConditionFlags().test(MODELCONDITION_DOOR_1_OPENING), (Int)h->getDrawable()->getModelConditionFlags().test(MODELCONDITION_DOOR_1_WAITING_OPEN), (Int)h->getDrawable()->getModelConditionFlags().test(MODELCONDITION_DOOR_1_CLOSING));
		}
		static ObjectID platz = INVALID_ID, lager = INVALID_ID; static UnsignedInt geldVorher = 0;
		if (b == 60)
		{
			for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getBodyModule() && o->getBodyModule()->getHealth() == o->getBodyModule()->getMaxHealth() && !o->testStatus(OBJECT_STATUS_UNDER_CONSTRUCTION)) { if (o->getTemplate() == tt("Flugplatz")) platz = o->getID(); if (o->getTemplate() == tt("Nachschub")) lager = o->getID(); }
			if (platz != INVALID_ID) { Object *o = TheThingFactory->newObject(tt("Strategiezentrum"), a->getDefaultTeam()); Coord3D p = mitte; p.x += 900; p.y += 1000; p.z = TheTerrainLogic->getGroundHeight(p.x, p.y); o->setPosition(&p); }	// der Bomber braucht es
			if (Object *h = TheGameLogic->findObjectByID(platz)) { ProductionUpdateInterface *pu = h->getProductionUpdateInterface(); for (const char *n : { "Raptor", "Abfangjaeger", "Bomber", "Raptor" }) fprintf(f, "%u Flugplatz Auftrag %s %d\n", b, n, (Int)pu->queueCreateUnit(tt(n), pu->requestUniqueUnitID())); }
			if (Object *h = TheGameLogic->findObjectByID(lager)) if (const ThingTemplate *t = TheThingFactory->findTemplate("SupplyWarehouse"))
			{
				Object *o = TheThingFactory->newObject(t, ThePlayerList->getNeutralPlayer()->getDefaultTeam()); Coord3D q = *h->getPosition(); const Real w = h->getOrientation(); q.x += 420 * cos(w); q.y += 420 * sin(w); q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); o->setPosition(&q);
				ProductionUpdateInterface *pu = h->getProductionUpdateInterface(); fprintf(f, "%u Nachschub Auftrag %d\n", b, (Int)pu->queueCreateUnit(tt("Transporter"), pu->requestUniqueUnitID()));
			}
			geldVorher = a->getMoney()->countMoney();
		}
		const Bool los = b == (UnsignedInt)zahl("ZH_MODELL_START", 2400);
		if (b > 60 && (los || b % 15 == 0)) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
		{
			const Bool jet = o->getTemplate() == tt("Raptor") || o->getTemplate() == tt("Abfangjaeger") || o->getTemplate() == tt("Bomber"), sammler = o->getTemplate() == tt("Transporter");
			Object *h = TheGameLogic->findObjectByID(jet ? platz : sammler ? lager : INVALID_ID); if (!h) continue;
			const Real w = h->getOrientation(), dx = o->getPosition()->x - h->getPosition()->x, dy = o->getPosition()->y - h->getPosition()->y;
			if (los && jet) { Coord3D q = *h->getPosition(); q.x += 500 * cos(w); q.y += 500 * sin(w); o->getAIUpdateInterface()->aiMoveToPosition(&q, CMD_FROM_PLAYER); }
			Int tore = 0; for (Int i = 0; i < 4; ++i) { const auto &m = h->getDrawable()->getModelConditionFlags(); const Int z = i * (MODELCONDITION_DOOR_2_OPENING - MODELCONDITION_DOOR_1_OPENING); tore = tore * 10 + (m.test((ModelConditionFlagType)(MODELCONDITION_DOOR_1_OPENING + z)) ? 1 : m.test((ModelConditionFlagType)(MODELCONDITION_DOOR_1_WAITING_OPEN + z)) ? 2 : m.test((ModelConditionFlagType)(MODELCONDITION_DOOR_1_CLOSING + z)) ? 3 : 0); }
			fprintf(f, "%u %s#%d %.0f %.0f hoch %.1f Tore %04d Geld %d Kisten %d\n", b, o->getTemplate()->getName().str() + 15, (Int)o->getID(), dx * cos(w) + dy * sin(w), dy * cos(w) - dx * sin(w), o->getHeightAboveTerrain(), tore, (Int)a->getMoney()->countMoney() - (Int)geldVorher, o->getAIUpdateInterface()->getSupplyTruckAIInterface() ? (Int)o->getAIUpdateInterface()->getSupplyTruckAIInterface()->getNumberBoxes() : -1);
		}
		if (b > 40 && b % 15 == 0) for (size_t i = 0; i < feinde.size() && i < eigene.size(); ++i)
		{
			Object *o = TheGameLogic->findObjectByID(eigene[i]), *z = TheGameLogic->findObjectByID(feinde[i]); if (!o) continue;
			Real tw = 0, tn = 0; if (o->getAIUpdateInterface()) o->getAIUpdateInterface()->getTurretRotAndPitch(TURRET_MAIN, &tw, &tn);
			fprintf(f, "%u %s %d Turm %.0f/%.0f Feind %s Leben %.0f hoch %.0f\n", b, o->getTemplate()->getName().str() + 15, (Int)i, tw * 57.2958f, tn * 57.2958f, z ? z->getTemplate()->getName().str() : "-", z ? z->getBodyModule()->getHealth() : 0.0f, z ? z->getHeightAboveTerrain() : 0.0f);
		}
		fflush(f);
	}
	if (TheTacticalView && !TheGlobalData->m_headless) { TheTacticalView->setZoom(zahl("ZH_MODELL_ZOOM", 0.5f)); TheTacticalView->setAngle(zahl("ZH_MODELL_WINKEL", 0)); Coord3D k = mitte; k.y += zahl("ZH_MODELL_BLICK", 0); k.x += zahl("ZH_MODELL_BLICKX", 0); TheTacticalView->lookAt(&k); }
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
