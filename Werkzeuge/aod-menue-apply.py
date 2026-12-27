# TEST-ONLY Pruefung des AOD-Knopfs im Einzelspieler-Menue. Nie committen.
#   python aod-menue-apply.py <repo>      Zuruecksetzen: git checkout auf W3DDisplay.cpp
#   ZH_AODMENUE=<Ordner> [ZH_AODKNOPF=ButtonSkirmish] [ZH_AODSTUFE=2..4] [ZH_AODLEISTE=1] [ZH_AODBAUTEN=Objekt,...] [ZH_AODZOOM=0.55] generalszh.exe -mute -win -xres 1600 -yres 900 -mod <Ordner>
#   Klickt Einzelspieler -> AOD -> Start, macht Bilder und schreibt menue.txt. Schreibt Skirmish_AOD.ini wie ein Spieler: danach loeschen.
import sys
p = sys.argv[1] + '/Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp'
s = open(p, 'rb').read().decode('latin-1'); crlf = '\r\n' in s; s = s.replace('\r\n', '\n')
def ed(a, b):
    global s
    assert s.count(a) == 1, (a[:60], s.count(a)); s = s.replace(a, b)
ed('				// -captureFrames: save the finished picture (sorted geometry included) before it is shown.\n', '				aodFoto(); // TEST-ONLY\n				// -captureFrames: save the finished picture (sorted geometry included) before it is shown.\n')
ed('void W3DDisplay::draw()\n{\n', r'''// TEST-ONLY AOD-Menue
#include "GameClient/Shell.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/GadgetComboBox.h"
#include "Common/NameKeyGenerator.h"
#include "GameNetwork/GameInfo.h"
#include "Common/Player.h"
#include "Common/PlayerList.h"
#include "Common/ThingFactory.h"
#include "GameClient/InGameUI.h"
#include "GameLogic/Damage.h"
#include "GameLogic/Object.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/ContainModule.h"
#include <cstdlib>
static void aodFoto()
{
	static const char *dir = getenv("ZH_AODMENUE"); if (!dir) return;
	static const std::string knopf = getenv("ZH_AODKNOPF") ? getenv("ZH_AODKNOPF") : "ButtonAod";
	static Int n = 0; static DWORD zuletzt = 0; if (timeGetTime() - zuletzt < 16) return; zuletzt = timeGetTime(); ++n;
	static FILE *f = nullptr; if (!f) { f = fopen((std::string(dir) + "\\menue.txt").c_str(), "w"); setvbuf(f, nullptr, _IONBF, 0); }
	auto bild = [&](const char *name) { SortingRendererClass::Flush(); W3D_SaveBackBufferBMP((std::string(dir) + "\\" + name + ".bmp").c_str()); fprintf(f, "Bild %s bei %d\n", name, n); };
	auto fen = [&](const std::string &name) { return TheWindowManager->winGetWindowFromId(nullptr, TheNameKeyGenerator->nameToKey(name.c_str())); };
	auto klick = [&](const std::string &wnd, const std::string &eltern, const std::string &k) { GameWindow *w = fen(wnd + ":" + k); fprintf(f, "Klick %s %s\n", k.c_str(), !w ? "FEHLT" : w->winIsHidden() ? "versteckt" : "da"); if (w) TheWindowManager->winSendSystemMsg(fen(wnd + ":" + eltern), GBM_SELECTED, (WindowMsgData)w, TheNameKeyGenerator->nameToKey((wnd + ":" + k).c_str())); };
	auto stand = [&](const char *wann) { fprintf(f, "%s: %s\n", wann, TheSkirmishGameInfo ? GameInfoToAsciiString(TheSkirmishGameInfo).str() : "-"); };
	if (TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())
	{
		static Int k = 0; if (TheGameLogic->getFrame() < 60) return;
		if (const char *bauten = getenv("ZH_AODBAUTEN"))		// "Objekt,Objekt,...": je Bau drei Bilder (heil, beschaedigt, fast zerstoert); wer Soldaten fasst, bekommt vier
		{
			static UnsignedInt letzter = 0; if (letzter == TheGameLogic->getFrame()) return; letzter = TheGameLogic->getFrame(); ++k;
			static std::vector<Object *> o; Player *ich = ThePlayerList->getLocalPlayer(); static Coord3D m;
			auto stelle = [&](const std::string &t, Real x, Real y) { const ThingTemplate *v = TheThingFactory->findTemplate(t.c_str()); fprintf(f, "%s %s\n", t.c_str(), v ? "da" : "FEHLT"); if (!v) return (Object *)nullptr; Object *n = TheThingFactory->newObject(v, ich->getDefaultTeam()); Coord3D q = m; q.x += x; q.y += y; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); n->setPosition(&q); return n; };
			if (k == 1)
			{
				TheInGameUI->deselectAllDrawables(); for (Object *z = TheGameLogic->getFirstObject(); z; z = z->getNextObject()) if (z->getControllingPlayer() == ich && z->isKindOf(KINDOF_COMMANDCENTER)) m = *z->getPosition();
				std::string l = bauten; l += ","; for (size_t i; (i = l.find(',')) != std::string::npos; l = l.substr(i + 1)) if (Object *n = stelle(l.substr(0, i), -420.0f + 260.0f * (o.size() % 4), -260.0f - 220.0f * (o.size() / 4))) o.push_back(n);
				for (Object *n : o) if (n->getContain() && n->getContain()->isGarrisonable()) for (Int i = 0; i < 4; ++i) if (Object *r = stelle("AmericaInfantryRanger", 0, -150)) n->getContain()->addToContain(r);
			}
			const Int st = (k - 1) / 30 / (Int)o.size(), i = (k - 1) / 30 % (Int)o.size(), t = (k - 1) % 30;
			if (st > 2) { TheGameEngine->setQuitting(TRUE); return; }
			if (t == 0) { TheTacticalView->lookAt(o[i]->getPosition()); TheTacticalView->setZoom(getenv("ZH_AODZOOM") ? (Real)atof(getenv("ZH_AODZOOM")) : 0.55f); if (st) { DamageInfo d; d.in.m_damageType = DAMAGE_UNRESISTABLE; d.in.m_deathType = DEATH_NORMAL; d.in.m_sourceID = INVALID_ID; d.in.m_amount = o[i]->getBodyModule()->getHealth() - o[i]->getBodyModule()->getMaxHealth() * (st > 1 ? 0.06f : 0.45f); o[i]->attemptDamage(&d); } }
			if (t == 28) bild(("8-" + std::string(1, (char)('a' + i)) + std::to_string(st)).c_str());
			return;
		}
		if (getenv("ZH_AODLEISTE"))		// Leisten des Superwaffengenerals und die Schadensstufen seiner Bauten
		{
			static const char *const was[] = { "JudgementSupWFabrik", "JudgementSupWStellungsDozer", "JudgementSupWBunker", "JudgementSupWAtlas", "JudgementSupWTomahawk", "JudgementSupWLongrange", "SupW_AmericaVehicleDozer" };
			static UnsignedInt letzter = 0; if (letzter == TheGameLogic->getFrame()) return; letzter = TheGameLogic->getFrame();
			static std::vector<Object *> o; Player *ich = ThePlayerList->getLocalPlayer(); ++k;
			if (k == 1)
			{
				Coord3D m; for (Object *z = TheGameLogic->getFirstObject(); z; z = z->getNextObject()) if (z->getControllingPlayer() == ich && z->isKindOf(KINDOF_COMMANDCENTER)) m = *z->getPosition();
				for (Int i = 0; i < 7; ++i) { Object *n = TheThingFactory->newObject(TheThingFactory->findTemplate(was[i]), ich->getDefaultTeam()); Coord3D q = m; q.x += -190.0f + 125.0f * (i % 4); q.y += i < 4 ? -190.0f : -330.0f; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); n->setPosition(&q); o.push_back(n); }
				m.y -= 250; TheTacticalView->lookAt(&m);
			}
			if (k % 40 == 20 && k / 40 < 7) { TheInGameUI->deselectAllDrawables(); TheInGameUI->selectDrawable(o[k / 40]->getDrawable()); }
			if (k % 40 == 39 && k / 40 < 7) bild((std::string("5-leiste") + std::to_string(k / 40)).c_str());
			for (Int st = 0; st < 2; ++st)
			{
				if (k == 290 + st * 60) for (size_t i = 0; i < o.size(); ++i) { TheInGameUI->deselectAllDrawables(); DamageInfo d; d.in.m_damageType = DAMAGE_UNRESISTABLE; d.in.m_deathType = DEATH_NORMAL; d.in.m_sourceID = INVALID_ID; d.in.m_amount = o[i]->getBodyModule()->getHealth() - o[i]->getBodyModule()->getMaxHealth() * (st ? 0.06f : 0.45f); o[i]->attemptDamage(&d); }
				if (k == 330 + st * 60) bild(st ? "7-zerstoert" : "6-beschaedigt");
			}
			if (k == 400) TheGameEngine->setQuitting(TRUE);
			return;
		}
		if (++k == 60) { bild("4-spiel"); stand("Spiel"); TheGameEngine->setQuitting(TRUE); }
		return;
	}
	if (n == 300) { bild("0-haupt"); klick("MainMenu.wnd", "MainMenuParent", "ButtonSinglePlayer"); }
	if (n == 420) { bild("1-einzel"); klick("MainMenu.wnd", "MainMenuParent", knopf); }
	if (n == 620) { stand("Seite"); if (getenv("ZH_AODSTUFE")) GadgetComboBoxSetSelectedPos(fen("SkirmishGameOptionsMenu.wnd:ComboBoxPlayer1"), atoi(getenv("ZH_AODSTUFE")), TRUE); }
	if (n == 660) { bild("2-seite"); stand("Start"); klick("SkirmishGameOptionsMenu.wnd", "SkirmishGameOptionsMenuParent", getenv("ZH_AODZURUECK") ? "ButtonBack" : "ButtonStart"); }
	if (n == 900 && getenv("ZH_AODZURUECK")) { bild("3-zurueck"); TheGameEngine->setQuitting(TRUE); }
	if (n > 4000) { fprintf(f, "ABBRUCH\n"); TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void W3DDisplay::draw()
{
''')
open(p, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('latin-1'))
print('ok')
