# TEST-ONLY Pruefszene Cyborg (SquishCollide OnlyTracksCrush) und Phantom-Schwebepanzer (ImmuneToMines, Wasser), General
# Mercer, 2026-12-23. Nie committen.
#   python fahrt-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht stoer-testdaten.py (mit -mod <Ordner>). Start: ZH_FAHR_KARTE=<Karte> ZH_FAHRT=<ausgabe.txt> generalszh.exe -mute -headless -mod <Ordner>
# ZH_FAHRT_ART: rollen (Fahrzeuge fahren durch je fuenf Soldaten) | minen (durch ein Minenfeld) | hang (dasselbe bergauf) | wasser (ueber den Fluss).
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Fahrt
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameClient/View.h"
#include <cstdio>
#include <cstdlib>
static void faUpdate()
{
	const UnsignedInt b = TheGameLogic->getFrame();
	static const char *out = getenv("ZH_FAHRT");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	static FILE *f = nullptr; static Player *a = nullptr, *g = nullptr;
	struct Fahrer { ObjectID id; const char *name; Coord3D ziel; UnsignedInt da; Int nass; Real hoch, tief; std::vector<ObjectID> opfer; };
	static std::vector<Fahrer> fahrer; static Coord3D blick;
	const char *art = getenv("ZH_FAHRT_ART"); if (!art) art = "rollen";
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
	if (b == 32) ThePlayerList->setLocalPlayer(a);
	if (b < 30 || !f) return;
	const Coord3D m = *TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))->getLocation();
	auto neu = [&](const char *t, Player *p, Real x, Real y) { const ThingTemplate *tt = TheThingFactory->findTemplate(t); if (!tt) { fprintf(f, "FEHLT %s\n", t); return (Object *)nullptr; } Object *o = TheThingFactory->newObject(tt, p->getDefaultTeam()); Coord3D z; z.set(x, y, TheTerrainLogic->getGroundHeight(x, y)); o->setPosition(&z); if (o->getAIUpdateInterface()) o->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP); return o; };
	auto los = [&](const char *t, const char *name, Real x, Real y, Real zx, Real zy) { Object *o = neu(t, a, x, y); if (!o) return; o->getAIUpdateInterface()->setAttitude(ATTITUDE_PASSIVE); Fahrer k; k.id = o->getID(); k.name = name; k.ziel.set(zx, zy, TheTerrainLogic->getGroundHeight(zx, zy)); k.da = 0; k.nass = 0; k.hoch = -1000; k.tief = 1000; fahrer.push_back(k); };
	if (b == 60)
	{
		ThePartitionManager->revealMapForPlayer(a->getPlayerIndex()); blick = m;
		if (!strcmp(art, "rollen"))
		{
			const char *t[5] = { "AmericaVehicleHumvee", "GLAVehicleTechnical", "AmericaTankCrusader", "ChinaTankOverlord", "AmericaVehicleHumvee" };
			const char *n[5] = { "Humvee gegen Cyborgs", "Technical gegen Cyborgs", "Crusader gegen Cyborgs", "Overlord gegen Cyborgs", "Humvee gegen Ranger" };
			for (Int i = 0; i < 5; ++i) { const size_t v = fahrer.size(); const Real y = m.y - 160 + 80 * i; los(t[i], n[i], m.x - 150, y, m.x + 200, y); if (fahrer.size() > v) for (Int k = 0; k < 5; ++k) fahrer.back().opfer.push_back(neu(i == 4 ? "AmericaInfantryRanger" : "JGCyborgTest", g, m.x + 20 + (k == 0 || k == 4 ? 15 : 0), y - 16 + 8 * k)->getID()); }
		}
		else if (!strcmp(art, "minen"))
		{
			const char *t[3] = { "JGSchwebeTest", "JGSchwebeOhne", "AmericaTankCrusader" };
			for (Int i = 0; i < 3; ++i) { const Real y = m.y - 100 + 100 * i; los(t[i], t[i], m.x - 150, y, m.x + 200, y); for (Int k = 0; k < 9; ++k) fahrer.back().opfer.push_back(neu("ChinaStandardMine", g, m.x + 10 * (k / 3) * 1.0f, y - 10 + 10 * (k % 3))->getID()); }
		}
		else if (!strcmp(art, "hang"))
		{
			// die erste gerade Strecke bergauf ohne Klippe, 15 bis 40 Prozent; Panzer aus ZH_FAHRT_PANZER
			const char *t = getenv("ZH_FAHRT_PANZER"); Bool fertig = FALSE; if (!t) t = "JGSchwebeTest";
			for (Real y = m.y - 900; y < m.y + 900 && !fertig; y += 40) for (Real x = m.x - 900; x < m.x + 900 && !fertig; x += 40) for (Int w = 0; w < 8 && !fertig; ++w)
			{
				if (x < 200 || y < 200) continue;
				const Real c = cosf(w * PI / 4), si = sinf(w * PI / 4); Bool gut = TRUE; const Real h0 = TheTerrainLogic->getGroundHeight(x - 60 * c, y - 60 * si); Real alt = h0;
				for (Real d = -50; d <= 60 && gut; d += 10) { const Real h = TheTerrainLogic->getGroundHeight(x + d * c, y + d * si); if (h - alt < 1.5f || h - alt > 4 || TheTerrainLogic->isCliffCell(x + d * c, y + d * si)) gut = FALSE; alt = h; }
				if (!gut) continue;
				fertig = TRUE; fprintf(f, "Hang %.0f %.0f Richtung %d, %.0f hoch auf 120\n", x, y, w * 45, alt - h0);
				los(t, t, x - 100 * c, y - 100 * si, x + 100 * c, y + 100 * si); fahrer.back().opfer.push_back(neu("ChinaStandardMine", g, x, y)->getID());
			}
		}
		else
		{
			Real beste = 1e9f, w0 = 0, vor = 0;
			for (Int i = 0; i < 64; ++i)
			{
				const Real w = 2 * PI * i / 64; Real an = 0;
				for (Real d = 40; d < 1500; d += 10)
				{
					const Real x = m.x + d * cosf(w), y = m.y + d * sinf(w); if (x < 60 || y < 60) break; const Bool nass = TheTerrainLogic->isUnderwater(x, y);
					if (nass && an == 0) an = d;
					if (!nass && an > 0) { if (d - an > 80 && d < beste) { beste = d; w0 = w; vor = an; } break; }
				}
			}
			fprintf(f, "Wasser von %.0f bis %.0f\n", vor, beste);
			if (beste > 5000) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); return; }
			const Real c = cosf(w0), s = sinf(w0); blick.set(m.x + (vor + beste) * 0.5f * c, m.y + (vor + beste) * 0.5f * s, 0);
			los("JGSchwebeTest", "Schwebepanzer", m.x + (vor - 80) * c, m.y + (vor - 80) * s, m.x + (beste + 80) * c, m.y + (beste + 80) * s);
			los("AmericaTankCrusader", "Crusader", m.x + (vor - 80) * c - 60 * s, m.y + (vor - 80) * s + 60 * c, m.x + (beste + 80) * c - 60 * s, m.y + (beste + 80) * s + 60 * c);
		}
	}
	if (b == 70) for (Fahrer& k : fahrer) if (Object *o = TheGameLogic->findObjectByID(k.id)) o->getAIUpdateInterface()->aiMoveToPosition(&k.ziel, CMD_FROM_PLAYER);
	if (TheTacticalView && !TheGlobalData->m_headless && b > 60) { if (const char *zoom = getenv("ZH_FAHRT_ZOOM")) TheTacticalView->setZoom((Real)atof(zoom)); TheTacticalView->lookAt(&blick); }
	for (Fahrer& k : fahrer) if (Object *o = TheGameLogic->findObjectByID(k.id))
	{
		const Coord3D *p = o->getPosition(); Real wz = 0; const Bool nass = TheTerrainLogic->isUnderwater(p->x, p->y, &wz);
		if (nass) { ++k.nass; k.hoch = max(k.hoch, p->z - wz); k.tief = min(k.tief, p->z - wz); }
		if (!k.da && b > 70 && fabsf(p->x - k.ziel.x) + fabsf(p->y - k.ziel.y) < 25) k.da = b;
	}
	const UnsignedInt ende = !strcmp(art, "wasser") ? 1500 : 700;
	if (b > 60 && (b % 100 == 0 || b == ende))
	{
		fprintf(f, "%u z%08x\n", b, GetGameLogicRandomSeedCRC());
		for (Fahrer& k : fahrer)
		{
			Object *o = TheGameLogic->findObjectByID(k.id); Int lebt = 0; for (ObjectID i : k.opfer) { Object *q = TheGameLogic->findObjectByID(i); if (q && !q->isEffectivelyDead()) ++lebt; }
			if (o) fprintf(f, "   %-26s Leben %.0f, noch %.0f bis zum Ziel, da %u, uebrig %d von %d, im Wasser %d Bilder (Hoehe %.1f bis %.1f), Luftziel %d\n", k.name, o->getBodyModule()->getHealth(), hypotf(o->getPosition()->x - k.ziel.x, o->getPosition()->y - k.ziel.y), k.da, lebt, (Int)k.opfer.size(), k.nass, k.nass ? k.tief : 0.0f, k.nass ? k.hoch : 0.0f, (Int)o->isAirborneTarget());
			else fprintf(f, "   %-26s weg, uebrig %d von %d\n", k.name, lebt, (Int)k.opfer.size());
		}
	}
	if (b == ende) { fclose(f); f = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	faUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
