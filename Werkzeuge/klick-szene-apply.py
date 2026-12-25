"""TEST-ONLY: Klickprobe. Computer gegen Computer MIT Bild, dazu klickt und wählt ein Zufallsspieler wild durch Leiste und Karte. Nie committen.
  python klick-szene-apply.py <repo>      Zurücksetzen wie ki-szene-apply.py (GameLogic.cpp, GameEngine.cpp)
  Umgebung wie ki-szene-apply.py, dazu ZH_KLICK=<Platz des Computergegners, dessen Leiste gezeigt wird, ab 1> ZH_KLICKLOG=<Datei>; starten mit -win -noFPSLimit -mute statt -headless.
Echte Mausnachrichten (Schaltflächen, Karte, eigene Anzeigen), Mehrfachauswahl, Gruppen 0-9, Umschalt. Ausgespart: die Knöpfe links in der Leiste (Menü hält das Spiel an).
Alle 2 Sekunden kommt eine zufällige Einheit oder ein Gebäude der Seite dazu, alle 30 Sekunden 3 Forschungspunkte.
Das Protokoll nennt jede Aktion; bei einem Absturz steht die letzte am Ende."""
import subprocess
import sys

repo = sys.argv[1]
subprocess.run([sys.executable, __file__.replace('klick-szene-apply', 'ki-szene-apply'), repo], check=True)
p = repo + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
s = open(p, 'rb').read().decode('latin-1')
nl = '\r\n' if '\r\n' in s else '\n'
s = s.replace('\r\n', '\n')
K = r'''#include "GameClient/Display.h"
#include "GameClient/InGameUI.h"
#include "GameClient/Drawable.h"
#include "GameClient/KeyDefs.h"
#include "GameLogic/Module/CreateModule.h"
#include "GameLogic/ExperienceTracker.h"
#include "GameClient/View.h"
#include "Common/GameUtility.h"
static void zhKlick() // TEST-ONLY
{
	static const char *platz = getenv("ZH_KLICK"); if (!platz || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return; const UnsignedInt b = TheGameLogic->getFrame();
	static FILE *f = fopen(getenv("ZH_KLICKLOG"), "w"); static UnsignedInt z = 77 + 7919 * atoi(getenv("ZH_KI_SAAT") ? getenv("ZH_KI_SAAT") : "1"); static Player *ich = nullptr;
	auto zu = [&](Int n) { z = z * 1664525u + 1013904223u; return (Int)((z >> 8) % (UnsignedInt)n); };
	if (b == 5) { Int n = 0; for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (q->getPlayerType() == PLAYER_COMPUTER && !q->getSide().isEmpty() && q->getSide() != "Civilian" && ++n == atoi(platz)) ich = q; } fprintf(f, "Spieler %d\n", ich ? ich->getPlayerIndex() : -1); if (ich) rts::changeLocalPlayer(ich); }
	if (!ich || b < 30 || b % 3) return;
	if (b % 60 == 0) // laufend Nachschub: alles, was die Seite bauen kann
	{
		static std::vector<const ThingTemplate *> v[2]; if (v[0].empty()) for (const ThingTemplate *t = TheThingFactory->firstTemplate(); t; t = t->friend_getNextTemplate()) if (t->getDefaultOwningSide() == ich->getSide() && t->getButtonImage() && !t->isKindOf(KINDOF_PROJECTILE) && (t->isKindOf(KINDOF_STRUCTURE) || t->isKindOf(KINDOF_VEHICLE) || t->isKindOf(KINDOF_INFANTRY) || t->isKindOf(KINDOF_AIRCRAFT))) v[t->isKindOf(KINDOF_STRUCTURE)].push_back(t);
		if (b == 60) fprintf(f, "%d Einheiten, %d Gebaeude moeglich\n", (Int)v[0].size(), (Int)v[1].size());
		Int zahl[2] = { 0, 0 }; static Coord3D m; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == ich && !o->isEffectivelyDead()) { ++zahl[o->isKindOf(KINDOF_STRUCTURE)]; if (b == 60 && o->isKindOf(KINDOF_COMMANDCENTER)) m = *o->getPosition(); }
		const Int k = zu(4) == 0; if (!v[k].empty() && zahl[k] < (k ? 30 : 90)) { const ThingTemplate *t = v[k][zu((Int)v[k].size())]; Coord3D c = m; c.x += zu(1200) - 600; c.y += zu(1200) - 600; Region3D r; TheTerrainLogic->getExtent(&r); c.x = max(r.lo.x + 60.0f, min(r.hi.x - 60.0f, c.x)); c.y = max(r.lo.y + 60.0f, min(r.hi.y - 60.0f, c.y)); c.z = TheTerrainLogic->getGroundHeight(c.x, c.y); fprintf(f, "%u neu %s\n", b, t->getName().str()); fflush(f);
			Object *o = TheThingFactory->newObject(t, ich->getDefaultTeam()); if (o) { o->setPosition(&c); if (k) { for (BehaviorModule **q = o->getBehaviorModules(); *q; ++q) if (CreateModuleInterface *cr = (*q)->getCreate()) cr->onBuildComplete(); } else if (zu(4) == 0) o->getExperienceTracker()->setMinVeterancyLevel((VeterancyLevel)zu(4)); } }
		if (b % 900 == 0) ich->addSciencePurchasePoints(3);
	}
	const Int B = TheDisplay->getWidth(), H = TheDisplay->getHeight();
	auto maus = [&](GameMessage::Type t, Int x, Int y, Int mod) { GameMessage *m = TheMessageStream->appendMessage(t); ICoord2D p; p.x = x; p.y = y; m->appendPixelArgument(p); m->appendIntegerArgument(mod); m->appendIntegerArgument(b * 33); };
	const Int was = zu(20); Int x = zu(B), y = zu(H); const char *n = "?";
	if (was < 7) { n = "Leiste"; x = B * 28 / 100 + zu(B * 72 / 100); y = H * 80 / 100 + zu(H * 20 / 100); }
	else if (was < 9) { n = "oben"; x = B * 30 / 100 + zu(B * 40 / 100); y = zu(H * 6 / 100); }
	else if (was < 11) { n = "links"; x = zu(B * 5 / 100); y = zu(H * 70 / 100); }
	else if (was < 13) { n = "rechts"; x = B - 1 - zu(B * 6 / 100); y = H * 30 / 100 + zu(H * 45 / 100); }
	else if (was < 15) { n = "Karte"; y = zu(H * 65 / 100); }
	else if (was < 17)
	{
		std::vector<Object *> alle; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == ich && !o->isEffectivelyDead() && o->isSelectable() && o->getDrawable()) alle.push_back(o);
		if (alle.empty()) return; const Bool bau = zu(3) == 0; Int zahl = bau ? 1 : 1 + zu(40), da = 0; TheInGameUI->deselectAllDrawables(); GameMessage *m = nullptr;
		for (Int i = 0; i < zahl; ++i) { Object *o = alle[zu((Int)alle.size())]; if (o->isKindOf(KINDOF_STRUCTURE) != bau && zu(10) || o->getDrawable()->isSelected()) continue; if (!m) { m = TheMessageStream->appendMessage(GameMessage::MSG_CREATE_SELECTED_GROUP); m->appendBooleanArgument(TRUE); } m->appendObjectIDArgument(o->getID()); TheInGameUI->selectDrawable(o->getDrawable()); if (!da++ && zu(2)) TheTacticalView->lookAt(o->getPosition()); }
		fprintf(f, "%u waehlt %d von %d\n", b, da, (Int)alle.size()); fflush(f); return;
	}
	else if (was < 19) { const Int g = zu(10), neu = zu(2); TheMessageStream->appendMessage((GameMessage::Type)((neu ? GameMessage::MSG_META_CREATE_TEAM0 : GameMessage::MSG_META_SELECT_TEAM0) + g)); fprintf(f, "%u Gruppe %d %s\n", b, g, neu ? "anlegen" : "rufen"); fflush(f); return; }
	else { n = "Rechtsklick"; y = zu(H * 65 / 100); maus(GameMessage::MSG_RAW_MOUSE_POSITION, x, y, 0); maus(GameMessage::MSG_RAW_MOUSE_RIGHT_BUTTON_DOWN, x, y, 0); maus(GameMessage::MSG_RAW_MOUSE_RIGHT_BUTTON_UP, x, y, 0); fprintf(f, "%u %s %d,%d\n", b, n, x, y); fflush(f); return; }
	const Int mod = zu(5) ? 0 : KEY_STATE_LSHIFT; fprintf(f, "%u %s %d,%d%s\n", b, n, x, y, mod ? " Umschalt" : ""); fflush(f);
	maus(GameMessage::MSG_RAW_MOUSE_POSITION, x, y, mod); maus(GameMessage::MSG_RAW_MOUSE_LEFT_BUTTON_DOWN, x, y, mod); maus(GameMessage::MSG_RAW_MOUSE_LEFT_BUTTON_UP, x, y, mod);
}
'''
for a, b in (('static void zhAuswert() // TEST-ONLY\n', K + 'static void zhAuswert() // TEST-ONLY\n'), ('	zhAuswert(); zhArena(); // TEST-ONLY\n', '	zhKlick(); zhAuswert(); zhArena(); // TEST-ONLY\n')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
print('Klickprobe drin')
