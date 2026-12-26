# TEST-ONLY Schaden der Flugabwehr in 5 und 20 s gegen ein festgehaltenes Luftziel, 2026-12-26. Nie committen.
#   python luft-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Start: ZH_FAHR_KARTE=<Karte> ZH_STOER=<ausgabe.txt> ZH_WER=<Objekt>[,...hoechstens 6] ZH_ZIEL=<Flugzeug> generalszh.exe -mute -headless -mod <Ordner>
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
	const char *art = getenv("ZH_STOER_ART"); if (!art) art = "raptor"; (void)art;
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
	//static ObjectID ziel = INVALID_ID, schuetze = INVALID_ID; static ObjectID z[4] = { INVALID_ID, INVALID_ID, INVALID_ID, INVALID_ID };
	struct Paar { ObjectID wer, ziel; std::string name; Real start, summe; UnsignedInt erst; Coord3D ort; }; static std::vector<Paar> paare;
	if (b == 60)
	{
		ThePartitionManager->revealMapForPlayer(a->getPlayerIndex());
		for (Int i = 0; i < 4; ++i) stObjekt(nullptr, "JudgementMercerReaktor", a, -400, -300 + 150 * i);
		std::string l = getenv("ZH_WER"); Int i = 0;
		for (size_t p = 0; p < l.size(); ++i)
		{
			size_t e = l.find(',', p); if (e == std::string::npos) e = l.size();
			Paar q; q.name = l.substr(p, e - p); p = e + 1; q.summe = 0; q.erst = 0;
			Object *w = stObjekt(nullptr, q.name.c_str(), a, 0, -500 + 200 * i), *o = stObjekt(nullptr, getenv("ZH_ZIEL"), g, 150, -500 + 200 * i);
			if (!w || !o) continue;
			q.wer = w->getID(); q.ziel = o->getID(); q.ort = *o->getPosition(); q.ort.z += 80; o->getBodyModule()->setMaxHealth(1000000, FULLY_HEAL); q.start = o->getBodyModule()->getHealth();
			if (AIUpdateInterface *ai = o->getAIUpdateInterface()) ai->setAttitude(ATTITUDE_SLEEP);
			paare.push_back(q);
		}
	}
	if (b < 60) return;
	for (Paar& q : paare)
	{
		Object *w = TheGameLogic->findObjectByID(q.wer), *o = TheGameLogic->findObjectByID(q.ziel); if (!w || !o) continue;
		o->setPosition(&q.ort);
		if (b % 30 == 0 && w->getAIUpdateInterface() && w->getAIUpdateInterface()->getCurrentVictim() != o) w->getAIUpdateInterface()->aiAttackObject(o, 9999, CMD_FROM_PLAYER);
		const Real l = q.start - o->getBodyModule()->getHealth(); if (l > 0 && !q.erst) q.erst = b;
		if (q.erst && (b == q.erst + 150 || b == q.erst + 600)) fprintf(s_stOut, "%s %s %u %.0f\n", q.name.c_str(), getenv("ZH_ZIEL"), b - q.erst, l);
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
