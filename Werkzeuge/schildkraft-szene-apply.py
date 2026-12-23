# TEST-ONLY Pruefszene fuer die Schild-Faehigkeiten (General Mercer, ResearchEffect SHIELD und SHIELD_RECHARGE,
# 2026-12-23). Nie committen.
#   python schildkraft-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht die Judgement-Daten und JGSchildPanzer (siehe schild-szene-apply.py), Start wie dort mit ZH_SKRAFT=<ausgabe.txt>.
# Ablauf (Bild): 60 Panzer A/B/C mit vollem Schild, 200 A leer und B halb geschossen, laden ab 350, 410 Kondensatoren
# (25 % schneller, ohne Sprung), 600 Verstaerkung (+35 %, laedt nach), 700 B wechselt fuer 50 Bilder zum Gegner,
# 800 Stromausfall bis 850, 860 beide Wissenschaften weg (resetSciences), 1000 Ende.
# ZH_SKRAFT_LISTE=<datei>: ab Bild 621 jedes Bild Schild und Leben (Speichern bei 620 und Laden, bis 690).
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Schild-Faehigkeiten
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Damage.h"
#include "Common/Science.h"
#include <cstdio>
#include <cstdlib>
static void skUpdate()
{
	const UnsignedInt b = TheGameLogic->getFrame();
	if (const char *liste = getenv("ZH_SKRAFT_LISTE")) if (TheGameLogic->isInGame() && b > 620 && b <= 691)
	{
		static FILE *f = fopen(liste, "w");
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getBodyModule() && o->getBodyModule()->getMaxShield() > 0) fprintf(f, "%u %d %.4f / %.4f L%.2f\n", b, (Int)o->getID(), o->getBodyModule()->getShield(), o->getBodyModule()->getMaxShield(), o->getBodyModule()->getHealth());
		if (b == 691) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	}
	static const char *out = getenv("ZH_SKRAFT");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	static FILE *f = nullptr; static Player *a = nullptr, *g = nullptr; static ObjectID p[3], werk;
	if (b == 30)
	{
		f = fopen(out, "w"); setvbuf(f, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
	}
	if (b < 30 || !f) return;
	Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start")); const Coord3D m = *w->getLocation();
	auto neu = [&](const char *name, Real x, Real y) { Object *o = TheThingFactory->newObject(TheThingFactory->findTemplate(name), a->getDefaultTeam()); Coord3D z; z.set(m.x + x, m.y + y, TheTerrainLogic->getGroundHeight(m.x + x, m.y + y)); o->setPosition(&z); return o; };
	auto treffer = [&](Int i, Real menge) { DamageInfo d; d.in.m_amount = menge; d.in.m_damageType = DAMAGE_EXPLOSION; d.in.m_deathType = DEATH_NORMAL; if (Object *o = TheGameLogic->findObjectByID(p[i])) o->attemptDamage(&d); };
	auto zeige = [&](const char *was) { fprintf(f, "%u %-34s", b, was); for (Int i = 0; i < 3; ++i) if (Object *o = TheGameLogic->findObjectByID(p[i])) fprintf(f, "  %c %7.2f / %6.2f%s", 'A' + i, o->getBodyModule()->getShield(), o->getBodyModule()->getMaxShield(), o->getControllingPlayer() == a ? "" : "*"); fprintf(f, "\n"); };
	auto wissen = [&](const char *name) { const ScienceType s = TheScienceStore->getScienceFromInternalName(name); fprintf(f, "%u %s bekannt %d, neu %d\n", b, name, TheScienceStore->isValidScience(s), a->grantScience(s)); };
	if (b == 60) { werk = neu("AmericaPowerPlant", 200, 0)->getID(); for (Int i = 0; i < 3; ++i) { Object *o = neu("JGSchildPanzer", -60.0f + 60 * i, 0); p[i] = o->getID(); o->getBodyModule()->activateShield(); } }
	if (b < 60) return;
	if (b == 200) { zeige("voll"); treffer(0, 1000 * 0 + TheGameLogic->findObjectByID(p[0])->getBodyModule()->getShield()); treffer(1, TheGameLogic->findObjectByID(p[1])->getBodyModule()->getShield() * 0.5f); zeige("Treffer"); }
	if (b == 410) { zeige("vor Kondensatoren"); wissen("SCIENCE_JudgementSchildKondensatoren"); zeige("nach Kondensatoren"); }
	if (b == 600) { zeige("vor Verstaerkung"); wissen("SCIENCE_JudgementSchildverstaerkung"); zeige("nach Verstaerkung"); }
	if (b == 700 || b == 750) { zeige("vor Wechsel"); TheGameLogic->findObjectByID(p[1])->setTeam((b == 700 ? g : a)->getDefaultTeam()); zeige("nach Wechsel"); }
	if (b == 800) { zeige("vor Stromausfall"); werk = werk; for (Int i = 0; i < 2; ++i) neu("AmericaPatriotBattery", 0, 150 + 60 * i); }
	if (b == 850) { zeige("vor Strom"); for (Int i = 0; i < 4; ++i) neu("AmericaPowerPlant", 200, 100 + 90 * i); }
	if (b == 960) { zeige("vor resetSciences"); a->resetSciences(); zeige("danach"); }
	if (b % 10 == 0 || (b > 600 && b < 630 && b % 5 == 0)) zeige("");
	if (b == 1100) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	skUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
