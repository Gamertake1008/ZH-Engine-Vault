# TEST-ONLY Pruefszene Serverfarm (General Mercer, Geld aus ueberschuessigem Strom, 2026-12-23). Nie committen.
#   python farm-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht einen Mod-Ordner mit JGFarmTest (Gebaeude mit PowerIncomeUpdate: PayInterval 1000, MaxPower 10, MoneyPerPower 0.8).
# Start: ZH_FAHR_KARTE=<Karte> ZH_FARM=<ausgabe.txt> generalszh.exe -mod <Ordner> -mute -headless
# Ablauf (Bild): 60 eine Farm ohne Strom, 160 ein Kraftwerk, 260 zweite Farm (gleicher Strom, wird geteilt), 360 zweites
# Kraftwerk, 460 Farm 1 lahm, 560 wieder an, 660 Stromverbrauch durch 2 Patriots, 760 Farm 1 weg, 860 Farm 2 zum Gegner, 960 Ende.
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Serverfarm
#include "Common/Energy.h"
#include "Common/Money.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/PowerIncomeUpdate.h"
#include <cstdio>
#include <cstdlib>
static FILE *s_farmOut = nullptr;
static Object *farmObjekt(const char *name, Player *p, Real x, Real y)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(name);
	if (!t) { fprintf(s_farmOut, "FEHLT %s\n", name); return nullptr; }
	Object *o = TheThingFactory->newObject(t, p->getDefaultTeam());
	Coord3D pos; pos.set(x, y, TheTerrainLogic->getGroundHeight(x, y)); o->setPosition(&pos);
	return o;
}
static void farmUpdate()
{
	static const char *out = getenv("ZH_FARM");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	const UnsignedInt b = TheGameLogic->getFrame();
	static Player *a = nullptr, *g = nullptr; static Coord3D m; static ObjectID farm[2] = { INVALID_ID, INVALID_ID }; static UnsignedInt geld[2] = { 0, 0 };
	if (b == 30)
	{
		s_farmOut = fopen(out, "w"); setvbuf(s_farmOut, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		if (!a || !g || !w) { fprintf(s_farmOut, "Szene fehlt\n"); TheGameEngine->setQuitting(TRUE); return; }
		m = *w->getLocation(); geld[0] = a->getMoney()->countMoney(); geld[1] = g->getMoney()->countMoney();
	}
	if (b < 30 || !s_farmOut) return;
	const char *was = nullptr;
	Object *f0 = TheGameLogic->findObjectByID(farm[0]), *f1 = TheGameLogic->findObjectByID(farm[1]);
	if (b == 60) { was = "Farm 1, kein Strom"; Object *o = farmObjekt("JGFarmTest", a, m.x, m.y); farm[0] = o ? o->getID() : INVALID_ID; }
	if (b == 160) { was = "Kraftwerk 1"; farmObjekt("AmericaPowerPlant", a, m.x + 200, m.y); }
	if (b == 260) { was = "Farm 2"; Object *o = farmObjekt("JGFarmTest", a, m.x, m.y + 150); farm[1] = o ? o->getID() : INVALID_ID; }
	if (b == 360) { was = "Kraftwerk 2"; farmObjekt("AmericaPowerPlant", a, m.x + 200, m.y + 120); }
	if (b == 460 && f0) { was = "Farm 1 lahm"; f0->setDisabled(DISABLED_HACKED); }
	if (b == 560 && f0) { was = "Farm 1 wieder an"; f0->clearDisabled(DISABLED_HACKED); }
	if (b == 660) { was = "2 Patriots verbrauchen"; farmObjekt("AmericaPatriotBattery", a, m.x + 200, m.y - 120); farmObjekt("AmericaPatriotBattery", a, m.x + 200, m.y - 180); }
	if (b == 760 && f0) { was = "Farm 1 weg"; f0->kill(); }
	if (b == 860 && f1) { was = "Farm 2 zum Gegner"; f1->setTeam(g->getDefaultTeam()); }
	if (was) fprintf(s_farmOut, "%u == %s\n", b, was);
	for (Int i = 0; i < 2; ++i)
	{
		Player *p = i ? g : a; const UnsignedInt jetzt = p->getMoney()->countMoney();
		if (jetzt != geld[i] && b > 60) fprintf(s_farmOut, "%u %s %+d$ (Strom %d/%d)\n", b, i ? "Gegner" : "Mercer", (Int)(jetzt - geld[i]), p->getEnergy()->getProduction(), p->getEnergy()->getConsumption());
		geld[i] = jetzt;
	}
	if (b == 960) { fclose(s_farmOut); s_farmOut = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	farmUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
