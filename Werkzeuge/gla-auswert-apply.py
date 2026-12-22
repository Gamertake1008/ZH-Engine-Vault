"""TEST-ONLY: Gefecht auswerten. python gla-auswert-apply.py <repo>; Spiel mit ZH_AUSWERT=<Datei>:
NEU/TOT je Einheit mit Spieler und Verursacher, SCHADEN am Ende, GELD je Minute. Auswertung: gla-inf/auswert.py"""
import sys
p = sys.argv[1] + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
s = open(p, 'rb').read().decode('latin-1'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
def r(a, b):
    global s
    assert s.count(a) == 1, (a, s.count(a)); s = s.replace(a, b)
r('void GameLogic::update()\n{\n', r'''#include "GameLogic/Module/BodyModule.h"
#include <map>
#include <string>
static void zhAuswert() // TEST-ONLY
{
	static const char *log = getenv("ZH_AUSWERT"); static FILE *f = nullptr; if (!log || !TheGameLogic->isInGame()) return;
	if (!f) { f = fopen(log, "w"); if (!f) return; }
	struct E { std::string n; Int sp; bool tot, fertig; }; static std::map<ObjectID, E> k; static std::map<std::string, float> schaden; const UnsignedInt b = TheGameLogic->getFrame();
	if (b == 1) for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); fprintf(f, "SPIELER %d %s Typ %d\n", i, q->getSide().str(), (int)q->getPlayerType()); }
	for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
	{
		Player *q = o->getControllingPlayer(); if (!q || !o->getBodyModule() || o->isKindOf(KINDOF_PROJECTILE)) continue; const Int sp = q->getPlayerIndex(); auto it = k.find(o->getID());
		if (it == k.end()) { it = k.insert({ o->getID(), { o->getTemplate()->getName().str(), sp, false, false } }).first; }
		E &e = it->second; e.sp = sp;
		if (!e.fertig && !o->testStatus(OBJECT_STATUS_UNDER_CONSTRUCTION)) { e.fertig = true; fprintf(f, "%u NEU %d %s %d\n", b, sp, e.n.c_str(), (int)o->getID()); }
		const DamageInfo *d = o->getBodyModule()->getLastDamageInfo(); std::string wer = "-1 ?";
		if (d) { auto w = k.find(d->in.m_sourceID); if (w != k.end()) wer = std::to_string(w->second.sp) + " " + w->second.n; }
		if (d && o->getBodyModule()->getLastDamageTimestamp() && *o->getBodyModule()->getLastDamageTimestamp() == b - 1 && wer[0] != '-') schaden[wer + " " + (o->isKindOf(KINDOF_STRUCTURE) ? "Bau" : o->isKindOf(KINDOF_INFANTRY) ? "Inf" : o->isKindOf(KINDOF_AIRCRAFT) ? "Luft" : "Fzg")] += d->out.m_actualDamageClipped;
		if (strstr(e.n.c_str(), "Judgement")) { static std::map<ObjectID, UnsignedInt> ab; Weapon *w = o->getCurrentWeapon(); if (w && w->getLastShotFrame() && ab[o->getID()] != w->getLastShotFrame()) { ab[o->getID()] = w->getLastShotFrame(); Object *z = o->getAI() ? o->getAI()->getCurrentVictim() : nullptr; const Coord3D *c = o->getPosition(); fprintf(f, "%u SCHUSS %d %s %d %s Rest %d Ziel %s bei %.0f,%.0f\n", b, sp, e.n.c_str(), (int)o->getID(), w->getName().str(), (int)w->getRemainingAmmo(), z ? z->getTemplate()->getName().str() : "-", c->x, c->y); } }
		if (!e.tot && o->isEffectivelyDead()) { e.tot = true; fprintf(f, "%u TOT %d %s %d durch %s Art %d\n", b, sp, e.n.c_str(), (int)o->getID(), wer.c_str(), d ? (int)d->in.m_damageType : -1); }
	}
	if (b % 900 == 0) { fprintf(f, "%u GELD", b); for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) fprintf(f, " %d:%u", i, ThePlayerList->getNthPlayer(i)->getMoney()->countMoney()); fprintf(f, "\n"); }
	if (b % 300 == 0) { for (auto &x : schaden) fprintf(f, "%u SCHADEN %s %.0f\n", b, x.first.c_str(), x.second); fflush(f); }
}
void GameLogic::update()
{
''')
r('	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	zhAuswert(); // TEST-ONLY\n')
open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
