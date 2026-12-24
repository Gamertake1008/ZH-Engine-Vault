"""TEST-ONLY: Computer gegen Computer. Nie committen.
  python ki-szene-apply.py <repo>      Zurücksetzen: git checkout auf GameLogic.cpp und GameEngine.cpp (vorher eigene Änderungen committen!)
  ZH_KI_KARTE=<Karte> ZH_KI=<Seite>:<E|N|H>,<Seite>:<E|N|H>[,...] ZH_KI_SAAT=<Zahl> ZH_KI_ENDE=<Bild> ZH_KI_GELD=<Startgeld> ZH_AUSWERT=<Datei> generalszh.exe -headless -mute -noFPSLimit -mod <Ordner>
Platz 1 ist ein Zuschauer, die Plätze danach die Computergegner. Team hinter der Stufe (E1, H2) = Verbündete. Protokoll: gla-auswert-apply.py; Auswertung: ki-auswertung.py.
  Arena: zusätzlich ZH_ARENA=<Objekt>*<Zahl>[+...]|<Objekt>*<Zahl>[+...] (erste Gruppe gehört Platz 2, zweite Platz 3) ZH_ARENA_AUS=<Datei>: Von den Basen bleibt nur die Zentrale (sonst gilt die Seite als besiegt), beide Gruppen stehen sich
  mit gekauften Schilden gegenüber und greifen an. Eine Zeile Ergebnis: Dauer, dann je Seite überlebende Einheiten, Wert mit Leben gewichtet, Anfangswert. Reihen: arena.py."""
import subprocess
import sys

repo = sys.argv[1]
ARENA = r'''#include "Common/Upgrade.h"
#include "Common/Energy.h"
#include "Common/ScoreKeeper.h"
#include "Common/ThingFactory.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/AIUpdate.h"
#include <vector>
static void zhArena() // TEST-ONLY
{
	static const char *plan = getenv("ZH_ARENA"); if (!plan || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return; const UnsignedInt b = TheGameLogic->getFrame();
	static std::vector<ObjectID> g[2]; static Player *p[2] = { nullptr, nullptr }; static Real wert[2] = { 0, 0 }; static Coord3D mitte; static const Real weit = getenv("ZH_ARENA_WEIT") ? (Real)atof(getenv("ZH_ARENA_WEIT")) : 220.0f;
	if (b == 10)
	{
		Int n = 0; for (Int i = 0; i < ThePlayerList->getPlayerCount() && n < 2; ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (q->getPlayerType() == PLAYER_COMPUTER && !q->getSide().isEmpty() && q->getSide() != "Civilian") p[n++] = q; }
		std::vector<Object *> weg; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) { if (o->isKindOf(KINDOF_COMMANDCENTER)) { if (o->getControllingPlayer() == p[0]) mitte = *o->getPosition(); continue; } weg.push_back(o); }
		Region3D karte; TheTerrainLogic->getExtent(&karte); Real dx = karte.hi.x * 0.5f - mitte.x, dy = karte.hi.y * 0.5f - mitte.y; const Real l = (Real)hypot(dx, dy); mitte.x += dx / l * 380.0f; mitte.y += dy / l * 380.0f;
		for (Object *o : weg) if (o->getControllingPlayer() == p[0] || o->getControllingPlayer() == p[1] || !o->isKindOf(KINDOF_BRIDGE) && (Real)hypot(o->getPosition()->x - mitte.x, o->getPosition()->y - mitte.y) < 600.0f) TheGameLogic->destroyObject(o);
	}
	if (b == 20)
	{
		std::string t = plan; const UpgradeTemplate *sch = TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild");
		for (Int k = 0; k < 2; ++k)
		{
			std::string s = k ? t.substr(t.find('|') + 1) : t.substr(0, t.find('|')); std::vector<const ThingTemplate *> liste;
			for (size_t a = 0; a < s.size();) { size_t e = s.find('+', a); if (e == std::string::npos) e = s.size(); std::string x = s.substr(a, e - a); a = e + 1; size_t m = x.find('*'); const ThingTemplate *tt = TheThingFactory->findTemplate(x.substr(0, m).c_str()); if (tt) for (Int i = atoi(x.c_str() + m + 1); i > 0; --i) liste.push_back(tt); }
			const Int spalte = 8; for (Int i = 0; i < (Int)liste.size(); ++i)
			{
				const Int reihe = i / spalte, n = min(spalte, (Int)liste.size() - reihe * spalte); const Real abstand = liste[i]->isKindOf(KINDOF_INFANTRY) ? 14.0f : 30.0f; Coord3D c = mitte; const Real v = k ? 1.0f : -1.0f;
				c.x += v * (weit * 0.5f + reihe * abstand * 1.2f); c.y += (i % spalte - (n - 1) * 0.5f) * abstand; c.z = TheTerrainLogic->getGroundHeight(c.x, c.y); Object *o = TheThingFactory->newObject(liste[i], p[k]->getDefaultTeam()); o->setPosition(&c); o->setOrientation(k ? PI : 0.0f);
				if (sch && o->affectedByUpgrade(sch)) o->giveUpgrade(sch); wert[k] += liste[i]->calcCostToBuild(p[k]); g[k].push_back(o->getID());
			}
		}
	}
	for (Int k = 0; k < 2; ++k) if (p[k]) p[k]->getMoney()->withdraw(p[k]->getMoney()->countMoney()); // kein Nachschub
	if (b < 40 || b % 15) return; Int lebt[2] = { 0, 0 }; Real rest[2] = { 0, 0 };
	for (Int k = 0; k < 2; ++k) for (ObjectID id : g[k])
	{
		Object *o = TheGameLogic->findObjectByID(id); if (!o || o->isEffectivelyDead()) continue; if (o->getControllingPlayer() != p[k]) continue; ++lebt[k]; rest[k] += o->getTemplate()->calcCostToBuild(p[k]) * o->getBodyModule()->getHealth() / o->getBodyModule()->getMaxHealth();
		if (!o->getAI() || (o->getAI()->getCurrentVictim() && b % 150)) continue; Object *z = nullptr; Real d = 1e9f; for (ObjectID f : g[1 - k]) { Object *q = TheGameLogic->findObjectByID(f); if (!q || q->isEffectivelyDead()) continue; const Real e = (Real)hypot(q->getPosition()->x - o->getPosition()->x, q->getPosition()->y - o->getPosition()->y); if (e < d) { d = e; z = q; } }
		if (z && !o->getAI()->getCurrentVictim()) o->getAI()->aiAttackMoveToPosition(z->getPosition(), NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER);
	}
	if (!lebt[0] || !lebt[1] || b > 5400) { FILE *f = fopen(getenv("ZH_ARENA_AUS"), "w"); fprintf(f, "%.0f %d %.0f %.0f %d %.0f %.0f\n", b / 30.0f, lebt[0], rest[0], wert[0], lebt[1], rest[1], wert[1]); fclose(f); plan = nullptr; TheGameEngine->setQuitting(TRUE); }
}
'''
subprocess.run([sys.executable, __file__.replace('ki-szene-apply', 'gla-auswert-apply'), repo], check=True)


def ed(p, *paare):
    p = repo + '/GeneralsMD/Code/GameEngine/Source/' + p
    s = open(p, 'rb').read().decode('latin-1')
    nl = '\r\n' if '\r\n' in s else '\n'
    s = s.replace('\r\n', '\n')
    for a, b in paare:
        assert s.count(a) == 1, (p, a[:60], s.count(a))
        s = s.replace(a, b)
    open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))


ed('GameLogic/System/GameLogic.cpp', ('static void zhAuswert() // TEST-ONLY\n', ARENA + 'static void zhAuswert() // TEST-ONLY\n'), ('	zhAuswert(); // TEST-ONLY\n', '	zhAuswert(); zhArena(); // TEST-ONLY\n'), ('	if (b % 300 == 0) { for (auto &x : schaden)', r'''	static const UnsignedInt ende = getenv("ZH_KI_ENDE") ? atoi(getenv("ZH_KI_ENDE")) : 0; Int leben = 0; std::map<Int, Int> bauten;
	if (ende && b % 30 == 0) { for (auto &x : k) if (!x.second.tot) { Object *o = TheGameLogic->findObjectByID(x.first); if (!o) x.second.tot = true; else if (o->isKindOf(KINDOF_STRUCTURE) && o->getControllingPlayer()->getPlayerType() == PLAYER_COMPUTER && o->isKindOf(KINDOF_MP_COUNT_FOR_VICTORY)) ++bauten[o->getControllingPlayer()->getPlayerIndex()]; } leben = (Int)bauten.size();
		if (b % 900 == 0) { fprintf(f, "%u BAUTEN", b); for (auto &x : bauten) fprintf(f, " %d:%d", x.first, x.second); fprintf(f, "\n"); for (auto &x : bauten) { Player *q = ThePlayerList->getNthPlayer(x.first); fprintf(f, "%u STAND %d verdient %d ausgegeben %d Strom %d von %d Punkte %d Rang %d\n", b, x.first, q->getScoreKeeper()->getTotalMoneyEarned(), q->getScoreKeeper()->getTotalMoneySpent(), q->getEnergy()->getProduction(), q->getEnergy()->getConsumption(), q->getSciencePurchasePoints(), q->getRankLevel()); } const UpgradeTemplate *sch = TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild"); Int mit = 0, ohne = 0; if (sch) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (!o->isEffectivelyDead() && !o->isKindOf(KINDOF_STRUCTURE) && (o->hasUpgrade(sch) || o->affectedByUpgrade(sch))) ++(o->hasUpgrade(sch) ? mit : ohne); fprintf(f, "%u SCHILDE %d mit, %d ohne\n", b, mit, ohne); }
		if (b >= ende || (b > 900 && leben < 2)) { fprintf(f, "%u ENDE", b); for (auto &x : bauten) fprintf(f, " %d:%d", x.first, x.second); fprintf(f, "\n"); fflush(f); fclose(f); f = nullptr; log = nullptr; TheGameEngine->setQuitting(TRUE); return; } }
	if (b % 300 == 0) { for (auto &x : schaden)'''))
ed('Common/GameEngine.cpp', ('''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (const char *ki = getenv("ZH_KI")) // TEST-ONLY: Computer gegen Computer
		{
			const char *karte = getenv("ZH_KI_KARTE"); if (!karte) karte = "Maps\\\\Winding River\\\\Winding River.map";
			TheWritableGlobalData->m_shellMapOn = FALSE; TheWritableGlobalData->m_playIntro = FALSE; TheWritableGlobalData->m_mapName = karte;
			TheSkirmishGameInfo = NEW SkirmishGameInfo; TheSkirmishGameInfo->init(); TheSkirmishGameInfo->clearSlotList(); TheSkirmishGameInfo->reset();
			TheSkirmishGameInfo->setLocalIP(TheSkirmishGameInfo->getSlot(0)->getIP()); TheSkirmishGameInfo->enterGame();
			GameSlot s; s.setState(SLOT_PLAYER, UnicodeString(L"Zuschauer"), TheSkirmishGameInfo->getSlot(0)->getIP()); s.setPlayerTemplate(PLAYERTEMPLATE_OBSERVER); TheSkirmishGameInfo->setSlot(0, s);
			char kopie[512]; strncpy(kopie, ki, sizeof(kopie) - 1); kopie[sizeof(kopie) - 1] = 0; Int n = 1;
			for (char *t = strtok(kopie, ","); t && n < MAX_SLOTS; t = strtok(nullptr, ","), ++n)
			{
				char *d = strchr(t, ':'); const char stufe = d ? d[1] : 'N'; const char team = d && d[1] ? d[2] : 0; if (d) *d = 0; AsciiString name; name.format("Faction%s", t);
				GameSlot c; c.setState(stufe == 'E' ? SLOT_EASY_AI : stufe == 'H' ? SLOT_BRUTAL_AI : SLOT_MED_AI); c.setPlayerTemplate(ThePlayerTemplateStore->getTemplateNumByName(name)); c.setStartPos(n - 1); c.setColor(n - 1); if (team) c.setTeamNumber(team - '1'); TheSkirmishGameInfo->setSlot(n, c);
			}
			if (getenv("ZH_KI_GELD")) { Money m; m.deposit(atoi(getenv("ZH_KI_GELD")), FALSE, FALSE); TheSkirmishGameInfo->setStartingCash(m); }
			TheSkirmishGameInfo->setMap(karte); TheSkirmishGameInfo->setSeed(getenv("ZH_KI_SAAT") ? atoi(getenv("ZH_KI_SAAT")) : 12345); TheSkirmishGameInfo->startGame(0); InitRandom(TheSkirmishGameInfo->getSeed());
			GameMessage *msg = TheMessageStream->appendMessage(GameMessage::MSG_NEW_GAME); msg->appendIntegerArgument(GAME_SKIRMISH); msg->appendIntegerArgument(DIFFICULTY_NORMAL); msg->appendIntegerArgument(0); msg->appendIntegerArgument(1000);
		}
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)'''))
