# TEST-ONLY Spuraufzeichnung der Pruefszene Fahr-KI (Kollege 2026-12-19). Nie committen.
# Nach fahr-mess-apply.py und fahr-szene-apply.py anwenden. Ausgabe in die Datei aus ZH_FAHR_SPUR:
#   G,<zeile j>,<zeichen je Zelle>     Karte (. frei, # Gebaeude, c Klippe, w Wasser, r Truemmer, x unpassierbar, b Bruecke)
#   P,<bild>,<id>,<gruppe>,<x>,<y>      alle 5 Bilder die Lage jedes Fahrzeugs
#   W,<bild>,<id>,<x1>,<y1>,...         jeder neue (gestraffte) Weg eines Fahrzeugs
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
ed(L, 'static std::vector<ObjectID> s_szeneIdsA;\n', r'''static std::vector<ObjectID> s_szeneIdsA;
static std::vector<ObjectID> s_szeneIdsB; // TEST-ONLY Spur
static FILE *s_spurOut = nullptr;
static std::map<ObjectID, std::pair<const void*, Real> > s_spurWeg;
static void spurFahrzeug(UnsignedInt now, ObjectID id, Int gruppe)
{
	Object *o = TheGameLogic->findObjectByID(id);
	if (!o) return;
	const Coord3D *q = o->getPosition();
	fprintf(s_spurOut, "P,%u,%u,%d,%.1f,%.1f\n", now, (unsigned)id, gruppe, q->x, q->y);
	AIUpdateInterface *ai = o->getAI();
	Path *path = ai ? ai->getPath() : nullptr;
	Real key = 0;
	if (path) for (PathNode *n = path->getFirstNode(); n; n = n->getNextOptimized()) key += n->getPosition()->x * 1.3f + n->getPosition()->y;
	std::pair<const void*, Real> &alt = s_spurWeg[id];
	if (path && (alt.first != path || alt.second != key)) {
		fprintf(s_spurOut, "W,%u,%u", now, (unsigned)id);
		for (PathNode *n = path->getFirstNode(); n; n = n->getNextOptimized()) fprintf(s_spurOut, ",%.1f,%.1f", n->getPosition()->x, n->getPosition()->y);
		fprintf(s_spurOut, "\n");
	}
	alt.first = path; alt.second = key;
}
static void spurUpdate(UnsignedInt now)
{
	const char *f = getenv("ZH_FAHR_SPUR");
	if (!f) return;
	if (now == 60 && !s_spurOut) {
		s_spurOut = fopen(f, "w");
		if (!s_spurOut) return;
		const ICoord2D *hi = TheAI->pathfinder()->getExtent();
		for (Int j = 0; j <= hi->y; ++j) {
			fprintf(s_spurOut, "G,%d,", j);
			for (Int i = 0; i <= hi->x; ++i) {
				PathfindCell *c = TheAI->pathfinder()->getCell(LAYER_GROUND, i, j);
				char z = '?';
				if (c) switch (c->getType()) { case PathfindCell::CELL_CLEAR: z = '.'; break; case PathfindCell::CELL_WATER: z = 'w'; break;
					case PathfindCell::CELL_CLIFF: z = 'c'; break; case PathfindCell::CELL_RUBBLE: z = 'r'; break; case PathfindCell::CELL_OBSTACLE: z = '#'; break;
					case PathfindCell::CELL_BRIDGE_IMPASSABLE: z = 'b'; break; default: z = 'x'; break; }
				fputc(z, s_spurOut);
			}
			fputc('\n', s_spurOut);
		}
	}
	if (!s_spurOut || now < 60 || now % 5) return;
	for (size_t i = 0; i < s_szeneIdsA.size(); ++i) spurFahrzeug(now, s_szeneIdsA[i], 0);
	for (size_t i = 0; i < s_szeneIdsB.size(); ++i) spurFahrzeug(now, s_szeneIdsB[i], 1);
	if (now % 300 == 0) fflush(s_spurOut);
}
''')
ed(L, '#include <vector>\n#include <cstdio>\n#include <cstdlib>\nstatic AIGroupPtr', '#include <vector>\n#include <map>\n#include <cstdio>\n#include <cstdlib>\n#include "GameLogic/AIPathfind.h"\n#include "GameLogic/Module/AIUpdate.h"\nstatic AIGroupPtr')
ed(L, '			if (o) s_szeneB->add(o);\n', '			if (o) { s_szeneB->add(o); s_szeneIdsB.push_back(o->getID()); }\n')
ed(L, '		if (s_szeneLeg + 1 >= (Int)s_szeneZiele.size()) { if (s_szeneOut) fclose(s_szeneOut);',
      '		if (s_szeneLeg + 1 >= (Int)s_szeneZiele.size()) { if (s_spurOut) fclose(s_spurOut); s_spurOut = nullptr; if (s_szeneOut) fclose(s_szeneOut);')
ed(L, '	szeneUpdate(); // TEST-ONLY\n', '	szeneUpdate(); // TEST-ONLY\n	spurUpdate(getFrame()); // TEST-ONLY Spur\n')
print('TEST-ONLY Spur eingefuegt')
