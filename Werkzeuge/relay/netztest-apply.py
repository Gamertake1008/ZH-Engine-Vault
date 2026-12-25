r"""Testpatch (nie einchecken): zwei Spiele eroeffnen, treten bei, starten und spielen von selbst.
   python netztest-apply.py <Engine-Ordner>   ; bauen mit -DRTS_DEBUG_MULTI_INSTANCE=ON ; danach git checkout -- GeneralsMD Core
Umgebung: ZH_NETZTEST=host|join, ZH_NETZTEST_LOG=<datei>, ZH_NETZTEST_BILDER=<Logikbilder bis Ende>, ZH_NETZTEST_SPIELER=<n>,
          ZH_NETZTEST_DIREKT=1: den Beitritt uebernimmt -joinLAN
          ZH_NETZTEST_ONLINE=1: ueber den Online-Knopf im Hauptmenue und die Knoepfe der Online-Lobby
          ZH_NETZTEST_HEIM=1: nach der Partie zurueck in die Lobby und eine zweite Partie spielen
          ZH_NETZTEST_WECHSEL=1: der Gastgeber verlaesst den vollen Raum, ein Gast uebernimmt ihn, der alte Gastgeber kommt ueber die Liste zurueck
          ZH_NETZTEST_MENUE=1: vorher Online-Lobby auf und zu, dann lokales Netz auf und zu, erst dann richtig (Nummer = Runde)
          ZH_NETZTEST_KLICK=1: nur die Online-Liste durchgehen, jede Partie anklicken und Beitreten druecken
          ZH_NETZTEST_RUECK=1: der Mitspieler verlaesst den Spielraum einmal und tritt ein zweites Mal bei
          ZH_NETZTEST_DOK=<Ordner\>: eigener Dokumente-Ordner (Karten, Einstellungen) fuer dieses Spiel
          ZH_NETZTEST_VOELKER=<Seite>[,<Seite>...][;<Seite>:<E|N|H>,...]: Voelker der Menschen, nach dem Strichpunkt Computergegner (z. B. AmericaMercerGeneral;China:H)
          ZH_NETZTEST_KNOPF=1: jeder Mensch bekommt am Anfang jedes Gebaeude und jede Einheit seiner Seite, Geld und Generalspunkte und drueckt dann
                          dauernd zufaellige Knoepfe (alle 3 Bilder), ueber dieselben Netz-Nachrichten wie ein Klick. Im Protokoll steht, welche.
          ZH_NETZTEST_ALT=1: Nachschicken fest nach 2 s wie frueher"""
import os, sys
R = sys.argv[1]; G = 'GeneralsMD/Code/GameEngine/Source/GameClient/'; M = G + 'GUI/GUICallbacks/Menus/'
def patch(rel, *paare):
    p = os.path.join(R, rel); t = open(p, encoding='latin-1', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
    for a, b in paare:
        assert t.count(a) == 1, (rel, a[:70], t.count(a)); t = t.replace(a, b)
    open(p, 'w', encoding='latin-1', newline='').write(t.replace('\n', nl))
patch(M + 'MainMenu.cpp', ('	if (TheGlobalData->m_joinLANAddress.isNotEmpty() && !buttonPushed', '''	static Bool zhOnce = FALSE; static UnsignedInt zhClicks = 0, zhNextClick = 0; static Int zhRound = 0;
	const Int zhRoundNow = getenv("ZH_NETZTEST_MENUE") ? atoi(getenv("ZH_NETZTEST_MENUE")) : 0;
	if (zhRoundNow != zhRound) { zhRound = zhRoundNow; zhClicks = 0; }
	if (getenv("ZH_NETZTEST_ONLINE") && zhClicks < 2 && !buttonPushed && !isShuttingDown && !dontAllowTransitions && !showLogo && TheShell->isAnimFinished() && TheTransitionHandler->isFinished() && timeGetTime() > zhNextClick)
	{
		zhNextClick = timeGetTime() + 2000;
		GameWindow *zhButton = zhClicks++ ? (zhRound == 2 ? buttonNetwork : buttonOnline) : buttonMultiPlayer;
		TheWindowManager->winSendSystemMsg(parentMainMenu, GBM_SELECTED, (WindowMsgData)zhButton, zhButton->winGetWindowId());
	}
	if ((TheGlobalData->m_joinLANAddress.isNotEmpty() || (getenv("ZH_NETZTEST") && !getenv("ZH_NETZTEST_ONLINE") && !(getenv("ZH_NETZTEST_DIREKT") && strcmp(getenv("ZH_NETZTEST"), "host")) && !zhOnce)) && !buttonPushed'''),
 ('		buttonPushed = TRUE;\n		TheShell->push( "Menus/LanLobbyMenu.wnd" );\n	}\n\n	// We', '		buttonPushed = TRUE;\n		zhOnce = TRUE;\n		TheShell->push( "Menus/LanLobbyMenu.wnd" );\n	}\n\n	// We'))
patch(M + 'LanLobbyMenu.cpp', ('	if (LANSocketErrorDetected == TRUE) {\n		LANSocketErrorDetected = FALSE;', '''	const Int zhRound = getenv("ZH_NETZTEST_MENUE") ? atoi(getenv("ZH_NETZTEST_MENUE")) : 3;
	if (zhRound < 3)
	{
		static UnsignedInt zhLeave = 0;
		if (TheLAN && !justEntered && !LANbuttonPushed && !LANisShuttingDown && TheShell->isAnimFinished() && TheTransitionHandler->isFinished())
		{
			if (zhLeave == 0) zhLeave = timeGetTime() + 2500;
			else if (timeGetTime() > zhLeave)
			{
				zhLeave = 0; _putenv(zhRound == 1 ? "ZH_NETZTEST_MENUE=2" : "ZH_NETZTEST_MENUE=3");
				TheWindowManager->winSendSystemMsg(parentLanLobby, GBM_SELECTED, (WindowMsgData)buttonBack, buttonBackID);
			}
		}
	}
	else if (OnlineLobby::isOpen() && getenv("ZH_NETZTEST_ONLINE"))
	{
		static UnsignedInt zhNext = 0, zhClick = 0; static Bool zhSelected = FALSE;
		const Bool zhHost = !strcmp(getenv("ZH_NETZTEST"), "host");
		if (TheLAN && TheLAN->isIdle() && !OnlineLobby::hasSeat() && !justEntered && !LANbuttonPushed && !LANisShuttingDown && TheTransitionHandler->isFinished()
			&& OnlineLobby::getStatus() == OnlineLobby::STATUS_CONNECTED && timeGetTime() > zhNext && (zhHost || !OnlineLobby::getGames().empty()))
		{
			zhNext = timeGetTime() + 5000;
			if (getenv("ZH_NETZTEST_KLICK"))
			{
				zhNext = timeGetTime() + 2000;
				if (OnlineLobby::getGames().empty()) {}
				else if (zhClick++ % 2 == 0) GadgetListBoxSetSelected(listboxGames, (zhClick / 2) % OnlineLobby::getGames().size());
				else TheWindowManager->winSendSystemMsg(parentLanLobby, GBM_SELECTED, (WindowMsgData)buttonJoin, buttonJoinID);
			}
			else if (zhHost) TheWindowManager->winSendSystemMsg(parentLanLobby, GBM_SELECTED, (WindowMsgData)buttonHost, buttonHostID);
			else if (!zhSelected || !getSelectedOnlineGame()) { GadgetListBoxSetSelected(listboxGames, 0); zhSelected = TRUE; }
			else TheWindowManager->winSendSystemMsg(parentLanLobby, GBM_SELECTED, (WindowMsgData)buttonJoin, buttonJoinID);
		}
	}
	else if (const char *zh = getenv("ZH_NETZTEST_DIREKT") && strcmp(getenv("ZH_NETZTEST"), "host") ? nullptr : getenv("ZH_NETZTEST"))
	{
		static UnsignedInt zhNext = 0;
		if (TheLAN && !TheLAN->GetMyGame() && !justEntered && !LANbuttonPushed && !LANisShuttingDown && TheGlobalData->m_joinLANAddress.isEmpty() && !joinLANStarted
			&& TheShell->isAnimFinished() && TheTransitionHandler->isFinished() && timeGetTime() > zhNext)
		{
			zhNext = timeGetTime() + 3000;
			if (!strcmp(zh, "host")) TheLAN->RequestGameCreate(L"", FALSE);
			else if (LANGameInfo *g = TheLAN->LookupGameByListOffset(0)) TheLAN->RequestGameJoin(g);
		}
	}
	if (LANSocketErrorDetected == TRUE) {
		LANSocketErrorDetected = FALSE;'''))
patch(M + 'LanGameOptionsMenu.cpp', ('	//TheLAN->update(); // this is handled in the lobby\n', '''	if (const char *zh = getenv("ZH_NETZTEST"))
	{
		static UnsignedInt zhNext = 0; static Bool zhStarted = FALSE; static Int zhSeed = 0;
		LANGameInfo *g = TheLAN ? TheLAN->GetMyGame() : nullptr;
		if (g && g->getSeed() != zhSeed) { zhSeed = g->getSeed(); zhStarted = FALSE; }
		if (g && !zhStarted && timeGetTime() > zhNext)
		{
			zhNext = timeGetTime() + 1000;
			Int humans = 0, ready = 0;
			for (Int i = 0; i < MAX_SLOTS; ++i) if (g->getSlot(i)->isHuman()) { ++humans; if (i == g->getLocalSlotNum() || g->getSlot(i)->isAccepted()) ++ready; }
			const Int want = getenv("ZH_NETZTEST_SPIELER") ? atoi(getenv("ZH_NETZTEST_SPIELER")) : 2;
			static UnsignedInt zhBack = getenv("ZH_NETZTEST_RUECK") && strcmp(zh, "host") ? 3 : 0;
			if (zhBack) { if (--zhBack == 0) TheWindowManager->winSendSystemMsg(parentLanGameOptions, GBM_SELECTED, (WindowMsgData)buttonBack, buttonBackID); }
			else if (TheLAN->AmIHost() && !strcmp(zh, "host") && getenv("ZH_NETZTEST_WECHSEL"))
			{
				if (humans >= want) { _putenv("ZH_NETZTEST=gast"); TheWindowManager->winSendSystemMsg(parentLanGameOptions, GBM_SELECTED, (WindowMsgData)buttonBack, buttonBackID); }
			}
			else if (static Bool zhOwn = FALSE; !TheLAN->AmIHost() && humans >= want && g->getLocalSlotNum() >= 0 && !zhOwn && getenv("ZH_NETZTEST_VOELKER"))
			{
				// Ein Gast waehlt sein Volk selbst, sonst steht er beim Start auf Zufall.
				zhOwn = TRUE; char zhText[512]; strncpy(zhText, getenv("ZH_NETZTEST_VOELKER"), 511); zhText[511] = 0;
				if (char *zhAI = strchr(zhText, ';')) *zhAI = 0;
				char *t = strtok(zhText, ","); for (Int i = 0; t && i < g->getLocalSlotNum(); ++i) t = strtok(nullptr, ",");
				if (t) { AsciiString zhName; zhName.format("Faction%s", t); AsciiString zhOpt; zhOpt.format("PlayerTemplate=%d", ThePlayerTemplateStore->getTemplateNumByName(zhName)); TheLAN->RequestGameOptions(zhOpt, TRUE); }
				zhNext = timeGetTime() + 5000;
			}
			else if (!TheLAN->AmIHost()) { if (g->getLocalSlotNum() >= 0 && !g->getSlot(g->getLocalSlotNum())->isAccepted()) TheLAN->RequestAccept(); }
			else if (static Bool zhSides = FALSE; humans >= want && !zhSides && getenv("ZH_NETZTEST_VOELKER"))
			{
				zhSides = TRUE; char zhText[512]; strncpy(zhText, getenv("ZH_NETZTEST_VOELKER"), 511); zhText[511] = 0;
				char *zhAI = strchr(zhText, ';'); if (zhAI) *zhAI++ = 0;
				AsciiString zhName; Int zhSlot = 0;
				for (char *t = strtok(zhText, ","); t; t = strtok(nullptr, ","), ++zhSlot) { zhName.format("Faction%s", t); g->getSlot(zhSlot)->setPlayerTemplate(ThePlayerTemplateStore->getTemplateNumByName(zhName)); }
				zhSlot = 0;
				for (char *t = zhAI ? strtok(zhAI, ",") : nullptr; t; t = strtok(nullptr, ","))
				{
					while (zhSlot < MAX_SLOTS && g->getSlot(zhSlot)->isHuman()) ++zhSlot; if (zhSlot >= MAX_SLOTS) break;
					char *d = strchr(t, ':'); const char zhLevel = d ? d[1] : 'H'; if (d) *d = 0; zhName.format("Faction%s", t);
					LANGameSlot c; c.setState(zhLevel == 'E' ? SLOT_EASY_AI : zhLevel == 'N' ? SLOT_MED_AI : SLOT_BRUTAL_AI); c.setPlayerTemplate(ThePlayerTemplateStore->getTemplateNumByName(zhName)); g->setSlot(zhSlot++, c);
				}
				g->resetAccepted(); TheLAN->RequestGameOptions(GenerateGameOptionsString(), TRUE); zhNext = timeGetTime() + 3000;
			}
			else if (humans >= want && ready == humans) { zhStarted = TRUE; StartPressed(); }
		}
	}
'''))
patch(G + 'GameClient.cpp', ('void GameClient::update()\n{\n', '''#include "GameLogic/TerrainLogic.h"
#include "GameNetwork/NetworkInterface.h"
#include "GameClient/GUICallbacks.h"
static void zhCollect(Object *obj, void *data)
{
	if (obj->isKindOf(KINDOF_CAN_ATTACK) && !obj->isKindOf(KINDOF_STRUCTURE) || obj->isKindOf(KINDOF_DOZER)) ((std::vector<Object *> *)data)->push_back(obj);
}
#include "GameClient/ControlBar.h"
#include "Common/SpecialPower.h"
#include "Common/Upgrade.h"
#include "Common/Science.h"
#include "Common/ThingTemplate.h"
#include "Common/PlayerTemplate.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include <map>
#include <string>
static void zhPressButton(std::map<std::string, Int> &pressed)
{
	Player *me = ThePlayerList->getLocalPlayer();
	static UnsignedInt seed = 7919u * (me->getPlayerIndex() + 1); auto rnd = [&](Int n) { seed = seed * 1664525u + 1013904223u; return n > 0 ? (Int)((seed >> 8) % (UnsignedInt)n) : 0; };
	std::vector<Object *> own, other;
	for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
	{
		if (o->isEffectivelyDead()) continue;
		if (o->getControllingPlayer() == me) { if (o->getCommandSetString().isNotEmpty()) own.push_back(o); }
		else if (me->getRelationship(o->getTeam()) == ENEMIES && o->isKindOf(KINDOF_SELECTABLE)) other.push_back(o);
	}
	if (own.empty()) return;
	Object *o = own[rnd((Int)own.size())]; Object *near_ = rnd(2) && !other.empty() ? other[rnd((Int)other.size())] : own[rnd((Int)own.size())];
	Coord3D p = *near_->getPosition(); p.x += rnd(200) - 100; p.y += rnd(200) - 100; p.z = TheTerrainLogic->getGroundHeight(p.x, p.y);
	const Int art = rnd(20); AsciiString set = o->getCommandSetString(); const PlayerTemplate *pt = me->getPlayerTemplate();
	if (art == 0) set = rnd(3) == 0 ? pt->getPurchaseScienceCommandSetRank1() : rnd(2) ? pt->getPurchaseScienceCommandSetRank3() : pt->getPurchaseScienceCommandSetRank8();
	else if (art <= 2) set = pt->getSpecialPowerShortcutCommandSet();
	auto send = [&](GameMessage::Type t) { return TheMessageStream->appendMessage(t); };
	if (art > 2) { GameMessage *m = send(GameMessage::MSG_CREATE_SELECTED_GROUP_NO_SOUND); m->appendBooleanArgument(TRUE); m->appendObjectIDArgument(o->getID()); }
	if (art >= 18)
	{
		if (art == 18 && !other.empty()) { send(GameMessage::MSG_DO_ATTACK_OBJECT)->appendObjectIDArgument(other[rnd((Int)other.size())]->getID()); ++pressed["(Angriff)"]; }
		else { send(GameMessage::MSG_DO_ATTACKMOVETO)->appendLocationArgument(p); ++pressed["(Angriffsbewegung)"]; }
		return;
	}
	const CommandSet *cs = TheControlBar->findCommandSet(set); if (!cs) return;
	std::vector<const CommandButton *> k; for (Int i = 0; i < MAX_COMMANDS_PER_SET; ++i) if (const CommandButton *c = cs->getCommandButton(i)) k.push_back(c);
	if (k.empty()) return;
	const CommandButton *c = k[rnd((Int)k.size())]; const UnsignedInt opt = c->getOptions(); Bool sent = TRUE;
	switch (c->getCommandType())
	{
		case GUI_COMMAND_SPECIAL_POWER: case GUI_COMMAND_SPECIAL_POWER_FROM_SHORTCUT:
		{
			const SpecialPowerTemplate *sp = c->getSpecialPowerTemplate(); if (!sp) return; ObjectID src = INVALID_ID;
			if (c->getCommandType() == GUI_COMMAND_SPECIAL_POWER_FROM_SHORTCUT) { Object *q = me->findMostReadyShortcutSpecialPowerOfType(sp->getSpecialPowerType()); if (!q) return; src = q->getID(); }
			if (opt & COMMAND_OPTION_NEED_OBJECT_TARGET) { Object *z = (opt & NEED_TARGET_ENEMY_OBJECT) && !other.empty() ? other[rnd((Int)other.size())] : own[rnd((Int)own.size())]; GameMessage *m = send(GameMessage::MSG_DO_SPECIAL_POWER_AT_OBJECT); m->appendIntegerArgument(sp->getID()); m->appendObjectIDArgument(z->getID()); m->appendIntegerArgument(opt); m->appendObjectIDArgument(src); }
			else if (opt & NEED_TARGET_POS) { GameMessage *m = send(GameMessage::MSG_DO_SPECIAL_POWER_AT_LOCATION); m->appendIntegerArgument(sp->getID()); m->appendLocationArgument(p); m->appendRealArgument(INVALID_ANGLE); m->appendObjectIDArgument(INVALID_ID); m->appendIntegerArgument(opt); m->appendObjectIDArgument(src); }
			else { GameMessage *m = send(GameMessage::MSG_DO_SPECIAL_POWER); m->appendIntegerArgument(sp->getID()); m->appendIntegerArgument(opt); m->appendObjectIDArgument(src); }
			break;
		}
		case GUI_COMMAND_UNIT_BUILD: { ProductionUpdateInterface *q = o->getProductionUpdateInterface(); if (!q || !c->getThingTemplate()) return; GameMessage *m = send(GameMessage::MSG_QUEUE_UNIT_CREATE); m->appendIntegerArgument(c->getThingTemplate()->getTemplateID()); m->appendIntegerArgument(q->requestUniqueUnitID()); break; }
		case GUI_COMMAND_PLAYER_UPGRADE: case GUI_COMMAND_OBJECT_UPGRADE: { if (!c->getUpgradeTemplate()) return; GameMessage *m = send(GameMessage::MSG_QUEUE_UPGRADE); m->appendObjectIDArgument(o->getID()); m->appendIntegerArgument(c->getUpgradeTemplate()->getUpgradeNameKey()); break; }
		case GUI_COMMAND_DOZER_CONSTRUCT: { if (!c->getThingTemplate()) return; GameMessage *m = send(GameMessage::MSG_DOZER_CONSTRUCT); m->appendIntegerArgument(c->getThingTemplate()->getTemplateID()); m->appendLocationArgument(p); m->appendRealArgument(0.0f); break; }
		case GUI_COMMAND_PURCHASE_SCIENCE: { if (c->getScienceVec().empty()) return; send(GameMessage::MSG_PURCHASE_SCIENCE)->appendIntegerArgument(c->getScienceVec()[rnd((Int)c->getScienceVec().size())]); break; }
		case GUI_COMMAND_FIRE_WEAPON:
			if (opt & COMMAND_OPTION_NEED_OBJECT_TARGET) { GameMessage *m = send(GameMessage::MSG_DO_WEAPON_AT_OBJECT); m->appendIntegerArgument(c->getWeaponSlot()); m->appendObjectIDArgument(near_->getID()); m->appendIntegerArgument(c->getMaxShotsToFire()); }
			else if (opt & NEED_TARGET_POS) { GameMessage *m = send(GameMessage::MSG_DO_WEAPON_AT_LOCATION); m->appendIntegerArgument(c->getWeaponSlot()); m->appendLocationArgument(p); m->appendIntegerArgument(c->getMaxShotsToFire()); m->appendObjectIDArgument(INVALID_ID); }
			else { GameMessage *m = send(GameMessage::MSG_DO_WEAPON); m->appendIntegerArgument(c->getWeaponSlot()); m->appendIntegerArgument(c->getMaxShotsToFire()); }
			break;
		case GUI_COMMAND_SWITCH_WEAPON: send(GameMessage::MSG_SWITCH_WEAPONS)->appendIntegerArgument(c->getWeaponSlot()); break;
		case GUI_COMMAND_GUARD: case GUI_COMMAND_GUARD_WITHOUT_PURSUIT: case GUI_COMMAND_GUARD_FLYING_UNITS_ONLY: { GameMessage *m = send(GameMessage::MSG_DO_GUARD_POSITION); m->appendLocationArgument(p); m->appendIntegerArgument(c->getCommandType() == GUI_COMMAND_GUARD ? 0 : c->getCommandType() == GUI_COMMAND_GUARD_WITHOUT_PURSUIT ? 1 : 2); break; }
		case GUI_COMMAND_STOP: send(GameMessage::MSG_DO_STOP); break;
		case GUI_COMMAND_EVACUATE: send(GameMessage::MSG_EVACUATE); break;
		case GUI_COMMAND_TOGGLE_OVERCHARGE: send(GameMessage::MSG_TOGGLE_OVERCHARGE); break;
		case GUI_COMMAND_HACK_INTERNET: send(GameMessage::MSG_INTERNET_HACK); break;
		case GUI_COMMAND_SET_RALLY_POINT: { GameMessage *m = send(GameMessage::MSG_SET_RALLY_POINT); m->appendObjectIDArgument(o->getID()); m->appendLocationArgument(p); break; }
		case GUI_COMMAND_SELL: if (rnd(20)) return; send(GameMessage::MSG_SELL); break;
		default: sent = FALSE; break;
	}
	++pressed[(sent ? "" : "nicht gesendet: ") + std::string(c->getName().str())];
}
static void zhNetTest()
{
	static FILE *f = nullptr; static UnsignedInt last = 0, lastTime = 0, over100 = 0, over250 = 0, over1000 = 0, longest = 0, cmds = 0, start = 0; static Bool done = FALSE;
	static UnsignedInt leave = 0;
	if (leave && timeGetTime() > leave && TheGameLogic)
	{
		// Beim ersten Mal oeffnet sich das Pausenmenue, aber nur wenn das Fenster gerade aktiv ist (canOpenQuitMenu). Also druecken, bis die Partie weg ist.
		const Bool menu = TheInGameUI->isQuitMenuVisible(), inGame = TheGameLogic->isInGame() && !TheGameLogic->isInShellGame();
		leave = inGame ? timeGetTime() + 1000 : 0;
		if (inGame) { TheGameLogic->quit(FALSE); if (menu) destroyQuitMenu(); return; }
	}
	// Den Knopf der Abrechnung hier druecken und nicht in ScoreScreenUpdate: ein echter Klick kommt auch ausserhalb von Shell::update an,
	// und nach einer Partie schliessen sich zwei Seiten auf einmal (LanGameOptionsMenuInit), das vertraegt die Schleife dort nicht.
	static UnsignedInt ok = 0;
	if (getenv("ZH_NETZTEST_HEIM") && timeGetTime() > ok)
	{
		const NameKeyType okID = TheNameKeyGenerator->nameToKey("ScoreScreen.wnd:ButtonOk");
		GameWindow *score = TheWindowManager->winGetWindowFromId(nullptr, TheNameKeyGenerator->nameToKey("ScoreScreen.wnd:ParentScoreScreen"));
		GameWindow *button = score ? TheWindowManager->winGetWindowFromId(score, okID) : nullptr;
		if (button && !button->winIsHidden())
		{
			if (ok) TheWindowManager->winSendSystemMsg(score, GBM_SELECTED, (WindowMsgData)button, okID);
			ok = timeGetTime() + 3000;
		}
	}
	if (done && !leave && getenv("ZH_NETZTEST_HEIM") && TheGameLogic && (!TheGameLogic->isInGame() || TheGameLogic->isInShellGame()))
	{
		done = FALSE; f = fopen(getenv("ZH_NETZTEST_LOG"), "a"); fprintf(f, "Spiel begonnen\\n"); fflush(f);
		last = lastTime = over100 = over250 = over1000 = longest = cmds = start = 0;
	}
	if (!getenv("ZH_NETZTEST_LOG") || !TheNetwork || !TheGameLogic || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame() || done) return;
	const UnsignedInt frame = TheGameLogic->getFrame(), now = timeGetTime();
	if (!f) { f = fopen(getenv("ZH_NETZTEST_LOG"), "w"); fprintf(f, "Spiel begonnen\\n"); }
	if (frame == last) return;
	if (last > 60) { const UnsignedInt d = now - lastTime; if (d > 100) ++over100; if (d > 250) ++over250; if (d > 1000) ++over1000; if (d > longest) longest = d; }
	if (last <= 60) start = now;
	static std::map<std::string, Int> zhPressed;
	if (getenv("ZH_NETZTEST_KNOPF") && frame % 3 == 0 && frame > 150) zhPressButton(zhPressed);
	else if (frame % 10 == 0 && frame > 60)
	{
		std::vector<Object *> own; ThePlayerList->getLocalPlayer()->iterateObjects(zhCollect, &own);
		if (!own.empty())
		{
			Object *o = own[(frame / 10) % own.size()];
			GameMessage *m = TheMessageStream->appendMessage(GameMessage::MSG_CREATE_SELECTED_GROUP_NO_SOUND); m->appendBooleanArgument(TRUE); m->appendObjectIDArgument(o->getID());
			Coord3D p = *o->getPosition(); p.x += 60.0f * cos(frame * 0.37f); p.y += 60.0f * sin(frame * 0.37f); p.z = TheTerrainLogic->getGroundHeight(p.x, p.y);
			TheMessageStream->appendMessage(GameMessage::MSG_DO_MOVETO)->appendLocationArgument(p); ++cmds;
		}
	}
	if (frame % 300 == 0) { fprintf(f, "Bild %u CRC %08X Vorlauf %u Mismatch %d\\n", frame, TheGameLogic->getCRC(CRC_RECALC), TheNetwork->getRunAhead(), (int)TheNetwork->sawCRCMismatch()); fflush(f); }
	last = frame; lastTime = now;
	if (frame >= (UnsignedInt)atoi(getenv("ZH_NETZTEST_BILDER")))
	{
		for (auto &x : zhPressed) fprintf(f, "KNOPF %s %d\\n", x.first.c_str(), x.second);
		fprintf(f, "ENDE Bild %u, %.1f Bilder/s, Befehle %u, Pausen >100 ms: %u, >250: %u, >1000: %u, laengste %u ms, Mismatch %d\\n", frame, (frame - 60) * 1000.0 / (now - start), cmds, over100, over250, over1000, longest, (int)TheNetwork->sawCRCMismatch());
		fclose(f); done = TRUE; if (getenv("ZH_NETZTEST_HEIM")) leave = now + 1000;
	}
}
void GameClient::update()
{
	zhNetTest();
'''))
patch('Core/GameEngine/Source/GameNetwork/Connection.cpp', ('	time_t retryTime = m_retryTime;\n', '	static const bool zhOld = getenv("ZH_NETZTEST_ALT") != nullptr;\n	if (zhOld) return MaxRetryTime;\n	time_t retryTime = m_retryTime;\n'))
patch('GeneralsMD/Code/GameEngine/Source/Common/GlobalData.cpp', ('	m_userDataDir = BuildUserDataPathFromRegistry();\n', '	m_userDataDir = getenv("ZH_NETZTEST_DOK") ? AsciiString(getenv("ZH_NETZTEST_DOK")) : BuildUserDataPathFromRegistry();\n'))
patch('Core/GameEngine/Source/GameNetwork/LANAPI.cpp', ('	m_localIP = localIP;\n', '	if (const char *zh = getenv("ZH_NETZTEST_IP")) localIP = ResolveIP(zh);\n	m_localIP = localIP;\n'))
# ZH_NETZTEST_NACH=<datei>: die Aufnahme (Replay) ohne Bild abspielen und dieselben Pruefsummen schreiben wie die Spieler (danach vergleichen).
# Achtung: "Cannot open replay" (z. B. andere Spieldaten) endet ohne Fehlermeldung, dann fehlt die Datei.
patch('GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp', ('		m_frame++;\n		m_hasUpdated = TRUE;\n', '''		m_frame++;
		m_hasUpdated = TRUE;
		if (getenv("ZH_NETZTEST_KNOPF")) zhAufbau();
		if (const char *zhNach = getenv("ZH_NETZTEST_NACH"))
		{
			static FILE *zhF = fopen(zhNach, "w");
			if (zhF && m_frame % 300 == 0 && !isInShellGame()) { fprintf(zhF, "Bild %u CRC %08X\\n", m_frame, getCRC(CRC_RECALC)); fflush(zhF); }
		}
'''))
patch('GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp', ('void GameLogic::update()\n{\n', r'''#include "GameLogic/Module/CreateModule.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameLogic/TerrainLogic.h"
static void zhAufbau()
{
	const UnsignedInt b = TheGameLogic->getFrame(); if (!TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
	{
		Player *a = ThePlayerList->getNthPlayer(i); if (a->getPlayerType() != PLAYER_HUMAN || a->isPlayerObserver() || a->getSide().isEmpty()) continue;
		if (b == 60)
		{
			a->getMoney()->deposit(500000, FALSE); a->setRankLevel(5); a->addSciencePurchasePoints(12);
			Object *z = nullptr; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == a && o->isKindOf(KINDOF_COMMANDCENTER)) z = o; if (!z) continue;
			const Coord3D m = *z->getPosition(); Int haus = 0, einheit = 0;
			for (const ThingTemplate *t = TheThingFactory->firstTemplate(); t; t = t->friend_getNextTemplate())
			{
				if (t->getDefaultOwningSide() != a->getSide() || t->getBuildable() == BSTATUS_NO || t->calcCostToBuild(a) <= 0 || t->isKindOf(KINDOF_COMMANDCENTER) || t->friend_getCommandSetString().isEmpty() || haus + einheit > 160) continue;
				const Bool bau = t->isKindOf(KINDOF_STRUCTURE); const Int n = bau ? haus++ : einheit++, ring = n / 12 + 1; const Real w = n * 0.5236f, r = bau ? 180.0f + 130.0f * ring : 90.0f + 35.0f * ring;
				Coord3D p; p.set(m.x + r * cos(w), m.y + r * sin(w), 0); p.z = TheTerrainLogic->getGroundHeight(p.x, p.y);
				Object *o = TheThingFactory->newObject(t, a->getDefaultTeam()); o->setPosition(&p);
				for (BehaviorModule **k = o->getBehaviorModules(); *k; ++k) if (CreateModuleInterface *c = (*k)->getCreate()) c->onBuildComplete();
			}
		}
		if (b >= 300 && b % 600 == 0)	// alle Faehigkeiten wieder bereit
			for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == a) for (BehaviorModule **k = o->getBehaviorModules(); *k; ++k) if (SpecialPowerModuleInterface *s = (*k)->getSpecialPower()) s->setReadyFrame(b);
	}
}
void GameLogic::update()
{
'''))
