# TEST-ONLY Bildrate mit vielen gleichen Einheiten im Bild (General Mercer, 2026-12-24). Nie committen.
#   python modell-szene-apply.py <repo>; python menge-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source Core/GameEngineDevice
# Start: ZH_FAHR_KARTE=<Karte> ZH_MENGE=<Objekt>:<Zahl> ZH_MENGE_AUS=<Datei> generalszh.exe -mute -win -noFPSLimit -quickstart (ohne ZH_MODELLE)
# Schreibt das Mittel von Bild 300 bis 600 und beendet sich.
import os, sys
os.chdir(sys.argv[1])
p='GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'; s=open(p,encoding='latin-1',newline='').read(); nl='\r\n' if '\r\n' in s else '\n'; s=s.replace('\r\n','\n')
a='void GameLogic::update()\n{\n'; assert s.count(a)==1
s=s.replace(a,r'''#include "GameClient/Display.h"
#include "Common/ThingFactory.h"
static void zhMenge()
{
	const char *m = getenv("ZH_MENGE"); if (!m || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return; const UnsignedInt b = TheGameLogic->getFrame(); static Player *p = nullptr; static Coord3D c; static std::vector<ObjectID> v; static Real sum = 0, kl = 1e9f; static Int n = 0;
	if (b == 40) { for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (!p && q->getDefaultTeam() && q->getSide().startsWith("America")) p = q; } c = *TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))->getLocation(); c.x += 60;
		std::string t(m); const Int z = atoi(t.substr(t.find(':') + 1).c_str()); t = t.substr(0, t.find(':')); const ThingTemplate *tt = TheThingFactory->findTemplate(t.c_str()); const Real d = tt->isKindOf(KINDOF_INFANTRY) ? 14.f : 30.f; const Int br = tt->isKindOf(KINDOF_INFANTRY) ? 20 : 10;
		for (Int i = 0; i < z; ++i) { Object *o = TheThingFactory->newObject(tt, p->getDefaultTeam()); Coord3D x = c; x.x += d * (i % br - br / 2); x.y += d * (i / br - z / br / 2); x.z = TheTerrainLogic->getGroundHeight(x.x, x.y); o->setPosition(&x); o->setOrientation(1.f); v.push_back(o->getID()); } }
	if (b > 40 && TheTacticalView) { TheTacticalView->setZoom(1.0f); TheTacticalView->lookAt(&c); }
	if (b > 300 && b <= 600) { const Real f = TheDisplay->getAverageFPS(); sum += f; ++n; if (f < kl) kl = f; }
	if (b == 600) { FILE *f = fopen(getenv("ZH_MENGE_AUS"), "a"); fprintf(f, "%s Bilder je Sekunde %.0f, kleinster Wert %.0f, Zeit %.2f ms\n", m, sum / n, kl, 1000 * n / sum); fclose(f); TheGameEngine->setQuitting(TRUE); }
}
'''+a+'	zhMenge();\n'); open(p,'w',encoding='latin-1',newline='').write(s.replace('\n',nl))
