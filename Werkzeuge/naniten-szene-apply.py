# TEST-ONLY Pruefszene Naniten-Drohne (AutoHealBehavior ShieldCharge), General Mercer, 2026-12-23. Nie committen.
#   python naniten-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht die Judgement-Daten, JGSchildPanzer (siehe schild-szene-apply.py) und stoer-testdaten.py (alles mit -mod <Ordner>).
# Start: ZH_FAHR_KARTE=<Karte> ZH_NANITEN=<ausgabe.txt> generalszh.exe -mute -headless -mod <Ordner>
# ZH_NANITEN_ART: eins | zwei (Drohnen) | keine. Bild 100: Schild leer und Schaden bei allen, "Beschuss" wird weiter alle 20 Bilder
#   getroffen, "EMP" ist bis 250 gelaehmt. Bild 400 bis 500 Stromausfall. ZH_NANITEN_LISTE: jedes Bild ab 151 (Laden).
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Naniten-Drohne
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Damage.h"
#include <cstdio>
#include <cstdlib>
static void naUpdate()
{
	const UnsignedInt b = TheGameLogic->getFrame();
	if (const char *liste = getenv("ZH_NANITEN_LISTE")) if (TheGameLogic->isInGame() && b > 150 && b <= 390)
	{
		static FILE *l = fopen(liste, "w");
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getBodyModule() && o->getBodyModule()->getMaxShield() > 0) fprintf(l, "%u %d %.3f L%.2f\n", b, (Int)o->getID(), o->getBodyModule()->getShield(), o->getBodyModule()->getHealth());
		if (b == 390) { fclose(l); l = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	}
	static const char *out = getenv("ZH_NANITEN");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	static FILE *f = nullptr; static Player *a = nullptr, *g = nullptr, *v = nullptr; static ObjectID id[6], werk = INVALID_ID;
	static const char *name[6] = { "nah", "Beschuss", "Freund", "Gegner", "fern", "EMP" }; static const Real ox[6] = { 40, -40, 0, 0, 260, 50 }, oy[6] = { 0, 0, 50, -50, 0, 55 };
	if (b == 30)
	{
		f = fopen(out, "w"); setvbuf(f, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam() || q == ThePlayerList->getNeutralPlayer()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q; else if (!v) v = q;
		}
		fprintf(f, "Spieler %d %d %d\n", a != nullptr, g != nullptr, v != nullptr);
		if (!a || !g || !v) { TheGameEngine->setQuitting(TRUE); fclose(f); f = nullptr; return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); a->setPlayerRelationship(v, ALLIES); v->setPlayerRelationship(a, ALLIES);
	}
	if (b < 30 || !f) return;
	Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start")); const Coord3D m = *w->getLocation();
	auto neu = [&](const char *t, Player *p, Real x, Real y) { Object *o = TheThingFactory->newObject(TheThingFactory->findTemplate(t), p->getDefaultTeam()); Coord3D z; z.set(m.x + x, m.y + y, TheTerrainLogic->getGroundHeight(m.x + x, m.y + y)); o->setPosition(&z); if (o->getAIUpdateInterface()) o->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP); return o; };
	auto treffer = [&](Object *o, Real menge) { DamageInfo d; d.in.m_amount = menge; d.in.m_damageType = DAMAGE_EXPLOSION; d.in.m_deathType = DEATH_NORMAL; o->attemptDamage(&d); };
	const char *art = getenv("ZH_NANITEN_ART"); if (!art) art = "eins";
	if (b == 60)
	{
		werk = neu("AmericaPowerPlant", a, 0, 400)->getID();
		for (Int i = 0; i < 6; ++i) { Object *o = neu("JGSchildPanzer", i == 2 ? v : i == 3 ? g : a, ox[i], oy[i]); id[i] = o->getID(); o->getBodyModule()->activateShield(); }
		if (strcmp(art, "keine")) neu("JGNanitenTest", a, 0, 0);
		if (!strcmp(art, "zwei")) neu("JGNanitenTest", a, -10, 35);
	}
	if (b < 60) return;
	for (Int i = 0; i < 6; ++i) if (Object *o = TheGameLogic->findObjectByID(id[i]))
	{
		BodyModuleInterface *k = o->getBodyModule();
		if (b == 100) { for (Int n = 0; n < 40 && k->getHealth() > k->getMaxHealth() * 0.7f; ++n) treffer(o, 30); if (i == 5) o->setDisabledUntil(DISABLED_EMP, 250); }
		if (i == 1 && b > 100 && b % 20 == 0) treffer(o, 10);
	}
	if (b == 400) for (Int i = 0; i < 2; ++i) neu("AmericaPatriotBattery", a, -200, 250 + 60 * i);
	if (b == 500) for (Int i = 0; i < 3; ++i) neu("AmericaPowerPlant", a, 200 * i, 550);
	if (b % 30 == 5 || b == 99 || b == 101) { fprintf(f, "%4u", b); for (Int i = 0; i < 6; ++i) if (Object *o = TheGameLogic->findObjectByID(id[i])) fprintf(f, "  %s %.1f/%.0f L%.1f", name[i], o->getBodyModule()->getShield(), o->getBodyModule()->getMaxShield(), o->getBodyModule()->getHealth()); fprintf(f, "  z%08x\n", GetGameLogicRandomSeedCRC()); }
	if (b == 700) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	naUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
