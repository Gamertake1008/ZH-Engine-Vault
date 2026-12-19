# TEST-ONLY Gedraenge-Szene Fahr-KI (Kollege 2026-12-19). Nie committen. Nach fahr-szene-apply.py (und fahr-spur-apply.py).
# Mit ZH_FAHR_STAU=1: Gruppe C (10 Fahrzeuge) startet am zweiten Startpunkt und faehrt jede Strecke in Gegenrichtung
# (frontale Begegnung mit Gruppe A). Dazu parken 4 eigene Crusader quer auf der Mitte der ersten Strecke (nicht mit ZH_FAHR_KEINPARK=1).
# Je Strecke zusaetzlich in die Szene-Datei: Bilder bis 90 % von C angekommen.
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
ed(L, 'static AIGroupPtr s_szeneA, s_szeneB;\n', 'static AIGroupPtr s_szeneA, s_szeneB, s_szeneC;\nstatic std::vector<ObjectID> s_szeneIdsC, s_szeneIdsP;\nstatic Int s_szeneNeunzigC = -1;\n')
ed(L, '''	fprintf(s_szeneOut, "%d,%d,%d,%d,%.1f,%d\\n", s_szeneLeg, s_szeneLegStart, s_szeneErster, s_szeneNeunzig,
		s_szeneSpreadN ? s_szeneSpread / s_szeneSpreadN : 0.0f, alive);''', '''	fprintf(s_szeneOut, "%d,%d,%d,%d,%.1f,%d,%d\\n", s_szeneLeg, s_szeneLegStart, s_szeneErster, s_szeneNeunzig,
		s_szeneSpreadN ? s_szeneSpread / s_szeneSpreadN : 0.0f, alive, s_szeneNeunzigC);''')
ed(L, '''		if (getenv("ZH_FAHR_ABWEHR") && ThePlayerList->getPlayerCount() > 1) {''', '''		if (getenv("ZH_FAHR_STAU")) {
			Coord3D e = s_szeneZiele[1];
			s_szeneC = TheAI->createGroup();
			for (Int i = 0; i < 10; ++i) {
				Real f = 120.0f + 30.0f * (i / 3), s = 30.0f * ((i % 3) - 1);
				Coord3D pos; pos.set(e.x - dx*f + dy*s, e.y - dy*f - dx*s, 0);
				Object *o = szeneObjekt(typen[(i + 1) % 10], team, pos, angle + 3.14159f);
				if (o) { s_szeneC->add(o); s_szeneIdsC.push_back(o->getID()); }
			}
			Coord3D m; m.set((c.x + e.x) * 0.5f, (c.y + e.y) * 0.5f, 0);
			for (Int i = 0; i < (getenv("ZH_FAHR_KEINPARK") ? 0 : 4); ++i) {
				Coord3D pos; pos.set(m.x - dy*(i - 1.5f)*35.0f, m.y + dx*(i - 1.5f)*35.0f, 0);
				Object *pk = szeneObjekt("AmericaTankCrusader", team, pos, angle + 1.5708f); if (pk) s_szeneIdsP.push_back(pk->getID());
			}
		}
		if (getenv("ZH_FAHR_ABWEHR") && ThePlayerList->getPlayerCount() > 1) {''')
ed(L, '''		if (s_szeneB && s_szeneB->getCount() > 0) s_szeneB->groupMoveToPosition(&z, FALSE, CMD_FROM_PLAYER);
''', '''		if (s_szeneB && s_szeneB->getCount() > 0) s_szeneB->groupMoveToPosition(&z, FALSE, CMD_FROM_PLAYER);
		s_szeneNeunzigC = -1;
		if (s_szeneC && s_szeneC->getCount() > 0) { Coord3D zc = s_szeneZiele[s_szeneLeg]; s_szeneC->groupMoveToPosition(&zc, FALSE, CMD_FROM_PLAYER); }
''')
ed(L, '''		if (nah > 0 && s_szeneErster < 0) s_szeneErster = now - s_szeneLegStart;''', '''		if (s_szeneC && s_szeneNeunzigC < 0 && !s_szeneIdsC.empty()) {
			Coord3D zc = s_szeneZiele[s_szeneLeg]; Int nc = 0;
			for (size_t i = 0; i < s_szeneIdsC.size(); ++i) { Object *o = TheGameLogic->findObjectByID(s_szeneIdsC[i]); if (!o) continue;
				Real ddx = o->getPosition()->x - zc.x, ddy = o->getPosition()->y - zc.y; if (ddx*ddx + ddy*ddy < 250.0f*250.0f) nc++; }
			if (nc * 10 >= (Int)s_szeneIdsC.size() * 9) s_szeneNeunzigC = now - s_szeneLegStart;
		}
		if (nah > 0 && s_szeneErster < 0) s_szeneErster = now - s_szeneLegStart;''')
# Spur: Gruppe C mit aufzeichnen (falls fahr-spur-apply.py angewendet)
try:
    ed(L, '	for (size_t i = 0; i < s_szeneIdsB.size(); ++i) spurFahrzeug(now, s_szeneIdsB[i], 1);\n',
          '	for (size_t i = 0; i < s_szeneIdsB.size(); ++i) spurFahrzeug(now, s_szeneIdsB[i], 1);\n	for (size_t i = 0; i < s_szeneIdsC.size(); ++i) spurFahrzeug(now, s_szeneIdsC[i], 2);\n	for (size_t i = 0; i < s_szeneIdsP.size(); ++i) spurFahrzeug(now, s_szeneIdsP[i], 3);\n')
except AssertionError:
    pass
print('TEST-ONLY Stau eingefuegt')
