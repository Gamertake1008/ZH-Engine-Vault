# TEST-ONLY Pruefung des AOD-Knopfs im Einzelspieler-Menue. Nie committen.
#   python aod-menue-apply.py <repo>      Zuruecksetzen: git checkout auf W3DDisplay.cpp
#   ZH_AODMENUE=<Ordner> [ZH_AODKNOPF=ButtonSkirmish] [ZH_AODSTUFE=2..4] [ZH_AODLEISTE=1] [ZH_AODBAUTEN=Objekt,...] [ZH_AODZOOM=0.55] [ZH_AODFLAGGEN="NONE;UNPACKING"] [ZH_AODBILDER=30] [ZH_AODSCHNEE=1] [ZH_AODFEIND=Objekt] [ZH_AODJAGD=6: jeder Bau (Einheit) greift seinen ZH_AODFEIND an, alle 6 Bilder ein Foto, Kamera folgt dem ersten; nach 30 Fotos sterben die Jaeger, Schluss nach 40] [ZH_AODTUN="+Einheit;!Superwaffe;"] [ZH_AODKARTE="Maps\\X\\X.map" ZH_AODSEITEN="FactionAmerica,FactionGLA,..." ZH_AODLAGE="x,y,zoom;..." mit ZH_AODKNOPF=ButtonSkirmish: beliebige Karte, Platz 1 Mensch, Rest KI; Bilder der Stellen, Rang/Punkte/Geld aller Spieler] generalszh.exe -mute -win -xres 1600 -yres 900 -mod <Ordner>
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
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/ContainModule.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "Common/SpecialPower.h"
#include "Common/PlayerTemplate.h"
#include "GameClient/MapUtil.h"
#include <cstdlib>
void (*aodLogik)() = nullptr;	// laeuft in GameLogic::update: Bauten muessen im Spielablauf entstehen, sonst fehlen ihnen die Knochen der Waffen
static std::string aodBild; static FILE *aodText = nullptr;
// "Objekt,Objekt,...": je Bau drei Bilder (heil, beschaedigt, fast zerstoert); wer Soldaten fasst, bekommt vier
static void aodBauten()
{
	FILE *f = aodText;
	const char *bauten = getenv("ZH_AODBAUTEN"); static Int k = 0; ++k; static std::vector<ObjectID> beute;
	static std::vector<Object *> o; Player *ich = ThePlayerList->getLocalPlayer(); static Coord3D m;
	auto stelle = [&](const std::string &t, Real x, Real y) { const ThingTemplate *v = TheThingFactory->findTemplate(t.c_str()); fprintf(f, "%s %s\n", t.c_str(), v ? "da" : "FEHLT"); if (!v) return (Object *)nullptr; Object *n = TheThingFactory->newObject(v, ich->getDefaultTeam()); Coord3D q = m; q.x += x; q.y += y; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); n->setPosition(&q); if (n->isKindOf(KINDOF_STRUCTURE)) TheTerrainLogic->flattenTerrain(n); return n; };
	static std::vector<std::string> flaggen;	// ZH_AODFLAGGEN="NONE;UNPACKING;...": statt der Schaeden je Stufe diese Modellzustaende
	if (k == 1)
	{
		if (getenv("ZH_AODFLAGGEN")) { std::string l = getenv("ZH_AODFLAGGEN"); l += ";"; for (size_t i; (i = l.find(';')) != std::string::npos; l = l.substr(i + 1)) flaggen.push_back(l.substr(0, i)); }
		if (getenv("ZH_AODSCHNEE")) TheWritableGlobalData->m_weather = WEATHER_SNOWY;
		TheInGameUI->deselectAllDrawables(); for (Object *z = TheGameLogic->getFirstObject(); z; z = z->getNextObject()) if (z->getControllingPlayer() == ich && z->isKindOf(KINDOF_COMMANDCENTER)) m = *z->getPosition();
		std::string l = bauten; l += ","; for (size_t i; (i = l.find(',')) != std::string::npos; l = l.substr(i + 1)) if (Object *n = stelle(l.substr(0, i), -420.0f + 260.0f * (o.size() % 4), -260.0f - 220.0f * (o.size() / 4))) o.push_back(n);
		for (Object *n : o) if (n->getContain() && n->getContain()->isGarrisonable()) for (Int i = 0; i < 4; ++i) if (Object *r = stelle("AmericaInfantryRanger", 0, -150)) n->getContain()->addToContain(r);
		if (const char *feind = getenv("ZH_AODFEIND"))	// vor jeden Bau ein Gegner, damit er schiesst
			for (Int p = 0; p < ThePlayerList->getPlayerCount(); ++p) if (Player *er = ThePlayerList->getNthPlayer(p)) if (er->getRelationship(ich->getDefaultTeam()) == ENEMIES)
			{
				fprintf(f, "Feind: Spieler %d\n", p);
				for (Object *n : o) if (Object *z = TheThingFactory->newObject(TheThingFactory->findTemplate(feind), er->getDefaultTeam())) { Coord3D q = *n->getPosition(); q.x += 120; q.y -= 60; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); z->setPosition(&q); beute.push_back(z->getID()); }
				break;
			}
	}
	if (k == 5 && getenv("ZH_AODTUN"))	// je Bau der Reihe nach: +Einheit baut sie, !Kraft loest sie 260 daneben aus, leer = nichts
	{
		std::string l = getenv("ZH_AODTUN"); l += ";"; size_t nr = 0;
		for (size_t i; (i = l.find(';')) != std::string::npos; l = l.substr(i + 1), ++nr)
		{
			const std::string w = l.substr(0, i); if (w.empty() || nr >= o.size()) continue;
			if (w[0] == '+') { const ThingTemplate *v = TheThingFactory->findTemplate(w.c_str() + 1); ProductionUpdateInterface *pu = o[nr]->getProductionUpdateInterface(); fprintf(f, "baut %s: %d\n", w.c_str(), v && pu ? (int)pu->queueCreateUnit(v, pu->requestUniqueUnitID()) : -1); }
			if (w[0] == '!') { const SpecialPowerTemplate *v = TheSpecialPowerStore->findSpecialPowerTemplate(w.c_str() + 1); SpecialPowerModuleInterface *sp = v ? o[nr]->getSpecialPowerModule(v) : nullptr; fprintf(f, "Kraft %s: %d\n", w.c_str(), sp ? 1 : -1); if (sp) { sp->setReadyFrame(0); Coord3D q = *o[nr]->getPosition(); q.x += 60; q.y -= 260; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); o[nr]->doSpecialPowerAtLocation(v, &q, 0, 0, TRUE); } }
		}
	}
	if (const char *jagd = getenv("ZH_AODJAGD"))
	{
		static UnsignedInt letzter = 0; if (letzter == TheGameLogic->getFrame()) return; letzter = TheGameLogic->getFrame();
		static Int z = 0; static std::vector<ObjectID> ids; const Int je = atoi(jagd); ++z;
		if (z == 1) for (Object *n : o) ids.push_back(n->getID());
		if (z == 10) for (size_t i = 0; i < ids.size() && i < beute.size(); ++i) if (Object *n = TheGameLogic->findObjectByID(ids[i])) if (Object *b = TheGameLogic->findObjectByID(beute[i])) n->getAI()->aiAttackObject(b, 0x7fffffff, CMD_FROM_PLAYER);
		if (z == 30 * je) for (ObjectID d : ids) if (Object *n = TheGameLogic->findObjectByID(d)) n->kill();
		static Coord3D wo; if (Object *n = TheGameLogic->findObjectByID(ids[0])) wo = *n->getPosition();
		TheTacticalView->lookAt(&wo); TheTacticalView->setZoom(getenv("ZH_AODZOOM") ? (Real)atof(getenv("ZH_AODZOOM")) : 0.55f);
		if (z % je == 0) { char t[16]; sprintf(t, "8-%03d", z / je); aodBild = t; }
		if (z % 15 == 0) for (size_t i = 0; i < ids.size(); ++i) { Object *n = TheGameLogic->findObjectByID(ids[i]), *b = i < beute.size() ? TheGameLogic->findObjectByID(beute[i]) : nullptr; fprintf(f, "%d Jaeger %d Leben %.0f Beute %.0f\n", z, (int)i, n ? n->getBodyModule()->getHealth() : -1.0f, b ? b->getBodyModule()->getHealth() : -1.0f); }
		if (z > 41 * je) TheGameEngine->setQuitting(TRUE);
		return;
	}
	static const Int je = getenv("ZH_AODBILDER") ? atoi(getenv("ZH_AODBILDER")) : 30; const Int st = (k - 1) / je / (Int)o.size(), i = (k - 1) / je % (Int)o.size(), t = (k - 1) % je;
	if (st >= (flaggen.empty() ? 3 : (Int)flaggen.size())) { TheGameEngine->setQuitting(TRUE); return; }
	if (t == 0) { TheTacticalView->lookAt(o[i]->getPosition()); TheTacticalView->setZoom(getenv("ZH_AODZOOM") ? (Real)atof(getenv("ZH_AODZOOM")) : 0.55f); if (!flaggen.empty()) { auto setze = [&](const std::string &w, Bool an) { size_t a = 0; while (a < w.size()) { size_t e = w.find(' ', a); if (e == std::string::npos) e = w.size(); const Int b = ModelConditionFlags::getSingleBitFromName(w.substr(a, e - a).c_str()); if (b >= 0) { if (an) o[i]->setModelConditionState((ModelConditionFlagType)b); else o[i]->clearModelConditionState((ModelConditionFlagType)b); } else if (w != "NONE") fprintf(f, "Zustand fehlt: %s\n", w.c_str()); a = e + 1; } }; if (st) setze(flaggen[st - 1], FALSE); setze(flaggen[st], TRUE); if (flaggen[st].find("PARTIALLY") != std::string::npos) { o[i]->setStatus(MAKE_OBJECT_STATUS_MASK(OBJECT_STATUS_UNDER_CONSTRUCTION)); o[i]->setConstructionPercent(55.0f); } else if (st) { o[i]->clearStatus(MAKE_OBJECT_STATUS_MASK(OBJECT_STATUS_UNDER_CONSTRUCTION)); o[i]->setConstructionPercent(-1.0f); } }
		else if (st) { DamageInfo d; d.in.m_damageType = DAMAGE_UNRESISTABLE; d.in.m_deathType = DEATH_NORMAL; d.in.m_sourceID = INVALID_ID; d.in.m_amount = o[i]->getBodyModule()->getHealth() - o[i]->getBodyModule()->getMaxHealth() * (st > 1 ? 0.06f : 0.45f); o[i]->attemptDamage(&d); } }
	if (t == je - 2) aodBild = "8-" + std::string(1, (char)('a' + i)) + std::to_string(st);
}
static void aodFoto()
{
	static const char *dir = getenv("ZH_AODMENUE"); if (!dir) return;
	static const std::string knopf = getenv("ZH_AODKNOPF") ? getenv("ZH_AODKNOPF") : "ButtonAod";
	static Int n = 0; static DWORD zuletzt = 0; if (timeGetTime() - zuletzt < 16) return; zuletzt = timeGetTime(); ++n;
	static FILE *f = nullptr; if (!f) { f = fopen((std::string(dir) + "\\menue.txt").c_str(), "w"); setvbuf(f, nullptr, _IONBF, 0); aodText = f; }
	auto bild = [&](const char *name) { SortingRendererClass::Flush(); W3D_SaveBackBufferBMP((std::string(dir) + "\\" + name + ".bmp").c_str()); fprintf(f, "Bild %s bei %d\n", name, n); };
	auto fen = [&](const std::string &name) { return TheWindowManager->winGetWindowFromId(nullptr, TheNameKeyGenerator->nameToKey(name.c_str())); };
	auto klick = [&](const std::string &wnd, const std::string &eltern, const std::string &k) { GameWindow *w = fen(wnd + ":" + k); fprintf(f, "Klick %s %s\n", k.c_str(), !w ? "FEHLT" : w->winIsHidden() ? "versteckt" : "da"); if (w) TheWindowManager->winSendSystemMsg(fen(wnd + ":" + eltern), GBM_SELECTED, (WindowMsgData)w, TheNameKeyGenerator->nameToKey((wnd + ":" + k).c_str())); };
	auto stand = [&](const char *wann) { fprintf(f, "%s: %s\n", wann, TheSkirmishGameInfo ? GameInfoToAsciiString(TheSkirmishGameInfo).str() : "-"); };
	if (TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())
	{
		static Int k = 0; if (TheGameLogic->getFrame() < 60) return;
		if (getenv("ZH_AODBAUTEN")) { if (!aodBild.empty()) { bild(aodBild.c_str()); aodBild.clear(); } aodLogik = aodBauten; return; }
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
		if (getenv("ZH_AODLAGE"))
		{
			static UnsignedInt letzter = 0; if (letzter == TheGameLogic->getFrame()) return; letzter = TheGameLogic->getFrame(); ++k;
			static std::vector<std::string> lagen; if (k == 1) { std::string l = getenv("ZH_AODLAGE"); l += ";"; for (size_t i; (i = l.find(';')) != std::string::npos; l = l.substr(i + 1)) lagen.push_back(l.substr(0, i)); }
			const Int i = (k - 1) / 40, t = (k - 1) % 40;
			if (t == 0) for (Int p = 0; p < ThePlayerList->getPlayerCount(); ++p) { Player *z = ThePlayerList->getNthPlayer(p); if (z->isPlayableSide()) fprintf(f, "Bild %u %s: Rang %d Punkte %d Geld %u\n", letzter, z->getSide().str(), z->getRankLevel(), z->getSciencePurchasePoints(), z->getMoney()->countMoney()); }
			if (i >= (Int)lagen.size()) { TheGameEngine->setQuitting(TRUE); return; }
			if (t == 0) { Coord3D q; float x, y, zo; sscanf(lagen[i].c_str(), "%f,%f,%f", &x, &y, &zo); q.x = x; q.y = y; q.z = 0; TheTacticalView->lookAt(&q); TheTacticalView->setZoom(zo); }
			if (t == 38) bild(("9-" + std::to_string(i)).c_str());
			return;
		}
		if (++k == 60) { bild("4-spiel"); stand("Spiel"); TheGameEngine->setQuitting(TRUE); }
		return;
	}
	if (n == 300) { bild("0-haupt"); klick("MainMenu.wnd", "MainMenuParent", "ButtonSinglePlayer"); }
	if (n == 420) { bild("1-einzel"); klick("MainMenu.wnd", "MainMenuParent", knopf); }
	if (n == 620 && getenv("ZH_AODKARTE"))
	{
		AsciiString karte = getenv("ZH_AODKARTE"); const MapMetaData *md = TheMapCache->findMap(karte); fprintf(f, "Karte %s: %s\n", karte.str(), md ? "da" : "FEHLT");
		if (md) { TheSkirmishGameInfo->setMap(karte); TheSkirmishGameInfo->setMapCRC(md->m_CRC); TheSkirmishGameInfo->setMapSize(md->m_filesize); }
		std::string l = getenv("ZH_AODSEITEN") ? getenv("ZH_AODSEITEN") : "FactionAmerica"; l += ","; Int nr = 0;
		for (size_t i; (i = l.find(',')) != std::string::npos; l = l.substr(i + 1), ++nr) { GameSlot *sl = TheSkirmishGameInfo->getSlot(nr); if (nr) sl->setState(SLOT_EASY_AI, UnicodeString(L"KI")); for (Int j = 0; j < ThePlayerTemplateStore->getPlayerTemplateCount(); ++j) if (KEYNAME(ThePlayerTemplateStore->getNthPlayerTemplate(j)->getNameKey()) == l.substr(0, i).c_str()) sl->setPlayerTemplate(j); sl->setColor(nr); sl->setStartPos(nr); sl->setTeamNumber(-1); }
		for (; nr < MAX_SLOTS; ++nr) TheSkirmishGameInfo->getSlot(nr)->setState(SLOT_CLOSED);
	}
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
q = sys.argv[1] + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
s = open(q, 'rb').read().decode('latin-1'); crlf = '\r\n' in s; s = s.replace('\r\n', '\n')
ed('void GameLogic::update()\n{\n', 'extern void (*aodLogik)(); // TEST-ONLY\nvoid GameLogic::update()\n{\n')
ed('	// update (execute) scripts\n', '	if (aodLogik) aodLogik(); // TEST-ONLY\n	// update (execute) scripts\n')
open(q, 'wb').write((s.replace('\n', '\r\n') if crlf else s).encode('latin-1'))
