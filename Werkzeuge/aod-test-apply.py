"""TEST-ONLY: misst die Stärke der AOD-Wellen. Nie committen. Ruft ki-szene-apply.py auf, danach gilt dessen Anleitung.
  python aod-test-apply.py <repo>      Zurücksetzen: git checkout auf GameLogic.cpp, AodWaves.cpp und GameEngine.cpp (vorher eigene Änderungen committen!)
  Zusätzlich zu ZH_KI, ZH_KI_KARTE usw. (erster Computergegner = Angreifer, zweiter = Verteidiger):
  ZH_AOD_AUS=<Datei>    je Welle eine Zeile: Bild, Welle, Gegner, weitester Gegner in % des Weges, Wert der Türme; am Ende VERLOREN oder GEWONNEN
  ZH_AOD_GELD=<$/min>   der Verteidiger bekommt für dieses Geld Türme an den Wegrand gestellt und sonst nichts; 0 = niemand wehrt sich
  ZH_AOD_START=<$>      Geld für Türme beim Start. Sind alle Plätze am Weg voll, zählt weiteres Geld als stärkere Türme (die Gegner haben entsprechend weniger Trefferpunkte)
  ZH_AOD_BLEIB=1        nach Sieg oder Niederlage nicht beenden (für Bilder)
  ZH_AOD_FLIEGER=<n>    n Comanches des Verteidigers schweben am Weg: schießt die Flugabwehr, bleiben die Gebäude heil?
  ZH_AOD_KAMERA=1       die Kamera folgt dem Boss
  ZH_AOD_WELLE=<n>      die erste Welle ist Nummer n (späte Wellen ansehen, ohne alles davor zu spielen)"""
import subprocess
import sys

repo = sys.argv[1]
subprocess.run([sys.executable, __file__.replace('aod-test-apply', 'ki-szene-apply'), repo], check=True)
p = repo + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
s = open(p, 'rb').read().decode('latin-1').replace('\r\n', '\n')
AOD = r'''Real zhAodTp = 1.0f; // TEST-ONLY
static void zhAod() // TEST-ONLY
{
	static const char *aus = getenv("ZH_AOD_AUS"); if (!aus || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame() || !TheAodWaves->isActive()) return;
	static FILE *f = fopen(aus, "w"); static std::vector<Coord3D> weg, platz; static size_t naechster = 0; static Real geld = getenv("ZH_AOD_START") ? (Real)atof(getenv("ZH_AOD_START")) : 0; static const Real rate = getenv("ZH_AOD_GELD") ? (Real)atof(getenv("ZH_AOD_GELD")) : 0;
	static Player *v = nullptr; static Int welle = 0, wert = 0, turm = 0; static Real weit = 0; const UnsignedInt b = TheGameLogic->getFrame();
	if (weg.empty())
	{
		for (const Waypoint *w = TheTerrainLogic->getWaypointByName("AOD_Weg_01"); w; w = w->getLink(0)) weg.push_back(*w->getLocation());
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (q->getPlayerType() == PLAYER_COMPUTER && !q->getSide().isEmpty() && q->getSide() != "Civilian" && !TheAodWaves->isAttacker(q)) v = q; }
		// Plaetze: beide Seiten, oben auf der Kante, vom hinteren Drittel des Weges nach vorn
		for (Int runde = 0; runde < 4; ++runde) for (size_t i = weg.size() - 2; i > 1; --i) for (Int seite = -1; seite <= 1; seite += 2)
		{
			const Real dx = weg[i + 1].x - weg[i - 1].x, dy = weg[i + 1].y - weg[i - 1].y, l = (Real)hypot(dx, dy); Coord3D c;
			for (Real a = 150.0f; a < 320.0f; a += 10.0f)
			{
				c.x = weg[i].x - dy / l * a * seite; c.y = weg[i].y + dx / l * a * seite; c.z = TheTerrainLogic->getGroundHeight(c.x, c.y);
				if (c.z < weg[i].z + 20.0f || c.z > weg[i].z + 70.0f || TheTerrainLogic->isCliffCell(c.x, c.y) || TheTerrainLogic->isUnderwater(c.x, c.y)) continue;
				Bool frei = TRUE; for (const Coord3D& q : platz) if (hypot(q.x - c.x, q.y - c.y) < 45.0f) frei = FALSE; if (frei) { platz.push_back(c); break; }
			}
		}
		fprintf(f, "Plaetze %d, EMP-Turm baubar %d, Patriot baubar %d\n", (int)platz.size(), (int)TheThingFactory->findTemplate("SupW_AmericaPatriotBattery")->getBuildable(), (int)TheThingFactory->findTemplate("AmericaPatriotBattery")->getBuildable());
	}
	if (v) v->getMoney()->withdraw(v->getMoney()->countMoney());
	// ohne Geld verkaufen seine Skripte die Basis: abschalten
	if (v && b < 5) if (ScriptList *l = TheSidesList->getSideInfo(v->getPlayerIndex())->getScriptList()) { for (Script *x = l->getScript(); x; x = x->getNext()) x->setActive(FALSE); for (ScriptGroup *g = l->getScriptGroup(); g; g = g->getNext()) g->setActive(FALSE); }
	static bool strom = false; if (v && b >= 30 && !strom) { strom = true; v->getEnergy()->adjustPower(100000, TRUE); }
	geld += rate / 1800.0f; if (!platz.empty() && turm >= (Int)platz.size()) { static const Real voll = (Real)wert; wert += (Int)geld; geld -= (Int)geld; zhAodTp = voll / wert; }
	static const char *tuerme[] = { "AmericaPatriotBattery", "ChinaGattlingCannon", "AmericaPatriotBattery", "GLAStingerSite" };
	while (v && b > 60 && turm < (Int)platz.size())
	{
		const ThingTemplate *t = TheThingFactory->findTemplate(tuerme[turm % 4]); const Int preis = t->calcCostToBuild(v); if (geld < preis) break;
		geld -= preis; wert += preis; ++turm; Object *o = TheThingFactory->newObject(t, v->getDefaultTeam()); o->setPosition(&platz[naechster]); naechster = (naechster + 7) % platz.size(); if (turm % platz.size() == 0) ++naechster;
		for (BehaviorModule **m = o->getBehaviorModules(); *m; ++m) if (CreateModuleInterface *c = (*m)->getCreate()) c->onBuildComplete();
	}
	if (getenv("ZH_AOD_KAMERA") && TheTacticalView) if (const Object *boss = TheAodWaves->getBoss()) TheTacticalView->lookAt(boss->getPosition());
	static const Int flieger = getenv("ZH_AOD_FLIEGER") ? atoi(getenv("ZH_AOD_FLIEGER")) : 0;
	if (v && flieger && b == 420) for (Int i = 0; i < flieger; ++i) { Object *o = TheThingFactory->newObject(TheThingFactory->findTemplate("AmericaVehicleComanche"), v->getDefaultTeam()); Coord3D c = weg[4 + i % 4]; c.x += 120.0f; c.y -= 60.0f + 30.0f * (i / 4); c.z += 60.0f; o->setPosition(&c); }
	if (v && flieger && b >= 420 && b % 150 == 0)
	{
		Int n = 0, t = 0; Real hp = 0, thp = 0, tmax = 0;
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == v && !o->isEffectivelyDead()) { if (o->isKindOf(KINDOF_AIRCRAFT)) { ++n; hp += o->getBodyModule()->getHealth(); } else if (o->isKindOf(KINDOF_STRUCTURE)) { ++t; thp += o->getBodyModule()->getHealth(); tmax += o->getBodyModule()->getMaxHealth(); } }
		fprintf(f, "%u Flieger %d mit %.0f, Gebaeude %d mit %.0f/%.0f\n", b, n, hp, t, thp, tmax); fflush(f);
	}
	if (b % 30 == 0) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (TheAodWaves->isAttacker(o->getControllingPlayer()) && !o->isEffectivelyDead())
	{
		size_t n = 0; Real d = 1e9f; for (size_t i = 0; i < weg.size(); ++i) { const Real e = (Real)hypot(weg[i].x - o->getPosition()->x, weg[i].y - o->getPosition()->y); if (e < d) { d = e; n = i; } } weit = max(weit, 100.0f * n / (weg.size() - 1));
		if (b % 150 == 0 && getenv("ZH_AOD_LISTE")) fprintf(f, "  %u %s %d%% %.0f/%.0f neben %.0f bei %.0f,%.0f\n", b, o->getTemplate()->getName().str(), (int)(100 * n / (weg.size() - 1)), o->getBodyModule()->getHealth(), o->getBodyModule()->getMaxHealth(), d, o->getPosition()->x / 10, o->getPosition()->y / 10);
	}
	if (TheAodWaves->getWave() != welle || TheAodWaves->isLost() || TheAodWaves->isWon()) { fprintf(f, "%u Welle %d Gegner %d weitester %.0f%% Tuerme %d$\n", b, welle, TheAodWaves->getEnemyCount(), weit, wert); welle = TheAodWaves->getWave(); weit = 0; fflush(f); }
	if (TheAodWaves->isLost() || TheAodWaves->isWon()) { fprintf(f, "%s\n", TheAodWaves->isLost() ? "VERLOREN" : "GEWONNEN"); fclose(f); aus = nullptr; if (!getenv("ZH_AOD_BLEIB")) TheGameEngine->setQuitting(TRUE); }
}
'''
for a, b in (('static void zhAuswert() // TEST-ONLY\n', AOD + 'static void zhAuswert() // TEST-ONLY\n'), ('zhArena(); // TEST-ONLY\n', 'zhArena(); zhAod(); // TEST-ONLY\n'), ('(b > 900 && leben < 2)', '(b > 900 && leben < 2 && !TheAodWaves->isActive())')):
    assert s.count(a) == 1, a
    s = s.replace(a, b)
open(p, 'wb').write(s.replace('\n', '\r\n').encode('latin-1'))
p = repo + '/GeneralsMD/Code/GameEngine/Source/GameLogic/System/AodWaves.cpp'
s = open(p, 'rb').read().decode('latin-1').replace('\r\n', '\n')
a = '\tm_nextFrame = TheGameLogic->getFrame() + getDefinition().firstDelay;\n'
assert s.count(a) == 1, a
s = s.replace('* pending.health, FULLY_HEAL', '* pending.health * zhAodTp, FULLY_HEAL').replace('AodWaveManager *TheAodWaves = nullptr;\n', 'AodWaveManager *TheAodWaves = nullptr;\nextern Real zhAodTp; // TEST-ONLY\n')
s = s.replace(a, a + '\tif (getenv("ZH_AOD_WELLE")) { m_wave = atoi(getenv("ZH_AOD_WELLE")) - 1; m_nextFrame = 360; } // TEST-ONLY\n')
open(p, 'wb').write(s.replace('\n', '\r\n').encode('latin-1'))
