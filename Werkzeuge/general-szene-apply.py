# TEST-ONLY Pruefszene: General Mercer als eigener General (mercer_general.py), 2026-12-23. Nie committen.
#   python general-szene-apply.py <repo>      Zuruecksetzen: git checkout auf die drei Dateien unten (vorher eigene Aenderungen committen!)
# Ohne Bild:  ZH_FAHR_KARTE=<Karte> ZH_GENERAL=<ausgabe.txt> generalszh.exe -headless -mute -mod <Ordner>
#   Echter Gefechtsstart, Platz 1 = Mercer, Platz 2 = Computer mit Mercer (muss ein anderer General werden). Prueft Texte und Knoepfe, was in
#   welcher Reihenfolge baubar ist, baut jede Einheit, kauft Schilde und Generalspunkte, loest alle Faehigkeiten aus und misst den Schaden
#   jeder Waffe gegen Panzer, Infanterie, Hubschrauber und Gebaeude.
# Mit Bild:   ZH_GENERAL_FOTO=<Ordner> generalszh.exe -mute -win -xres 1600 -yres 900 -mod <Ordner>
#   Oeffnet im Menue das Gefecht, waehlt Mercer, startet ueber den Startknopf; Bilder von Auswahl, Ladebildschirm und Leisten.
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene General
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameLogic/Module/CreateModule.h"
#include "Common/BuildAssistant.h"
#include "Common/SpecialPower.h"
#include "Common/Science.h"
#include "Common/Upgrade.h"
#include "Common/Money.h"
#include "GameClient/ControlBar.h"
#include "GameClient/GameText.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
static void geUpdate()
{
	static const char *out = getenv("ZH_GENERAL");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame() || ThePlayerList->getPlayerCount() < 3) return;	// erst nach dem Laden
	const UnsignedInt b = TheGameLogic->getFrame();
	static FILE *f = nullptr; static Player *a = nullptr, *g = nullptr; static Bool fertig = FALSE; if (fertig) return;
	static const char *geb[] = { "Zentrale", "Reaktor", "Kaserne", "Nachschub", "Waffenfabrik", "Flugplatz", "Strategiezentrum", "RailgunTurm", "PhalanxTurm", "Serverfarm", "Schildkuppel", "Kuppelgenerator", "Schwerfabrik" };
	static const char *ein[] = { "Bulldozer", "Cyborg", "Titan", "Ghost", "Zecke", "Vanguard", "Phantom", "Laserfahrzeug", "Naniten", "Artillerie", "Atlas", "SuperMech", "Raptor", "Abfangjaeger", "Bomber", "Transporter", "Zenit", "Hornisse", "Goliath", "Sonne", "Fressdrohne", "Traeger" };
	static const Int wo[] = { 0, 2, 2, 2, 2, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5, 3, 12, 5, 12, 12, 12, 12 }; const Int NG = ARRAY_SIZE(geb), NE = ARRAY_SIZE(ein);
	auto tt = [&](const char *n) { AsciiString s; s.format("JudgementMercer%s", n); return TheThingFactory->findTemplate(s); };
	if (!f)
	{
		f = fopen(out, "w"); setvbuf(f, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); fprintf(f, "%u Spieler %d Seite %s Computer %d Punkte %d Geld %u\n", b, i, q->getSide().str(), (Int)(q->getPlayerType() == PLAYER_COMPUTER), q->getSciencePurchasePoints(), q->getMoney()->countMoney());
			if (q->getSide() == "AmericaMercerGeneral" && !a) a = q; else if (!g && q->getPlayerType() == PLAYER_COMPUTER && !q->getSide().isEmpty() && !q->getSide().startsWith("Civ")) g = q;
		}
		if (!a || !g) { fprintf(f, "Spieler fehlt\n"); fertig = TRUE; TheGameEngine->setQuitting(TRUE); return; }
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == a) fprintf(f, "%u am Anfang da: %s\n", b, o->getTemplate()->getName().str());
		// Texte und Knoepfe aller eigenen Dinge
		Int knoepfe = 0, fehlt = 0;
		auto text = [&](AsciiString l, const char *wer) { Bool da = FALSE; UnicodeString u = TheGameText->fetch(l, &da); if (!da || u.isEmpty()) { ++fehlt; fprintf(f, "TEXT FEHLT %s bei %s\n", l.str(), wer); } };
		auto leiste = [&](AsciiString n) { const CommandSet *s = TheControlBar->findCommandSet(n); if (!s) { ++fehlt; fprintf(f, "LEISTE FEHLT %s\n", n.str()); return; }
			for (Int k = 0; k < MAX_COMMANDS_PER_SET; ++k) if (const CommandButton *c = s->getCommandButton(k)) { ++knoepfe; if (!c->getTextLabel().isEmpty()) text(c->getTextLabel(), c->getName().str()); if (!c->getDescriptionLabel().isEmpty()) text(c->getDescriptionLabel(), c->getName().str()); if (!c->getButtonImage()) fprintf(f, "BILD FEHLT %s\n", c->getName().str()); } };
		for (Int i = 0; i < NG + NE; ++i) { const char *n = i < NG ? geb[i] : ein[i - NG]; const ThingTemplate *t = tt(n); if (!t) { ++fehlt; fprintf(f, "OBJEKT FEHLT %s\n", n); continue; } if (t->getDisplayName().isEmpty()) { ++fehlt; fprintf(f, "NAME FEHLT %s\n", n); } leiste(t->friend_getCommandSetString()); }
		for (const char *n : { "JudgementMercerRank1Set", "JudgementMercerRank3Set", "JudgementMercerRank8Set", "JudgementMercerKurzwahlSet" }) leiste(n);
		fprintf(f, "%d Knoepfe geprueft, %d Fehler\n", knoepfe, fehlt);
	}
	const Coord3D m = *TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))->getLocation();
	auto neu = [&](const ThingTemplate *t, Player *p, Real x, Real y, Real z) { Object *o = TheThingFactory->newObject(t, p->getDefaultTeam()); Coord3D q; q.set(x, y, TheTerrainLogic->getGroundHeight(x, y) + z); o->setPosition(&q); return o; };
	auto eins = [&](const ThingTemplate *t) { Object *r = nullptr; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate() == t && o->getControllingPlayer() == a && !o->isEffectivelyDead()) r = o; return r; };
	auto zahl = [&](const ThingTemplate *t) { Int n = 0; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate() == t && o->getControllingPlayer() == a && !o->isEffectivelyDead()) ++n; return n; };
	static ObjectID haus[16];
	if (b == 10) { a->getMoney()->deposit(300000); if (Object *o = eins(tt("Zentrale"))) haus[0] = o->getID(); }
	// Ein Gebaeude nach dem anderen fertig hinstellen und jedesmal auflisten, was neu baubar ist
	if (b >= 30 && b < 30 + 5u * NG && b % 5 == 0)
	{
		const Int i = (b - 30) / 5; static std::vector<Bool> frei(64, FALSE);
		if (i > 0) { static const Real x[] = { 0, 200, -200, 200, -200, 0, 200, -90, 90, -200, 200, 0, -330 }, y[] = { 0, 0, 0, 200, 200, 230, -200, -140, -140, -200, 330, -260, 120 };
			Object *o = neu(tt(geb[i]), a, m.x + x[i], m.y + y[i], 0); haus[i] = o->getID(); for (BehaviorModule **k = o->getBehaviorModules(); *k; ++k) if (CreateModuleInterface *c = (*k)->getCreate()) c->onBuildComplete(); }
		fprintf(f, "%u nach %s neu baubar:", b, geb[i]);
		Object *d = eins(tt("Bulldozer"));
		for (Int k = 0; k < NG + NE; ++k)
		{
			Object *h = k < NG ? d : TheGameLogic->findObjectByID(haus[wo[k - NG]]); if (!h) continue;
			const Bool ja = TheBuildAssistant->canMakeUnit(h, tt(k < NG ? geb[k] : ein[k - NG])) == CANMAKE_OK; if (ja && !frei[k]) fprintf(f, " %s", k < NG ? geb[k] : ein[k - NG]); if (!ja && frei[k]) fprintf(f, " (NICHT MEHR %s)", k < NG ? geb[k] : ein[k - NG]); frei[k] = ja;
		}
		fprintf(f, "\n");
	}
	if (b == 100)
	{
		neu(tt("Reaktor"), a, m.x + 300, m.y, 0); neu(tt("Reaktor"), a, m.x + 300, m.y + 100, 0); neu(tt("Reaktor"), a, m.x + 300, m.y - 100, 0); neu(tt("Reaktor"), a, m.x + 300, m.y - 200, 0); for (Int k = 0; k < 8; ++k) neu(tt("Reaktor"), a, m.x + 380 + 80 * (k / 4), m.y - 200 + 100 * (k % 4), 0);
		fprintf(f, "Rang %d, Punkte %d\n", a->getRankLevel(), a->getSciencePurchasePoints());
		for (Int r = 0; r < 3; ++r)
		{
			static const Int rang[] = { 1, 3, 5 }; if (r) a->setRankLevel(rang[r]);
			for (const char *s : { "SCIENCE_JudgementSchildKondensatoren", "SCIENCE_JudgementSystemScan", "SCIENCE_JudgementExosuitAbwurf", "SCIENCE_JudgementSchildverstaerkung", "SCIENCE_JudgementOverlordVirus", "SCIENCE_JudgementSuperMech", "SCIENCE_JudgementSonne" })
			{
				const ScienceType t = TheScienceStore->getScienceFromInternalName(AsciiString(s)); if (a->hasScience(t)) continue; const Int p = a->getSciencePurchasePoints(); if (p == 0 && r == 2) a->addSciencePurchasePoints(1);
				if (a->attemptToPurchaseScience(t)) fprintf(f, "Rang %d Kauf %s, Punkte %d -> %d\n", rang[r], s, p, a->getSciencePurchasePoints());
			}
		}
	}
	if (b == 105) for (Int i = 0; i < NE; ++i)
	{
		Object *h = TheGameLogic->findObjectByID(haus[wo[i]]); ProductionUpdateInterface *p = h->getProductionUpdateInterface(); const Int kann = (Int)TheBuildAssistant->canMakeUnit(h, tt(ein[i]));
		if (kann || !p->queueCreateUnit(tt(ein[i]), p->requestUniqueUnitID())) fprintf(f, "%s NICHT baubar (%d)\n", ein[i], kann);
	}
	const UpgradeTemplate *schild = TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild");
	const UnsignedInt S = 5600;		// so lange baut die Waffenfabrik alles nacheinander
	if (b == S) { fprintf(f, "%u gebaut:", b); for (Int i = 0; i < NE; ++i) { Object *o = eins(tt(ein[i])); fprintf(f, " %s %d", ein[i], zahl(tt(ein[i]))); if (o && !(o->getProductionUpdateInterface() && o->getProductionUpdateInterface()->queueUpgrade(schild))) fprintf(f, " (KEIN SCHILDKAUF)"); } fprintf(f, "\nGeld %u\n", a->getMoney()->countMoney()); }
	if (b == S + 600) for (Int i = 0; i < NE; ++i) if (Object *o = eins(tt(ein[i]))) fprintf(f, "%u %s Schild %.0f / %.0f, Leben %.0f, getarnt %d\n", b, ein[i], o->getBodyModule()->getShield(), o->getBodyModule()->getMaxShield(), o->getBodyModule()->getHealth(), (Int)o->testStatus(OBJECT_STATUS_STEALTHED));
	if (b == S + 610 || b == S + 910) fprintf(f, "%u Geld %u\n", b, a->getMoney()->countMoney());
	for (Int i = 0; i < 4; ++i)
	{
		static const char *kraft[] = { "JudgementAegisDome", "JudgementOverlordVirus", "JudgementSystemScan", "JudgementExosuitAbwurf" }; static Bool war[4]; Object *z = TheGameLogic->findObjectByID(haus[i ? 0 : 11]); if (!z || b < 200) continue;
		const SpecialPowerTemplate *sp = TheSpecialPowerStore->findSpecialPowerTemplate(kraft[i]); SpecialPowerModuleInterface *s = z->getSpecialPowerModule(sp); if (!s) { if (b == 200) fprintf(f, "%s FEHLT\n", kraft[i]); continue; }
		if (s->isReady() && !war[i]) { war[i] = TRUE; fprintf(f, "%u %s bereit\n", b, kraft[i]); }
		if (b == S + 620) { Coord3D p; p.set(m.x + 60, m.y + 60, TheTerrainLogic->getGroundHeight(m.x + 60, m.y + 60)); if (i == 3) fprintf(f, "%u Titanen vorher %d\n", b, zahl(tt("Titan"))); if (!s->isReady()) { s->setReadyFrame(b); } z->doSpecialPowerAtLocation(sp, &p, 0, 0, FALSE); fprintf(f, "%u %s ausgeloest, danach bereit %d\n", b, kraft[i], (Int)s->isReady()); }
	}
	if (b == S + 1300) fprintf(f, "%u Titanen nach dem Abwurf %d\n", b, zahl(tt("Titan")));
	// Schadenstafel: je Ziel eine Runde, jede Einheit bekommt ihr eigenes Ziel. Stellen suchen, an denen Land ist.
	const UnsignedInt R = S + 1320, D = 600; static const char *zn[] = { "GLATankScorpion", "GLAInfantryRebel", "AmericaVehicleComanche", "GLABarracks" }; static const char *zt[] = { "Panzer", "Infanterie", "Hubschrauber", "Gebaeude" };
	static std::vector<const ThingTemplate *> schuetze; static std::vector<ObjectID> sid, zid; static std::vector<Real> schaden[4]; static std::vector<Coord2D> ort;
	if (b == R)
	{
		for (Int i = 1; i < NE; ++i) if (strcmp(ein[i], "Naniten") && strcmp(ein[i], "Transporter") && strcmp(ein[i], "Traeger")) schuetze.push_back(tt(ein[i])); schuetze.push_back(tt("PhalanxTurm")); schuetze.push_back(tt("RailgunTurm"));
		Region3D k; TheTerrainLogic->getExtent(&k); Real h;
		for (Real y = 250; y < k.hi.y - 250; y += 160) for (Real x = 250; x < k.hi.x - 400; x += 420)
		{
			Bool gut = TRUE; const Real z0 = TheTerrainLogic->getGroundHeight(x, y); for (Real d = -20; d <= 170; d += 10) for (Int q = -1; q <= 1; ++q) { PathfindCell *zelle = TheAI->pathfinder()->getCell(LAYER_GROUND, REAL_TO_INT_FLOOR((x + d) / PATHFIND_CELL_SIZE_F), REAL_TO_INT_FLOOR(y / PATHFIND_CELL_SIZE_F) + q); if (!zelle || zelle->getType() != PathfindCell::CELL_CLEAR) gut = FALSE; } /* freie Sicht */ for (Real d = -20; d <= 170; d += 10) if (TheTerrainLogic->isUnderwater(x + d, y, &h) || TheTerrainLogic->isCliffCell(x + d, y) || fabsf(TheTerrainLogic->getGroundHeight(x + d, y) - z0) > 6) gut = FALSE;
			if (sqrtf((x - m.x) * (x - m.x) + (y - m.y) * (y - m.y)) < 900) gut = FALSE; if (gut) { Coord2D c; c.x = x; c.y = y; ort.push_back(c); }
		}
		fprintf(f, "%u %d Schuetzen, %d Stellen auf %.0f x %.0f\n", b, (Int)schuetze.size(), (Int)ort.size(), k.hi.x, k.hi.y); if (ort.size() < schuetze.size()) { fprintf(f, "zu wenige Stellen\n"); fertig = TRUE; TheGameEngine->setQuitting(TRUE); return; }
	}
	if (b >= R && b < R + 4 * D)
	{
		const Int r = (b - R) / D; const UnsignedInt t = (b - R) % D;
		if (t == 0)
		{
			sid.clear(); zid.clear();
			for (size_t i = 0; i < schuetze.size(); ++i)
			{
				const Bool jet = schuetze[i]->isKindOf(KINDOF_AIRCRAFT); const Coord2D c = ort[i];
				Object *z = neu(TheThingFactory->findTemplate(zn[r]), g, c.x + 150, c.y, r == 2 ? 90.0f : 0.0f); z->getBodyModule()->setMaxHealth(30000, FULLY_HEAL); z->setDisabled(DISABLED_HELD); if (z->getAIUpdateInterface()) z->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP); zid.push_back(z->getID());
				Object *o = neu(schuetze[i], a, c.x, c.y, jet ? 120.0f : 0.0f); if (o->getAIUpdateInterface()) o->getAIUpdateInterface()->setAttitude(ATTITUDE_PASSIVE); o->getBodyModule()->setMaxHealth(30000, FULLY_HEAL); sid.push_back(o->getID()); schaden[r].push_back(0);
			}
		}
		if (t == 20) for (size_t i = 0; i < sid.size(); ++i) { Object *o = TheGameLogic->findObjectByID(sid[i]), *z = TheGameLogic->findObjectByID(zid[i]); if (o && z && o->getAIUpdateInterface()) o->getAIUpdateInterface()->aiAttackObject(z, 9999, CMD_FROM_PLAYER); }
		if (t == 470) for (size_t i = 0; i < sid.size(); ++i) if (Object *z = TheGameLogic->findObjectByID(zid[i])) schaden[r][i] = 30000 - z->getBodyModule()->getHealth();
		if (t == 480) for (size_t i = 0; i < sid.size(); ++i) { if (Object *o = TheGameLogic->findObjectByID(sid[i])) TheGameLogic->destroyObject(o); if (Object *z = TheGameLogic->findObjectByID(zid[i])) TheGameLogic->destroyObject(z); }
	}
	if (b == R + 4 * D)
	{
		fprintf(f, "Schaden in 15 s:\n"); for (size_t i = 0; i < schuetze.size(); ++i) { fprintf(f, "%-30s", schuetze[i]->getName().str() + 15); for (Int r = 0; r < 4; ++r) fprintf(f, " %s %6.0f", zt[r], schaden[r][i]); fprintf(f, "\n"); }
		fprintf(f, "%u fertig\n", b); fclose(f); fertig = TRUE; TheGameEngine->setQuitting(TRUE);
	}
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	geUpdate(); // TEST-ONLY\n')

E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (const char *karte = getenv("ZH_FAHR_KARTE")) // TEST-ONLY: echtes Gefecht, Platz 0 = Mercer, Platz 1 = Computer mit Mercer
		{
			TheWritableGlobalData->m_shellMapOn = FALSE; TheWritableGlobalData->m_playIntro = FALSE; TheWritableGlobalData->m_mapName = karte;
			TheSkirmishGameInfo = NEW SkirmishGameInfo; TheSkirmishGameInfo->init(); TheSkirmishGameInfo->clearSlotList(); TheSkirmishGameInfo->reset();
			const Int mercer = ThePlayerTemplateStore->getTemplateNumByName("FactionAmericaMercerGeneral");
			TheSkirmishGameInfo->setLocalIP(TheSkirmishGameInfo->getSlot(0)->getIP()); TheSkirmishGameInfo->enterGame();
			GameSlot s; s.setState(SLOT_PLAYER, UnicodeString(L"Test"), TheSkirmishGameInfo->getSlot(0)->getIP()); s.setPlayerTemplate(mercer); s.setStartPos(0); s.setColor(0); TheSkirmishGameInfo->setSlot(0, s);
			GameSlot c; c.setState(SLOT_EASY_AI); c.setPlayerTemplate(mercer); c.setStartPos(1); c.setColor(1); TheSkirmishGameInfo->setSlot(1, c);
			TheSkirmishGameInfo->setMap(karte); TheSkirmishGameInfo->setSeed(getenv("ZH_SAAT") ? atoi(getenv("ZH_SAAT")) : 12345); TheSkirmishGameInfo->startGame(0); InitRandom(TheSkirmishGameInfo->getSeed());
			GameMessage *msg = TheMessageStream->appendMessage(GameMessage::MSG_NEW_GAME); msg->appendIntegerArgument(GAME_SKIRMISH); msg->appendIntegerArgument(DIFFICULTY_NORMAL); msg->appendIntegerArgument(0); msg->appendIntegerArgument(1000);
		}
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')

W = 'Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp'
ed(W, '				// -captureFrames: save the finished picture (sorted geometry included) before it is shown.\n', '				geFoto(); // TEST-ONLY\n				// -captureFrames: save the finished picture (sorted geometry included) before it is shown.\n')
ed(W, 'void W3DDisplay::draw()\n{\n', r'''// TEST-ONLY Bilder General
#include "GameClient/Shell.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/GadgetComboBox.h"
#include "GameClient/GadgetListBox.h"
#include "GameClient/ControlBar.h"
#include "Common/PlayerTemplate.h"
#include "Common/PlayerList.h"
#include "Common/Player.h"
#include "Common/NameKeyGenerator.h"
#include "Common/ThingFactory.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Object.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameClient/InGameUI.h"
#include <cstdlib>
static void geFoto()
{
	static const char *dir = getenv("ZH_GENERAL_FOTO"); if (!dir) return;
	static Int n = 0, lade = -1; static DWORD zuletzt = 0; const Bool vorSpiel = lade < 0; if (vorSpiel && timeGetTime() - zuletzt < 16) return; zuletzt = timeGetTime(); ++n; static FILE *f = nullptr; if (!f) { f = fopen((std::string(dir) + "\\menue.txt").c_str(), "w"); setvbuf(f, nullptr, _IONBF, 0); }
	auto bild = [&](const char *name) { SortingRendererClass::Flush(); W3D_SaveBackBufferBMP((std::string(dir) + "\\" + name + ".bmp").c_str()); fprintf(f, "Bild %s bei %d\n", name, n); };
	auto fen = [&](const char *name) { return TheWindowManager->winGetWindowFromId(nullptr, TheNameKeyGenerator->nameToKey(name)); };
	auto liste = [&](GameWindow *c, const char *wer) { fprintf(f, "%s:", wer); const Int k = GadgetComboBoxGetLength(c); for (Int i = 0; i < k; ++i) { UnicodeString u = GadgetListBoxGetText(GadgetComboBoxGetListBox(c), i); AsciiString s; s.translate(u); fprintf(f, " [%s]", s.str()); } fprintf(f, "\n"); };
	const Bool spiel = TheGameLogic->isInGame() && !TheGameLogic->isInShellGame();
	if (!spiel && lade < 0)
	{
		if (n == 200) TheShell->push("Menus/SkirmishGameOptionsMenu.wnd");
		GameWindow *c = fen("SkirmishGameOptionsMenu.wnd:ComboBoxPlayerTemplate0"), *d = fen("SkirmishGameOptionsMenu.wnd:ComboBoxPlayerTemplate1");
		if (n == 400)
		{
			if (!c) { fprintf(f, "Menue fehlt\n"); TheGameEngine->setQuitting(TRUE); return; }
			liste(c, "Spieler"); liste(d, "Computer"); const Int mercer = ThePlayerTemplateStore->getTemplateNumByName("FactionAmericaMercerGeneral");
			for (Int i = 0; i < GadgetComboBoxGetLength(c); ++i) if ((Int)(intptr_t)GadgetComboBoxGetItemData(c, i) == mercer) GadgetComboBoxSetSelectedPos(c, i);
		}
		if (n == 440) bild("1-auswahl");
		if (n == 445) TheWindowManager->winSendSystemMsg(c, GBM_SELECTED, (WindowMsgData)GadgetComboBoxGetDropDownButton(c), 0);
		if (n == 480) bild("2-liste");
		if (n == 490) TheWindowManager->winSendSystemMsg(c, GBM_SELECTED, (WindowMsgData)GadgetComboBoxGetDropDownButton(c), 0);
		if (n == 520) { lade = 0; GameWindow *s = fen("SkirmishGameOptionsMenu.wnd:ButtonStart"); TheWindowManager->winSendSystemMsg(fen("SkirmishGameOptionsMenu.wnd:SkirmishGameOptionsMenuParent"), GBM_SELECTED, (WindowMsgData)s, TheNameKeyGenerator->nameToKey("SkirmishGameOptionsMenu.wnd:ButtonStart")); }
		return;
	}
	const UnsignedInt b = TheGameLogic->getFrame();
	if (TheGlobalData->m_loadScreenRender || b < 2) { ++lade; if (lade > 1 && lade < 60 && lade % 6 == 2) bild((std::string("3-laden") + std::to_string(lade)).c_str()); return; }
	static Int k = 0; static UnsignedInt altb = 0; if (b == altb) return; altb = b; ++k; Player *p = ThePlayerList->getLocalPlayer();
	auto nimm = [&](const char *t) { TheInGameUI->deselectAllDrawables(); for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->getName() == t && o->getControllingPlayer() == p) { TheInGameUI->selectDrawable(o->getDrawable()); break; } };
	auto stell = [&](const char *t, Real x, Real y) { const Coord3D m = *TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))->getLocation(); Object *z = nullptr; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->getName() == "JudgementMercerZentrale") z = o; Coord3D q = z ? *z->getPosition() : m; q.x += x; q.y += y; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); Object *o = TheThingFactory->newObject(TheThingFactory->findTemplate(t), p->getDefaultTeam()); o->setPosition(&q); o->setOrientation(-1.2f); };
	if (k == 20) TheControlBar->hidePurchaseScience(); if (k == 230) { for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getAIUpdateInterface() && o->getControllingPlayer() == p && (o->getTemplate()->getName() == "AmericaTankPaladin" || o->getTemplate()->getName() == "JudgementMercerVanguard")) { Coord3D q = *o->getPosition(); q.y -= 40; o->getAIUpdateInterface()->aiMoveToPosition(&q, CMD_FROM_PLAYER); } } if (k == 60) { fprintf(f, "Ich bin %s\n", p->getSide().str()); bild("5-start"); nimm("JudgementMercerZentrale"); }
	if (k == 90) { bild("6-zentrale"); nimm("JudgementMercerBulldozer"); }
	if (k == 120) { bild("7-bulldozer"); TheInGameUI->deselectAllDrawables(); TheControlBar->showPurchaseScience(); }
	if (k == 170) { bild("8-rangfenster"); TheControlBar->hidePurchaseScience();
		const char *e[] = { "Cyborg", "Titan", "Ghost", "Zecke", "Vanguard", "Phantom", "Laserfahrzeug", "Naniten", "Artillerie", "Atlas", "SuperMech", "Zenit" }; Int i = 0; for (const char *t : e) { stell((std::string("JudgementMercer") + t).c_str(), -190.0f + 38.0f * i, -120.0f - (i % 2) * 40.0f); ++i; }
		stell("AmericaTankCrusader", -120, -220); stell("AmericaTankPaladin", -60, -220); stell("JudgementMercerKaserne", -170, 90); stell("JudgementMercerWaffenfabrik", 190, 60); stell("JudgementMercerSchwerfabrik", -360, 60); stell("JudgementMercerReaktor", 40, 170); stell("JudgementMercerRailgunTurm", -110, -30); stell("JudgementMercerPhalanxTurm", 110, -50); stell("JudgementMercerStrategiezentrum", -40, 190); stell("JudgementMercerFlugplatz", 330, -100); }
	if (k == 260) { bild("9-einheiten"); nimm("JudgementMercerKaserne"); }
	if (k == 290) { bild("10-kaserne"); nimm("JudgementMercerWaffenfabrik"); }
	if (k == 320) { bild("11-fabrik"); nimm("JudgementMercerSchwerfabrik"); }
	if (k == 335) { bild("11b-titanwerft"); nimm("JudgementMercerFlugplatz"); }
	if (k == 350) { bild("12-flugplatz"); nimm("JudgementMercerGhost"); }
	if (k == 380) { bild("13-ghost"); nimm("JudgementMercerZenit"); }
	if (k == 400) { bild("14-zenit"); nimm("JudgementMercerBulldozer"); }	// die Leiste ist erst einige Sekunden nach dem Start eingeblendet
	if (k == 420) { bild("15-bulldozer"); TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void W3DDisplay::draw()
{
''')
ed(W, """						TheMouse->draw();	//keep applying the current cursor style so it remains hidden if needed.
					WW3D::End_Render();
""", """						TheMouse->draw();	//keep applying the current cursor style so it remains hidden if needed.
					geFoto(); // TEST-ONLY: der Ladebildschirm hat einen eigenen Weg
					WW3D::End_Render();
""")
print('ok')
