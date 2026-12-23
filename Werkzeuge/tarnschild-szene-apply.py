# TEST-ONLY Pruefszene Schild nur ohne Tarnung (ShieldOffWhileStealthed), General Mercer, 2026-12-23. Nie committen.
#   python tarnschild-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht stoer-testdaten.py (mit -mod <Ordner>). Start: ZH_FAHR_KARTE=<Karte> ZH_TARN=<ausgabe.txt> generalszh.exe -mute -headless -mod <Ordner>
# Ein getarnter Held mit Schild: Bild 200 Treffer getarnt (30), 300 greift er einen Rebellen an (Tarnung weg), 330 Treffer (30),
# 400 haelt er an und tarnt sich wieder, 600 Treffer (30). ZH_TARN_LISTE: jedes Bild ab 201 (Laden).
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Schild und Tarnung
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Damage.h"
#include <cstdio>
#include <cstdlib>
static void taUpdate()
{
	const UnsignedInt b = TheGameLogic->getFrame();
	if (const char *liste = getenv("ZH_TARN_LISTE")) if (TheGameLogic->isInGame() && b > 200 && b <= 290)
	{
		static FILE *l = fopen(liste, "w");
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getBodyModule() && o->getBodyModule()->getMaxShield() > 0) fprintf(l, "%u %d %.3f L%.2f getarnt %d\n", b, (Int)o->getID(), o->getBodyModule()->getShield(), o->getBodyModule()->getHealth(), (Int)o->testStatus(OBJECT_STATUS_STEALTHED));
		if (b == 290) { fclose(l); l = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	}
	static const char *out = getenv("ZH_TARN");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	static FILE *f = nullptr; static Player *a = nullptr, *g = nullptr; static ObjectID held = INVALID_ID, ziel = INVALID_ID; static Int alt = -1;
	if (b == 30)
	{
		f = fopen(out, "w"); setvbuf(f, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES);
	}
	if (b < 60 || !f) return;
	const Coord3D m = *TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))->getLocation();
	auto neu = [&](const char *t, Player *p, Real x, Real y) { Object *o = TheThingFactory->newObject(TheThingFactory->findTemplate(t), p->getDefaultTeam()); Coord3D z; z.set(m.x + x, m.y + y, TheTerrainLogic->getGroundHeight(m.x + x, m.y + y)); o->setPosition(&z); o->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP); return o; };
	if (b == 60) { Object *h = neu("JGTarnTest", a, 0, 0); h->getAIUpdateInterface()->setAttitude(ATTITUDE_PASSIVE); held = h->getID(); Object *p = neu("GLAInfantryRebel", g, 90, 0); ziel = p->getID(); p->getBodyModule()->setMaxHealth(100000, FULLY_HEAL); }
	Object *o = TheGameLogic->findObjectByID(held); if (!o) { fprintf(f, "%u weg\n", b); fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	BodyModuleInterface *k = o->getBodyModule();
	auto zeige = [&](const char *was) { fprintf(f, "%u %-22s getarnt %d, Schild %.1f / %.1f, Leben %.1f, kann laden %d\n", b, was, (Int)o->testStatus(OBJECT_STATUS_STEALTHED), k->getShield(), k->getMaxShield(), k->getHealth(), (Int)k->canChargeShield()); };
	if (b == 200 || b == 330 || b == 600) { zeige("vor Treffer 30"); DamageInfo d; d.in.m_amount = 30; d.in.m_damageType = DAMAGE_EXPLOSION; d.in.m_deathType = DEATH_NORMAL; o->attemptDamage(&d); zeige("nach Treffer 30"); }
	if (b == 300) if (Object *p = TheGameLogic->findObjectByID(ziel)) o->getAIUpdateInterface()->aiAttackObject(p, 9999, CMD_FROM_PLAYER);
	if (b == 400) o->getAIUpdateInterface()->aiIdle(CMD_FROM_PLAYER);
	const Int jetzt = o->testStatus(OBJECT_STATUS_STEALTHED); if (jetzt != alt) { alt = jetzt; zeige(jetzt ? "TARNT SICH" : "ENTTARNT"); }
	if (b % 100 == 90) zeige("");
	if (b == 800) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	taUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
