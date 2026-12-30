r"""Testpatch (nie einchecken), nach netztest-apply.py anwenden: kappt die Leitung eines Spiels und drueckt die Knoepfe des Ausfall-Fensters.
   python ausfall-apply.py <Engine-Ordner>
ZH_AUSFALL_DATEI=<datei>: solange es sie gibt, gehen keine Pakete raus und keine kommen an (lokales Netz und Relay).
ZH_AUSFALL_KNOPF=<knopf>:<Sekunden>[,<knopf>:<Sekunden>...]: drueckt, so lange nachdem Knoepfe zu sehen sind, den Knopf (Wait, AI, Idle), je Ausfall in dieser Reihenfolge.
ZH_AUSFALL_DEUTSCH=1: die Texte des Fensters auf Deutsch, egal welche Sprache eingestellt ist.
ZH_AUSFALL_PROTOKOLL=<datei>: Fenster auf/zu mit allen Texten, dazu alle Meldungen."""
import os, sys
R = sys.argv[1]
def patch(rel, *paare):
    p = os.path.join(R, rel); t = open(p, encoding='latin-1', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; t = t.replace('\r\n', '\n')
    for a, b in paare:
        assert t.count(a) == 1, (rel, a[:70], t.count(a)); t = t.replace(a, b)
    open(p, 'w', encoding='latin-1', newline='').write(t.replace('\n', nl))
patch('Core/GameEngine/Source/GameNetwork/udp.cpp', ('Int UDP::Write(const', '''static Bool zhIsCut()
{
	static UnsignedInt next = 0; static Bool cut = FALSE; static const char *file = getenv("ZH_AUSFALL_DATEI");
	if (file && timeGetTime() >= next) { next = timeGetTime() + 50; cut = GetFileAttributesA(file) != INVALID_FILE_ATTRIBUTES; }
	return cut;
}
Int UDP::Write(const'''), ('  ClearStatus();\n  if (m_relay.isOpen())\n    retval=m_relay.write', '  ClearStatus();\n  if (zhIsCut()) return (Int)len;\n  if (m_relay.isOpen())\n    retval=m_relay.write'),
 ('  int    alen=sizeof(sockaddr_in);\n', '  int    alen=sizeof(sockaddr_in);\n  if (zhIsCut()) { static char zhBuf[2000]; while (recvfrom(fd, zhBuf, sizeof(zhBuf), 0, nullptr, nullptr) > 0) {} return 0; }\n'))
patch('GeneralsMD/Code/GameEngine/Source/GameClient/GameClient.cpp', ('static void zhNetTest()\n{\n', r'''#include "GameClient/DisconnectMenu.h"
#include "GameClient/GameWindow.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/GadgetStaticText.h"
#include "GameClient/GadgetListBox.h"
static void zhTexte(FILE *f, GameWindow *w)
{
	for (; w; w = w->winGetNext())
	{
		if (w->winIsHidden()) continue;
		if (BitIsSet(w->winGetStyle(), GWS_STATIC_TEXT) || BitIsSet(w->winGetStyle(), GWS_PUSH_BUTTON))
		{
			UnicodeString t = BitIsSet(w->winGetStyle(), GWS_STATIC_TEXT) ? GadgetStaticTextGetText(w) : w->winGetText();
			if (!t.isEmpty()) { char b[600]; const int n = WideCharToMultiByte(CP_UTF8, 0, t.str(), -1, b, 599, nullptr, nullptr); b[n > 0 ? n - 1 : 0] = 0; fprintf(f, " | %s%s", BitIsSet(w->winGetStyle(), GWS_PUSH_BUTTON) ? (BitIsSet(w->winGetStatus(), WIN_STATUS_ENABLED) ? "[X]" : "[-]") : "", b); }
		}
		zhTexte(f, w->winGetChild());
	}
}
static void zhAusfall()
{
	static const char *file = getenv("ZH_AUSFALL_PROTOKOLL"); if (!file || !TheDisconnectMenu || !TheGameLogic || !TheNetwork) return;
	static FILE *f = fopen(file, "w"); static Bool was = FALSE; static UnsignedInt next = 0, since = 0; static Int pressed = 0; static UnsignedInt t0 = timeGetTime();
	const Bool on = TheDisconnectMenu->isScreenVisible(); const UnsignedInt now = timeGetTime();
	if (on != was) { fprintf(f, "%.1f s Bild %u: Fenster %s\n", (now - t0) / 1000.0, TheGameLogic->getFrame(), on ? "auf" : "zu"); fflush(f); was = on; next = 0; since = 0; }
	if (!on) return;
	GameWindow *w = TheWindowManager->winGetWindowFromId(nullptr, TheNameKeyGenerator->nameToKey("DisconnectScreen.wnd:DisconnectWindow"));
	if (now >= next) { next = now + 2000; fprintf(f, "%.1f s Bild %u:", (now - t0) / 1000.0, TheGameLogic->getFrame()); if (w) zhTexte(f, w->winGetChild()); fprintf(f, "\n"); fflush(f); }
	static char plan[200] = ""; static Bool read_ = FALSE; if (!read_) { read_ = TRUE; if (getenv("ZH_AUSFALL_KNOPF")) strncpy(plan, getenv("ZH_AUSFALL_KNOPF"), 199); }
	const char *p = plan; for (Int i = 0; p && i < pressed; ++i) { p = strchr(p, ','); if (p) ++p; }
	char name[20]; float seconds; if (!p || sscanf(p, "%19[^:]:%f", name, &seconds) != 2) return;
	char id[80]; snprintf(id, 80, "DisconnectScreen.wnd:ButtonKickPlayer%d", !strcmp(name, "Wait") ? 1 : !strcmp(name, "AI") ? 2 : 3); const NameKeyType key = TheNameKeyGenerator->nameToKey(id);
	GameWindow *b = TheWindowManager->winGetWindowFromId(nullptr, key);
	if (!b || b->winIsHidden() || !BitIsSet(b->winGetStatus(), WIN_STATUS_ENABLED)) return;
	if (since == 0) since = now;
	if (now - since < seconds * 1000) return;
	TheWindowManager->winSendSystemMsg(w, GBM_SELECTED, (WindowMsgData)b, key); ++pressed; since = 0;
	fprintf(f, "%.1f s Bild %u: gedrueckt %s\n", (now - t0) / 1000.0, TheGameLogic->getFrame(), name); fflush(f); next = 0;
}
static void zhNetTest()
{
	zhAusfall();
'''))
patch('GeneralsMD/Code/GameEngine/Source/GameClient/InGameUI.cpp', ('void InGameUI::addMessageText( const UnicodeString& formattedMessage, const RGBColor *rgbColor )\n{\n', '''void InGameUI::addMessageText( const UnicodeString& formattedMessage, const RGBColor *rgbColor )
{
	if (getenv("ZH_AUSFALL_PROTOKOLL") && TheNetwork)
	{
		AsciiString zhName; zhName.format("%s.meldungen", getenv("ZH_AUSFALL_PROTOKOLL")); static FILE *zhF = fopen(zhName.str(), "w"); char b[600];
		const int n = WideCharToMultiByte(CP_UTF8, 0, formattedMessage.str(), -1, b, 599, nullptr, nullptr); b[n > 0 ? n - 1 : 0] = 0;
		fprintf(zhF, "Bild %u: %s\\n", TheGameLogic->getFrame(), b); fflush(zhF);
	}
'''))
patch('Core/GameEngine/Source/GameNetwork/DisconnectManager.cpp', ('GetRegistryLanguage().compareNoCase("german") == 0;', 'getenv("ZH_AUSFALL_DEUTSCH") != nullptr || GetRegistryLanguage().compareNoCase("german") == 0;'))
# <ZH_AUSFALL_PROTOKOLL>.daten: steht das Spiel laenger als 3 s, je Spieler angekuendigte und vorhandene Befehle des Bildes; dazu die Schritte der Rueckkehr
patch('Core/GameEngine/Source/GameNetwork/ConnectionManager.cpp', ('void ConnectionManager::update(Bool isInGame) {\n', '''static void zhLog(const char *format, ...)
{
	if (!getenv("ZH_AUSFALL_PROTOKOLL")) return;
	AsciiString name; name.format("%s.daten", getenv("ZH_AUSFALL_PROTOKOLL")); static FILE *f = fopen(name.str(), "w"); static UnsignedInt t0 = timeGetTime();
	fprintf(f, "%.2f s Bild %u: ", (timeGetTime() - t0) / 1000.0, TheGameLogic->getFrame()); va_list a; va_start(a, format); vfprintf(f, format, a); va_end(a); fputc(10, f); fflush(f);
}
void ConnectionManager::update(Bool isInGame) {
	if (isInGame) {
		static UnsignedInt zhFrame = 0, zhSince = 0, zhNext = 0; const UnsignedInt zhNow = timeGetTime();
		if (TheGameLogic->getFrame() != zhFrame) { zhFrame = TheGameLogic->getFrame(); zhSince = zhNow; zhNext = zhNow + 3000; }
		if (zhNow >= zhNext && zhNow - zhSince >= 3000) {
			zhNext = zhNow + 3000; AsciiString s, one;
			for (Int i = 0; i < MAX_SLOTS; ++i) if (m_frameData[i]) for (UnsignedInt f = zhFrame; f < zhFrame + 3; ++f) { one.format(" [%d/%u: %d von %d]", i, f, (Int)m_frameData[i]->getCommandCount(f), (Int)m_frameData[i]->getFrameCommandCount(f)); s.concat(one); }
			zhLog("steht, Router %d, ich %d, Rueckkehr %d, bediene %d:%s", (Int)m_packetRouterSlot, (Int)m_localSlot, (Int)m_rejoinState, m_rejoinServeSlot, s.str());
		}
	}
'''), ('				requestFrameDataResend(i, frame);\n', '				zhLog("Bild %u von %d hat zu viele Befehle, neu anfordern", frame, i);\n				requestFrameDataResend(i, frame);\n'),
 ('			forwardFramesToRejoiningPlayer(m_rejoinServeSlot, m_rejoinServeFrame);\n', '			zhLog("schicke Bilder nach %u an %d", m_rejoinServeFrame, m_rejoinServeSlot);\n			forwardFramesToRejoiningPlayer(m_rejoinServeSlot, m_rejoinServeFrame);\n'),
 ('	DEBUG_LOG(("ConnectionManager::finishRejoin - back', '	zhLog("Rueckkehr fertig, neuer Router %d", m_rejoinFromSlot);\n	DEBUG_LOG(("ConnectionManager::finishRejoin - back'))
