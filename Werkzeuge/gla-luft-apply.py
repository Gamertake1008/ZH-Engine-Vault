"""TEST-ONLY, NIE einchecken (Kollege 2026-12-22). GLA-Luftwaffe pruefen; feste Kamera ist dabei.
   python gla-luft-apply.py <repo>      Zuruecksetzen: git checkout -- .
ZH_GLA_LOG=<Datei>  Protokoll (absoluter Pfad)
ZH_GLA_SZENE=1      Bild 30: vier Flugplaetze mit je 2 Jaegern, 2 Bombern, Drohne, Heli; Bild 60: Arbeiter baut einen Platz;
                    Bild 3000: Angriffsbefehle; Bild 5000: der gebaute Platz wird zerstoert (Loch, Wiederaufbau)
ZH_GLA_KI=1         alle Computergegner werden brutale GLA (Reihe: GLA, Gift, Sprengstoff, Tarn)
ZH_BAU_SCHNEE, ZH_BAU_NACHT  Wetter und Tageszeit"""
import sys, subprocess
repo = sys.argv[1]
subprocess.check_call([sys.executable, 'D:/ZH-Messung/werkzeuge/kamera-fest-apply.py', repo])
p = repo + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
s = open(p, 'rb').read().decode('latin-1'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
def r(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
r('	populateRandomSideAndColor( TheGameInfo );\n', '''	if (getenv("ZH_GLA_KI") && TheGameInfo)
	{
		static const char *fr[] = { "FactionGLA", "FactionGLAToxinGeneral", "FactionGLADemolitionGeneral", "FactionGLAStealthGeneral" };
		for (Int i = 0, n = 0; i < MAX_SLOTS; ++i)
		{
			GameSlot *sl = TheGameInfo->getSlot(i);
			if (!sl || !sl->isAI()) continue;
			for (Int t = 0; t < ThePlayerTemplateStore->getPlayerTemplateCount(); ++t)
				if (ThePlayerTemplateStore->getNthPlayerTemplate(t)->getName() == fr[n % 4]) { sl->setState(SLOT_BRUTAL_AI); sl->setPlayerTemplate(t); }
			++n;
		}
	}
	populateRandomSideAndColor( TheGameInfo );
''')
r('void GameLogic::update()\n{\n', r'''// TEST-ONLY
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/DozerAIUpdate.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Weapon.h"
#include "GameClient/GameClient.h"
#include "Common/GlobalData.h"
#include "Common/PlayerTemplate.h"
#include <cstdlib>
#include <cstdio>
#include <map>
static Object *zhNeu(const char *n, Player *p, Real x, Real y, Real w)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(n); if (!t) return nullptr;
	Object *o = TheThingFactory->newObject(t, p->getDefaultTeam()); if (!o) return nullptr;
	Coord3D pos; pos.x = x; pos.y = y; pos.z = TheTerrainLogic->getGroundHeight(x, y); o->setOrientation(w); o->setPosition(&pos); return o;
}
static void zhGla()
{
	static const char *log = getenv("ZH_GLA_LOG"); static FILE *f = nullptr; static ObjectID platz[5], ziel[4][6]; static std::map<ObjectID, Int> bekannt;
	if (!log || !TheGameLogic->isInGame()) return;
	if (!f) { f = fopen(log, "w"); if (!f) return; setvbuf(f, nullptr, _IONBF, 0); }
	const UnsignedInt b = TheGameLogic->getFrame();
	static const char *V[] = { "", "Chem_", "Slth_", "Demo_" }; static const char *E[] = { "Jaeger", "Bomber", "S", "S", "Drohne", "Heli", "Quadro" }; static const char *SP[] = { "Gyro", "Sprueher", "Segler", "Fliegbombe" };
	if (b == 1) for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); fprintf(f, "SPIELER %d %s typ%d\n", i, q->getSide().str(), (int)q->getPlayerType()); }
	if (getenv("ZH_GLA_SZENE"))
	{
		static Player *p = nullptr, *g = nullptr;
		if (b == 30)
		{
			if (getenv("ZH_BAU_SCHNEE")) TheWritableGlobalData->m_weather = WEATHER_SNOWY;
			if (getenv("ZH_BAU_NACHT")) { TheWritableGlobalData->setTimeOfDay(TIME_OF_DAY_NIGHT); TheGameClient->setTimeOfDay(TIME_OF_DAY_NIGHT); }
			for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue; if (q->getSide().compareNoCase("Civilian") == 0) g = q; else if (q->getPlayerType() == PLAYER_HUMAN && !p && q->getSide().compareNoCase("Observer") != 0) p = q; }
			if (p && g) { p->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(p, ENEMIES); }
			fprintf(f, "Mensch %p Gegner %p\n", (void*)p, (void*)g); if (!p || !g) { fflush(f); return; }
			p->getMoney()->deposit(200000);
			for (Int v = 0; v < 4; ++v)
			{
				AsciiString n; n.format("%sJudgementGlaFlugplatz", V[v]); Object *o = zhNeu(n.str(), p, 700.f + 400.f * v, 900.f, -0.785f); if (!o) { fprintf(f, "FEHLT %s\n", n.str()); continue; }
				platz[v] = o->getID(); 
				const Real x = 700.f + 400.f * v; static const char *Z[] = { "AmericaVehicleChinook", "AmericaBarracks", "AmericaVehicleDozer", "AmericaVehicleDozer" };
				static const char *S[] = { "AmericaVehicleComanche", "AmericaBarracks", "AmericaTankCrusader", "AmericaTankCrusader" };
				for (Int z = 0; z < 4; ++z) { Object *q = zhNeu(getenv("ZH_GLA_SCHARF") ? S[z] : Z[z], g, x - 120.f + 80.f * z, 1700.f + 60.f * z, 0.f); if (q) { ziel[v][z] = q->getID(); if (z != 1) q->setDisabled(DISABLED_HELD); } }
			}
		}
		if (b == 40 && p) for (Int v = 0; v < 4; ++v)
		{
			Object *o = TheGameLogic->findObjectByID(platz[v]); if (!o) continue; ProductionUpdateInterface *pu = o->getProductionUpdateInterface(); AsciiString n;
			for (Int e = 0; e < 7; ++e) { n.format("%sJudgementGla%s", V[v], E[e][1] ? E[e] : SP[v]); const ThingTemplate *t = TheThingFactory->findTemplate(n); fprintf(f, "%u Auftrag %s %d\n", b, n.str(), t ? (int)pu->queueCreateUnit(t, pu->requestUniqueUnitID()) : -1); }
		}
		if (b == 50 && p) zhNeu("GLAArmsDealer", p, 420.f, 1300.f, 0.f);
		if (b == 60 && p)
		{
			zhNeu("Demo_GLAInfantryWorker", p, 560.f, 1230.f, 0.f); Object *w = zhNeu("GLAInfantryWorker", p, 620.f, 1230.f, 0.f); Coord3D pos; pos.x = 780.f; pos.y = 1330.f; pos.z = TheTerrainLogic->getGroundHeight(pos.x, pos.y);
			DozerAIInterface *d = w && w->getAI() ? w->getAI()->getDozerAIInterface() : nullptr; Object *o = d ? d->construct(TheThingFactory->findTemplate("JudgementGlaFlugplatz"), &pos, -0.785f, p, FALSE) : nullptr;
			platz[4] = o ? o->getID() : INVALID_ID; fprintf(f, "%u Bau %s\n", b, o ? "begonnen" : "NICHT begonnen");
		}
		if (b == 5000 && platz[4] != INVALID_ID) if (Object *o = TheGameLogic->findObjectByID(platz[4])) o->kill();
		if (b == 3000 || b == 3010)
			for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
			{
				const char *n = o->getTemplate()->getName().str(), *m = strstr(n, "JudgementGla"); if (!m || !o->isKindOf(KINDOF_AIRCRAFT) || !o->getAI()) continue;
				Int v = 0; for (Int k = 1; k < 4; ++k) if (!strncmp(n, V[k], 5)) v = k; m += 12;
				const Int z = !strcmp(m, "Jaeger") ? (o->getID() % 2 ? 0 : 2) : !strcmp(m, "Bomber") || !strcmp(m, "Segler") || !strcmp(m, "Fliegbombe") ? 1 : !strcmp(m, "Drohne") ? 2 : 3;
				Object *q = TheGameLogic->findObjectByID(ziel[v][z]); if (b == 3000 && q) { o->getAI()->aiAttackObject(q, NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER); fprintf(f, "%u Angriff %s %d -> %s\n", b, n, (int)o->getID(), q->getTemplate()->getName().str()); }
			}
		if (b == 6500 && p && g) for (Int v = 0; v < 4; ++v)	// zweite Welle: frische Ziele fuer die Spezialgeraete
		{
			static const char *Z[] = { "AmericaVehicleChinook", "AmericaBarracks", "AmericaVehicleDozer", "AmericaVehicleDozer", "AmericaInfantryPilot", "Slth_GLAInfantryRebel" };
			for (Int z = 0; z < 6; ++z) { if (Object *q = TheGameLogic->findObjectByID(ziel[v][z])) TheGameLogic->destroyObject(q); Object *q = zhNeu(Z[z], g, 580.f + 400.f * v + 80.f * (z % 4), 1700.f + 60.f * z, 0.f); ziel[v][z] = q ? q->getID() : INVALID_ID; if (q && z != 1 && z != 5) q->setDisabled(DISABLED_HELD); }
		}
		if ((b == 6510 || b == 7300) && p)
			for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
			{
				const char *n = o->getTemplate()->getName().str(), *m = strstr(n, "JudgementGla"); if (!m || o->getControllingPlayer() != p || !o->isKindOf(KINDOF_AIRCRAFT) || !o->getAI()) continue;
				Int v = 0; for (Int k = 1; k < 4; ++k) if (!strncmp(n, V[k], 5)) v = k; m += 12;
				const Int z = !strcmp(m, "Segler") || !strcmp(m, "Fliegbombe") ? 1 : !strcmp(m, "Sprueher") ? 3 : !strcmp(m, "Gyro") ? 2 : !strcmp(m, "Quadro") ? (v == 1 ? 4 : v == 2 ? 5 : 3) : -1; if (z < 0 || (!strcmp(m, "Fliegbombe")) != (b == 7300)) continue;
				Object *q = TheGameLogic->findObjectByID(ziel[v][z]); if (!q) continue;
				if (z == 5) o->getAI()->aiMoveToPosition(q->getPosition(), CMD_FROM_PLAYER); else o->getAI()->aiAttackObject(q, NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER);
				fprintf(f, "%u Angriff %s %d -> %s\n", b, n, (int)o->getID(), q->getTemplate()->getName().str());
			}
		if (b >= 6500 && b % 100 == 0) if (Object *q = TheGameLogic->findObjectByID(ziel[2][5])) fprintf(f, "%u REBELL getarnt %d entdeckt %d\n", b, (int)q->testStatus(OBJECT_STATUS_STEALTHED), (int)q->testStatus(OBJECT_STATUS_DETECTED));
		if (b % 100 == 0 && b >= 3000) for (Int v = 0; v < 4; ++v) { fprintf(f, "%u ZIEL %d", b, v); for (Int z = 0; z < 6; ++z) { Object *q = TheGameLogic->findObjectByID(ziel[v][z]); fprintf(f, " %.0f", q ? q->getBodyModule()->getHealth() : -1.f); } fprintf(f, "\n"); }
	}
	if (b % 10 == 0)
	{
		std::map<ObjectID, Int> jetzt;
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
		{
			const char *n = o->getTemplate()->getName().str(); if (!strstr(n, "JudgementGla") || strstr(n, "Fass") && !strstr(n, "bomber") && !strstr(n, "Bomber")) continue;
			jetzt[o->getID()] = 1; Player *q = o->getControllingPlayer(); const Coord3D *c = o->getPosition();
			if (!bekannt.count(o->getID())) fprintf(f, "%u NEU %s %d Spieler %d bei %.0f,%.0f\n", b, n, (int)o->getID(), q ? q->getPlayerIndex() : -1, c->x, c->y);
			if (getenv("ZH_GLA_SZENE") || b % 300 == 0) { Weapon *w = o->getCurrentWeapon(); fprintf(f, "%u %s %d %.0f %.0f %.1f w%.2f L%.0f M%d H%.1f%s\n", b, n, (int)o->getID(), c->x, c->y, c->z, o->getOrientation(), o->getBodyModule() ? o->getBodyModule()->getHealth() : 0.f, w ? (int)w->getRemainingAmmo() : -1, o->getHeightAboveTerrain(), o->testStatus(OBJECT_STATUS_UNDER_CONSTRUCTION) ? " IM_BAU" : o->testStatus(OBJECT_STATUS_STEALTHED) ? " getarnt" : ""); }
		}
		for (auto &k : bekannt) if (!jetzt.count(k.first)) fprintf(f, "%u WEG %d\n", b, (int)k.first);
		bekannt = jetzt; if (b % 100 == 0) fflush(f);
	}
}
void GameLogic::update()
{
''')
r('	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	zhGla(); // TEST-ONLY\n')
open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
p = repo + '/GeneralsMD/Code/GameEngine/Source/GameClient/GameClient.cpp'
s = open(p, 'rb').read().decode('latin-1'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
r('static void zhFesteKamera()\n{\n', '''#include "GameClient/ControlBar.h"
#include "GameClient/InGameUI.h"
#include "Common/PlayerList.h"
#include "Common/Player.h"
static void zhFesteKamera()
{
	// ZH_GLA_WAHL=Bild:Objektname;... : Zuschauer wird zum Spieler und waehlt das Objekt (Bedienleiste)
	if (const char *l = getenv("ZH_GLA_WAHL"))
	{
		static UnsignedInt fertig = 0; char n[80]; unsigned b;
		if (TheGameLogic->isInGame()) for (; l && sscanf(l, "%u:%79[^;]", &b, n) == 2; l = strchr(l, ';'), l = l ? l + 1 : l)
			if (b <= TheGameLogic->getFrame() && b > fertig)
			{
				fertig = b;
				for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
					if (o->getTemplate()->getName() == n && o->getDrawable() && o->getControllingPlayer()->getPlayerType() == PLAYER_HUMAN)
					{ ThePlayerList->setLocalPlayer(o->getControllingPlayer()); TheInGameUI->deselectAllDrawables(); TheInGameUI->selectDrawable(o->getDrawable()); TheControlBar->setControlBarSchemeByPlayer(o->getControllingPlayer()); TheControlBar->markUIDirty(); break; }
			}
	}
	// ZH_GLA_KAMERA=Bild:x,y,zoom;Bild:x,y,zoom... (aufsteigend)
	if (const char *l = getenv("ZH_GLA_KAMERA"))
	{
		if (TheTacticalView == nullptr || !TheGameLogic->isInGame()) return;
		Coord3D k; k.z = 0; float zo = 0, x, y, z; unsigned b;
		for (; l && sscanf(l, "%u:%f,%f,%f", &b, &x, &y, &z) == 4; l = strchr(l, ';'), l = l ? l + 1 : l) if (b <= TheGameLogic->getFrame()) { k.x = x; k.y = y; zo = z; }
		if (zo > 0) { TheTacticalView->setZoom(zo); TheTacticalView->lookAt(&k); }
		return;
	}
''')
open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
p = repo + '/Core/GameEngineDevice/Source/W3DDevice/GameClient/Drawable/Draw/W3DModelDraw.cpp'
s = open(p, 'rb').read().decode('latin-1'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
r('	if (info.m_recoilBone || info.m_muzzleFlashBone)\n	{\n		//DEBUG_LOG(("START', '''	if ((info.m_recoilBone || info.m_muzzleFlashBone) && (size_t)specificBarrelToUse >= m_weaponRecoilInfoVec[wslot].size())
	{ if (FILE *f = fopen("D:/ZH-Messung/gla-luft/log/rueckstoss.txt", "a")) { fprintf(f, "Bild %u %s Slot %d Lauf %d von %d Rueckstoss %d Modell %s RO %p\\n", TheGameLogic->getFrame(), getDrawable()->getTemplate()->getName().str(), (int)wslot, specificBarrelToUse, (int)wbvec.size(), (int)m_weaponRecoilInfoVec[wslot].size(), m_curState->m_modelName.str(), (void*)m_renderObject); fclose(f); } return handled; }
	if (info.m_recoilBone || info.m_muzzleFlashBone)\n	{\n		//DEBUG_LOG(("START''')
open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
print('GLA-Luft-Test eingespielt')
