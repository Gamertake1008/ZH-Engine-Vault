# TEST-ONLY Ereignisse im Gedraenge (Kollege 2026-12-19). Nie committen. Nach fahr-spur-apply.py anwenden.
# Schreibt in die Spurdatei (ZH_FAHR_SPUR) Zeilen E,<bild>,<id>,<art>,<x>,<y>,<anderer>:
#   art 1 blockiert von stehendem Fahrzeug (festgefahren -> neuer Weg)
#   art 2 Patt mit fahrendem Fahrzeug, weicht aus (aiMoveAwayFromUnit)
#   art 3 Ausweich-Weg bekommen (privateMoveAwayFromUnit, neuer Weg), letzte Spalte = Weglaenge
#   art 4 neuer Weg, weil festgefahren (AIInternalMoveToState, isBlockedAndStuck)
#   art 5 neuer Weg, weil ueber 2 s blockiert (getNumFramesBlocked > 60)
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

A = 'GeneralsMD/Code/GameEngine/Source/GameLogic/Object/Update/AIUpdate.cpp'
ed(A, 'Bool AIUpdateInterface::processCollision(PhysicsBehavior *physics, Object *other)\n{\n', r'''// TEST-ONLY Stau-Ereignisse
#include <cstdio>
#include <cstdlib>
static FILE *stauDatei()
{
	static FILE *f = nullptr; static bool tried = false;
	if (!tried) { tried = true; const char *p = getenv("ZH_FAHR_SPUR"); if (p) { char n[600]; snprintf(n, sizeof(n), "%s.ereignisse", p); f = fopen(n, "w"); } }
	return f;
}
void stauEreignis(const Object *o, Int art, Real wert)
{
	FILE *f = stauDatei(); if (!f || !o) return;
	fprintf(f, "E,%u,%u,%d,%.1f,%.1f,%.1f\n", TheGameLogic->getFrame(), (unsigned)o->getID(), art, o->getPosition()->x, o->getPosition()->y, wert);
	if (TheGameLogic->getFrame() % 300 == 0) fflush(f);
}
Bool AIUpdateInterface::processCollision(PhysicsBehavior *physics, Object *other)
{
''')
ed(A, '''					// DEBUG_LOG(("Blocked&Stuck !otherMoving"));
					m_isBlockedAndStuck = TRUE;''', '''					// DEBUG_LOG(("Blocked&Stuck !otherMoving"));
					if (!m_isBlockedAndStuck) stauEreignis(getObject(), 1, 0); // TEST-ONLY
					m_isBlockedAndStuck = TRUE;''')
ed(A, '''							// get out of his way.
							aiMoveAwayFromUnit(aiOther->getObject(), CMD_FROM_AI);''', '''							// get out of his way.
							stauEreignis(getObject(), 2, 0); // TEST-ONLY
							aiMoveAwayFromUnit(aiOther->getObject(), CMD_FROM_AI);''')
ed(A, '''	if (newPath) {
		destroyPath();
		m_path = newPath;''', '''	if (newPath) {
		{ Real len = 0; const Coord3D *a = nullptr; for (PathNode *nd = newPath->getFirstNode(); nd; nd = nd->getNextOptimized()) { if (a) len += sqrtf(sqr(nd->getPosition()->x - a->x) + sqr(nd->getPosition()->y - a->y)); a = nd->getPosition(); } stauEreignis(getObject(), 3, len); } // TEST-ONLY
		destroyPath();
		m_path = newPath;''')
S = 'GeneralsMD/Code/GameEngine/Source/GameLogic/AI/AIStates.cpp'
ed(S, '''	if (ai->isBlockedAndStuck() || ai->getNumFramesBlocked()>2*LOGICFRAMES_PER_SECOND) {
		forceRecompute = true;''', '''	if (ai->isBlockedAndStuck() || ai->getNumFramesBlocked()>2*LOGICFRAMES_PER_SECOND) {
		{ extern void stauEreignis(const Object *o, Int art, Real wert); stauEreignis(obj, ai->isBlockedAndStuck() ? 4 : 5, (Real)ai->getNumFramesBlocked()); } // TEST-ONLY
		forceRecompute = true;''')
print('TEST-ONLY Stau-Ereignisse eingefuegt')
