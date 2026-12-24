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
	if (frame % 10 == 0 && frame > 60)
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
		if (const char *zhNach = getenv("ZH_NETZTEST_NACH"))
		{
			static FILE *zhF = fopen(zhNach, "w");
			if (zhF && m_frame % 300 == 0 && !isInShellGame()) { fprintf(zhF, "Bild %u CRC %08X\\n", m_frame, getCRC(CRC_RECALC)); fflush(zhF); }
		}
'''))
