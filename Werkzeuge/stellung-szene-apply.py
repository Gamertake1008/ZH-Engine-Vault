"""TEST-ONLY: Fabrik, Stellungs-Dozer und Stellungen des Superwaffengenerals im echten Spiel. Nie committen. Ruft aod-test-apply.py auf.
  python stellung-szene-apply.py <repo>   Zurücksetzen: git checkout auf GameLogic.cpp, AodWaves.cpp und GameEngine.cpp (vorher eigene Änderungen committen!)
  ZH_STELL=<Protokolldatei> [ZH_STELL_ERST=<erstes Bild> ZH_STELL_ABSTAND=<Bilder>]: sucht eine flache Stelle, stellt alles auf, besetzt den Bunker, der Dozer baut einen zweiten,
  die Fabrik fertigt einen Dozer; Panzer und Helixe greifen an. Alle 150 Bilder Zustand ins Protokoll. Die Kamera schaut je Aufnahme auf das nächste Objekt."""
import subprocess
import sys

repo = sys.argv[1]
subprocess.run([sys.executable, __file__.replace('stellung-szene-apply', 'aod-test-apply'), repo], check=True)
p = repo + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
s = open(p, 'rb').read().decode('latin-1').replace('\r\n', '\n')
C = r'''static void zhStell() // TEST-ONLY
{
	static const char *aus = getenv("ZH_STELL"); if (!aus || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	static FILE *f = fopen(aus, "w"); static Coord3D c; static Player *v = nullptr, *e = nullptr; static std::vector<ObjectID> mein, feind; static ObjectID dozer, fabrik; const UnsignedInt b = TheGameLogic->getFrame();
	static const UnsignedInt erst = getenv("ZH_STELL_ERST") ? atoi(getenv("ZH_STELL_ERST")) : 300, abst = getenv("ZH_STELL_ABSTAND") ? atoi(getenv("ZH_STELL_ABSTAND")) : 60;
	auto stelle = [&](const char *n, Player *q, Real x, Real y, Real w) -> Object * {
		const ThingTemplate *t = TheThingFactory->findTemplate(n); if (!t) { fprintf(f, "FEHLT %s\n", n); fflush(f); return nullptr; }
		Object *o = TheThingFactory->newObject(t, q->getDefaultTeam()); Coord3D g = c; g.x += x; g.y += y; g.z = TheTerrainLogic->getGroundHeight(g.x, g.y); if (o->isKindOf(KINDOF_AIRCRAFT)) g.z += 80; o->setPosition(&g); o->setOrientation(w);
		if (o->isKindOf(KINDOF_STRUCTURE)) TheAI->pathfinder()->addObjectToPathfindMap(o);
		for (BehaviorModule **m = o->getBehaviorModules(); *m; ++m) if (CreateModuleInterface *k = (*m)->getCreate()) k->onBuildComplete();
		return o; };
	if (b == 100)
	{
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (!q->isPlayableSide()) continue; if (!v) v = q; else if (!e && q->getRelationship(v->getDefaultTeam()) == ENEMIES) e = q; }
		if (!e) for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (q != v && q->getRelationship(v->getDefaultTeam()) == ENEMIES) e = q; }
		Region3D r; TheTerrainLogic->getExtent(&r); Real best = 1e9f;
		for (Real x = r.lo.x + 400; x < r.hi.x - 700; x += 40) for (Real y = r.lo.y + 350; y < r.hi.y - 350; y += 40)
		{
			Real lo = 1e9f, hi = -1e9f; for (Real i = -220; i <= 620; i += 40) for (Real j = -200; j <= 200; j += 40) { const Real h = TheTerrainLogic->getGroundHeight(x + i, y + j) + (TheTerrainLogic->isUnderwater(x + i, y + j) ? 200.0f : 0.0f); lo = min(lo, h); hi = max(hi, h); }
			if (hi - lo < best) { best = hi - lo; c.x = x; c.y = y; }
		}
		c.z = TheTerrainLogic->getGroundHeight(c.x, c.y); fprintf(f, "Stelle %.0f,%.0f Unterschied %.0f, Spieler %s gegen %s\n", c.x, c.y, best, v ? v->getSide().str() : "-", e ? e->getSide().str() : "-"); fflush(f); if (!v || !e) { aus = nullptr; return; }
		Region2D platz; platz.lo.x = c.x - 240; platz.lo.y = c.y - 220; platz.hi.x = c.x + 640; platz.hi.y = c.y + 220; std::vector<Object *> weg; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getPosition()->x > platz.lo.x && o->getPosition()->x < platz.hi.x && o->getPosition()->y > platz.lo.y && o->getPosition()->y < platz.hi.y) weg.push_back(o); for (Object *o : weg) TheGameLogic->destroyObject(o);
		v->getEnergy()->adjustPower(100000, TRUE); v->getMoney()->deposit(100000);
		static const struct { const char *n; Real x, y; } L[] = { { "JudgementSupWAtlas", 0, 0 }, { "JudgementSupWTomahawk", 0, 90 }, { "JudgementSupWLongrange", 0, -80 }, { "JudgementSupWBunker", 100, 0 }, { "JudgementSupWFabrik", -150, 30 }, { "JudgementSupWStellungsDozer", 60, -90 } };
		for (const auto& l : L) if (Object *o = stelle(l.n, v, l.x, l.y, 0)) mein.push_back(o->getID()); else mein.push_back(INVALID_ID);
		fabrik = mein[4]; dozer = mein[5];
		if (Object *k = TheGameLogic->findObjectByID(mein[3])) for (Int i = 0; i < 8; ++i) if (Object *o = stelle(i % 2 ? "AmericaInfantryRanger" : "AmericaInfantryMissileDefender", v, 130, -40 + 10 * i, 0)) k->getContain()->addToContain(o);
	}
	if (b < 100 || !v) return;
	if (b == 130)
	{
		if (Object *o = TheGameLogic->findObjectByID(dozer)) { Coord3D g = c; g.x += 100; g.y -= 90; g.z = TheTerrainLogic->getGroundHeight(g.x, g.y); const ThingTemplate *t = TheThingFactory->findTemplate("JudgementSupWBunker"); Object *n = o->getAIUpdateInterface()->getDozerAIInterface()->construct(t, &g, 0, v, FALSE); fprintf(f, "Dozer baut: %d\n", n != nullptr); mein.push_back(n ? n->getID() : INVALID_ID); }
		if (Object *o = TheGameLogic->findObjectByID(fabrik)) if (ProductionUpdateInterface *q = o->getProductionUpdateInterface()) fprintf(f, "Fabrik nimmt Auftrag: %d\n", q->queueCreateUnit(TheThingFactory->findTemplate("JudgementSupWStellungsDozer"), q->requestUniqueUnitID()));
	}
	if (b == erst + 6 * abst)
	{
		for (Int i = 0; i < 12; ++i) if (Object *o = stelle("ChinaTankBattleMaster", e, 600 + 30 * (i / 6), -100 + 40 * (i % 6), 3.14f)) feind.push_back(o->getID());
		for (Int i = 0; i < 3; ++i) if (Object *o = stelle("ChinaVehicleHelix", e, 640, -60 + 60 * i, 3.14f)) feind.push_back(o->getID());
	}
	if (b == erst + 6 * abst + 5) for (ObjectID i : feind) if (Object *o = TheGameLogic->findObjectByID(i)) o->getAIUpdateInterface()->aiAttackMoveToPosition(&c, 99, CMD_FROM_AI);
	if (TheTacticalView && !mein.empty()) { const size_t i = (b + abst / 2 < erst ? 0 : (b + abst / 2 - erst) / abst); static const size_t wer[] = { 0, 1, 2, 3, 4, 6, 0, 1, 2, 3, 6, 4 }; Coord3D z = c; if (i < 12 && wer[i] < mein.size()) if (Object *o = TheGameLogic->findObjectByID(mein[wer[i]])) z = *o->getPosition(); if (i >= 6) z.x += 60; TheTacticalView->lookAt(&z); }
	if (b % 100 == 0)
	{
		fprintf(f, "%u mein:", b); for (ObjectID i : mein) { Object *o = TheGameLogic->findObjectByID(i); if (o) fprintf(f, " %s=%.0f/%.0f%s", o->getTemplate()->getName().str() + 13, o->getBodyModule()->getHealth(), o->getBodyModule()->getMaxHealth(), o->getStatusBits().test(OBJECT_STATUS_UNDER_CONSTRUCTION) ? "(im Bau)" : ""); else fprintf(f, " weg"); }
		Int n = 0; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->getName() == "JudgementSupWStellungsDozer") ++n; fprintf(f, " | Dozer %d | Feind:", n);
		for (ObjectID i : feind) { Object *o = TheGameLogic->findObjectByID(i); if (o && !o->isEffectivelyDead()) fprintf(f, " %.0f@%.0f", o->getBodyModule()->getHealth(), hypot(o->getPosition()->x - c.x, o->getPosition()->y - c.y)); else fprintf(f, " x"); } fprintf(f, "\n"); fflush(f);
	}
}
'''
for a, b in (('static void zhAuswert() // TEST-ONLY\n', C + 'static void zhAuswert() // TEST-ONLY\n'), ('zhAod(); // TEST-ONLY\n', 'zhAod(); zhStell(); // TEST-ONLY\n')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
i = s.index('#include "GameLogic/')
s = s[:i] + '#include "GameLogic/Module/DozerAIUpdate.h" // TEST-ONLY\n#include "GameLogic/Module/ContainModule.h" // TEST-ONLY\n#include "GameLogic/Module/ProductionUpdate.h" // TEST-ONLY\n#include "GameLogic/AIPathfind.h" // TEST-ONLY\n#include "GameLogic/AI.h" // TEST-ONLY\n#include "GameLogic/Module/AIUpdate.h" // TEST-ONLY\n' + s[i:]
open(p, 'wb').write(s.replace('\n', '\r\n').encode('latin-1'))
p = repo + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/AodWaves.cpp'      # auf der AOD-Karte dürfen Angreifer sonst nur auf Flugzeuge schießen
s = open(p, 'rb').read().decode('latin-1').replace('\r\n', '\n')
import re
s, n = re.subn(r'(Bool AodWaveManager::mayAttack\([^\n]*\n\{\n)', r'\1\tif (getenv("ZH_STELL")) return TRUE; // TEST-ONLY\n', s)
assert n == 1
open(p, 'wb').write(s.replace('\n', '\r\n').encode('latin-1'))
