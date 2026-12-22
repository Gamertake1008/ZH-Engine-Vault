r"""Testpatch (nie einchecken): zwei Spiele eroeffnen, treten bei, starten und spielen von selbst.
   python netztest-apply.py <Engine-Ordner>   ; bauen mit -DRTS_DEBUG_MULTI_INSTANCE=ON ; danach git checkout -- GeneralsMD Core
Umgebung: ZH_NETZTEST=host|join, ZH_NETZTEST_LOG=<datei>, ZH_NETZTEST_BILDER=<Logikbilder bis Ende>, ZH_NETZTEST_SPIELER=<n>,
          ZH_NETZTEST_DIREKT=1: Eroeffnen und Beitreten uebernehmen -hostLAN und -joinLAN
          ZH_NETZTEST_ALT=1: Nachschicken fest nach 2 s wie frueher"""
import os, sys
R = sys.argv[1]; G = 'GeneralsMD/Code/GameEngine/Source/GameClient/'; M = G + 'GUI/GUICallbacks/Menus/'
def patch(rel, *paare):
    p = os.path.join(R, rel); t = open(p, encoding='latin-1', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
    for a, b in paare:
        assert t.count(a) == 1, (rel, a[:70], t.count(a)); t = t.replace(a, b)
    open(p, 'w', encoding='latin-1', newline='').write(t.replace('\n', nl))
patch(M + 'MainMenu.cpp', ('	if ((TheGlobalData->m_joinLANAddress.isNotEmpty() || TheGlobalData->m_hostLAN) && !buttonPushed', '	static Bool zhOnce = FALSE;\n	if ((TheGlobalData->m_joinLANAddress.isNotEmpty() || TheGlobalData->m_hostLAN || (getenv("ZH_NETZTEST") && !getenv("ZH_NETZTEST_DIREKT") && !zhOnce)) && !buttonPushed'),
 ('		buttonPushed = TRUE;\n		TheShell->push( "Menus/LanLobbyMenu.wnd" );\n	}\n\n	// We', '		buttonPushed = TRUE;\n		zhOnce = TRUE;\n		TheShell->push( "Menus/LanLobbyMenu.wnd" );\n	}\n\n	// We'))
patch(M + 'LanLobbyMenu.cpp', ('	if (LANSocketErrorDetected == TRUE) {\n		LANSocketErrorDetected = FALSE;', '''	if (const char *zh = getenv("ZH_NETZTEST_DIREKT") ? nullptr : getenv("ZH_NETZTEST"))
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
		static UnsignedInt zhNext = 0; static Bool zhStarted = FALSE;
		LANGameInfo *g = TheLAN ? TheLAN->GetMyGame() : nullptr;
		if (g && !zhStarted && timeGetTime() > zhNext)
		{
			zhNext = timeGetTime() + 1000;
			Int humans = 0, ready = 0;
			for (Int i = 0; i < MAX_SLOTS; ++i) if (g->getSlot(i)->isHuman()) { ++humans; if (i == 0 || g->getSlot(i)->isAccepted()) ++ready; }
			const Int want = getenv("ZH_NETZTEST_SPIELER") ? atoi(getenv("ZH_NETZTEST_SPIELER")) : 2;
			if (strcmp(zh, "host")) { if (g->getLocalSlotNum() >= 0 && !g->getSlot(g->getLocalSlotNum())->isAccepted()) TheLAN->RequestAccept(); }
			else if (humans >= want && ready == humans) { zhStarted = TRUE; StartPressed(); }
		}
	}
'''))
patch(G + 'GameClient.cpp', ('void GameClient::update()\n{\n', '''#include "GameLogic/TerrainLogic.h"
#include "GameNetwork/NetworkInterface.h"
static void zhCollect(Object *obj, void *data)
{
	if (obj->isKindOf(KINDOF_CAN_ATTACK) && !obj->isKindOf(KINDOF_STRUCTURE) || obj->isKindOf(KINDOF_DOZER)) ((std::vector<Object *> *)data)->push_back(obj);
}
static void zhNetTest()
{
	static FILE *f = nullptr; static UnsignedInt last = 0, lastTime = 0, over100 = 0, over250 = 0, over1000 = 0, longest = 0, cmds = 0, start = 0; static Bool done = FALSE;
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
		fclose(f); done = TRUE;
	}
}
void GameClient::update()
{
	zhNetTest();
'''))
patch('Core/GameEngine/Source/GameNetwork/Connection.cpp', ('	time_t retryTime = m_retryTime;\n', '	static const bool zhOld = getenv("ZH_NETZTEST_ALT") != nullptr;\n	if (zhOld) return MaxRetryTime;\n	time_t retryTime = m_retryTime;\n'))
patch('Core/GameEngine/Source/GameNetwork/LANAPI.cpp', ('	m_localIP = localIP;\n', '	if (const char *zh = getenv("ZH_NETZTEST_IP")) localIP = ResolveIP(zh);\n	m_localIP = localIP;\n'))
