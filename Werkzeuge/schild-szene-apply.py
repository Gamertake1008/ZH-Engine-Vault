# TEST-ONLY Pruefszene Energieschild (General Mercer, 2026-12-22). Nie committen.
#   python schild-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht einen Mod-Ordner mit JGSchildPanzer, JGSchildSoldat, JGSchildHeli (Kopien von Crusader, Ranger, Comanche
# mit ShieldPercent 50%, ShieldRechargeDelay 5000, ShieldRechargeTime 4000 im Body).
# Start: ZH_FAHR_KARTE=<Karte> ZH_SCHILD=<ausgabe.txt> [ZH_SCHILD_ZOOM=0.5] [ZH_SCHILD_DREH=-1.57 Front zur Kamera] [ZH_SCHILD_OHNE=1 normale Einheiten] [ZH_SCHILD_SPUR=<datei> [ZH_SCHILD_AB=<bild>]] generalszh.exe -mod <Ordner> -mute ...
# Ablauf (Bild): 50 Kauf des Schilds (100 $, Einheit 4 kauft nicht), 360 Treffer nur auf den Schild, 400 Schild bricht,
# 750 Patriot ohne Kraftwerk = Stromausfall, 840 Strom zurueck, 1160 Gefecht, 1550 Gegner weg, 1600 EMP,
# 2900 SCUD, 2950 Partikelkanone, 3500 Atomrakete auf je ein Paar gleicher Panzer mit und ohne Schild, 4400 Ende.
# Alle 10 Bilder Schild und Leben jeder Pruef-Einheit. Die Einheiten brauchen ShieldNeedsUpgrade und ShieldUpgrade.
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Schild
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Damage.h"
#include "Common/RandomValue.h"
#include "GameLogic/LogicRandomValue.h"
#include "GameClient/View.h"
#include "GameClient/InGameUI.h"
#include "GameClient/ControlBar.h"
#include "Common/Energy.h"
#include "Common/Upgrade.h"
#include "Common/Money.h"
#include "Common/SpecialPower.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include <cstdio>
#include <cstdlib>
static FILE *s_schildOut = nullptr;
static ObjectID s_schild[8];
static ObjectID s_schildFeind = INVALID_ID;
static Object *schildObjekt(const char *name, Player *p, Real x, Real y, Real w)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(name);
	if (!t) { fprintf(s_schildOut, "FEHLT %s\n", name); return nullptr; }
	Object *o = TheThingFactory->newObject(t, p->getDefaultTeam());
	Coord3D pos; pos.set(x, y, TheTerrainLogic->getGroundHeight(x, y));
	o->setOrientation(w); o->setPosition(&pos);
	return o;
}
static void schildTreffer(Int i, Real menge, DamageType typ)
{
	Object *o = TheGameLogic->findObjectByID(s_schild[i]); if (!o) return;
	DamageInfo d; d.in.m_amount = menge; d.in.m_damageType = typ; d.in.m_deathType = DEATH_NORMAL; d.in.m_sourceID = s_schildFeind;
	o->attemptDamage(&d);
	fprintf(s_schildOut, "%u TREFFER %d menge %.1f absorbiert %.2f leben-schaden %.2f\n", TheGameLogic->getFrame(), i, menge, d.out.m_shieldAbsorbed, d.out.m_actualDamageDealt);
}
static void schildUpdate()
{
	if (const char *liste = getenv("ZH_SCHILD_LISTE"))	// fuer Speichern/Laden: jede Schild-Einheit ab Bild 2401, auch ohne Szene
	{
		static FILE *f = fopen(liste, "w"); const UnsignedInt n = TheGameLogic->getFrame();
		if (TheGameLogic->isInGame() && n > 2400 && n <= 2690) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->getName().startsWith("JGSchild"))
			fprintf(f, "%u %d %s Schild %.4f/%.1f Leben %.4f/%.1f\n", n, (Int)o->getID(), o->getTemplate()->getName().str(), o->getBodyModule()->getShield(), o->getBodyModule()->getMaxShield(), o->getBodyModule()->getHealth(), o->getBodyModule()->getMaxHealth());
		if (n == 2691) { fflush(f); TheGameEngine->setQuitting(TRUE); }
	}
	static const char *out = getenv("ZH_SCHILD");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	const UnsignedInt b = TheGameLogic->getFrame();
	static Player *a = nullptr, *g = nullptr; static Coord3D m;
	if (b == 30)
	{
		s_schildOut = fopen(out, "w"); setvbuf(s_schildOut, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); fprintf(s_schildOut, "SPIELER %d %s typ%d\n", i, q->getSide().str(), (int)q->getPlayerType());
			if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		if (!a || !g || !w) { fprintf(s_schildOut, "Szene fehlt\n"); TheGameEngine->setQuitting(TRUE); return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES);
		m = *w->getLocation();
		static const char *n[8] = { "JGSchildPanzer", "JGSchildSoldat", "JGSchildHeli", "AmericaTankCrusader", "JGSchildPanzer", "JGSchildSoldat", "JGSchildSoldat", "JGSchildPanzer" };
		static const Real px[8] = { 0, 30, -60, -30, 50, 40, 20, -10 }, py[8] = { 0, 10, 20, 0, -30, 25, 25, 40 };
		static const char *ohne[8] = { "AmericaTankCrusader", "AmericaInfantryRanger", "AmericaVehicleComanche", "AmericaTankCrusader", "AmericaTankCrusader", "AmericaInfantryRanger", "AmericaInfantryRanger", "AmericaTankCrusader" };
		for (Int i = 0; i < 8; ++i) { Object *o = schildObjekt(getenv("ZH_SCHILD_OHNE") ? ohne[i] : n[i], a, m.x + px[i], m.y + py[i], getenv("ZH_SCHILD_DREH") ? (Real)atof(getenv("ZH_SCHILD_DREH")) : 0.6f); s_schild[i] = o ? o->getID() : INVALID_ID; }
		Object *f = schildObjekt("GLATankScorpion", g, m.x + 40, m.y - 260, 1.57f); if (f) { f->setDisabled(DISABLED_HELD); s_schildFeind = f->getID(); }
	}
	if (b < 30 || !s_schildOut) return;
	if (TheTacticalView && !TheGlobalData->m_headless) { if (const char *z = getenv("ZH_SCHILD_ZOOM")) TheTacticalView->setZoom((Real)atof(z)); TheTacticalView->lookAt(&m); }
	if ((b == 40 || b == 340) && TheInGameUI && !TheGlobalData->m_headless) for (Int i = b == 40 ? 4 : 0; i < (b == 40 ? 5 : 8); ++i) if (Object *o = TheGameLogic->findObjectByID(s_schild[i])) if (o->getDrawable()) TheInGameUI->selectDrawable(o->getDrawable());
	if (b == 39) { ThePlayerList->setLocalPlayer(a); if (!TheGlobalData->m_headless) TheControlBar->setControlBarSchemeByPlayer(a); }	// -quickstart schaut nur zu, dann bleibt die Befehlsleiste leer
	// Bildrate: 100 Panzer, alle 5 Bilder Treffer auf jeden; "mit" haben sie einen Schild, "ohne" nicht (dann laufen die normalen Schadenseffekte), "mit0" = Schild ohne Treffer. Endet bei 1000
	if (const char *viele = getenv("ZH_SCHILD_VIELE"))
	{
		static ObjectID v[100]; static LARGE_INTEGER t0, t1, fq;
		if (b == 60) for (Int i = 0; i < 100; ++i) { Object *o = schildObjekt("JGSchildPanzer", a, m.x - 140 + 30 * (i % 10), m.y - 140 + 30 * (i / 10), 0.6f); v[i] = o->getID(); if (viele[0] == 'm') o->giveUpgrade(TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild")); }
		if (b >= 400 && b % 5 == 0 && !strchr(viele, '0')) for (Int i = 0; i < 100; ++i) if (Object *o = TheGameLogic->findObjectByID(v[i])) { DamageInfo d; d.in.m_damageType = DAMAGE_ARMOR_PIERCING; d.in.m_deathType = DEATH_NORMAL; d.in.m_sourceID = o->getID(); d.in.m_amount = 0.1f; o->attemptDamage(&d); }
		if (b == 600) QueryPerformanceCounter(&t0);
		if (b == 1000) { QueryPerformanceCounter(&t1); QueryPerformanceFrequency(&fq); fprintf(s_schildOut, "VIELE %s: %.3f ms je Bild\n", viele, (t1.QuadPart - t0.QuadPart) * 1000.0 / fq.QuadPart / 400.0); fclose(s_schildOut); s_schildOut = nullptr; TheGameEngine->setQuitting(TRUE); }
		return;
	}
	// Kauf ueber die Bauliste wie mit dem Knopf: alle ausser 3 (normaler Crusader) und 4 (kauft nicht)
	const UpgradeTemplate *kauf = TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild");
	if (b == 50)
	{
		a->getMoney()->deposit(1000); const UnsignedInt vor = a->getMoney()->countMoney();
		for (Int i = 0; i < 8; ++i) if (i != 4) if (Object *o = TheGameLogic->findObjectByID(s_schild[i])) if (o->getProductionUpdateInterface() && kauf)
			fprintf(s_schildOut, "KAUF %d %d\n", i, (int)o->getProductionUpdateInterface()->queueUpgrade(kauf));
		fprintf(s_schildOut, "GELD %u -> %u\n", vor, a->getMoney()->countMoney());
	}
	if (b == 745) if (Object *o = TheGameLogic->findObjectByID(s_schild[4])) o->giveUpgrade(kauf);	// fuer den Ausfall
	// Superwaffen: je zwei gleiche Panzer gleich weit vom Ziel, einer mit Schild
	static ObjectID paar[6]; static Coord3D ort[3];
	if (b == 2700)
	{
		static const Real ox[3] = { 230, -230, 0 }, oy[3] = { 230, 230, 0 }, weg[3] = { 25, 9, 80 };
		for (Int i = 0; i < 3; ++i)
		{
			ort[i] = m; ort[i].x += ox[i]; ort[i].y += oy[i]; ort[i].z = TheTerrainLogic->getGroundHeight(ort[i].x, ort[i].y);
			for (Int k = 0; k < 2; ++k) { Object *o = schildObjekt("JGSchildPanzer", a, ort[i].x + (k ? weg[i] : -weg[i]), ort[i].y, 0); paar[i * 2 + k] = o->getID(); if (k == 0) o->giveUpgrade(kauf); }
		}
		for (Int i = 0; i < 4; ++i) schildObjekt("AmericaPowerPlant", g, m.x + 420 + 60 * i, m.y - 300, 0);
	}
	if (b == 2900) if (Object *o = schildObjekt("GLAScudStorm", g, m.x + 500, m.y - 300, 0)) o->doSpecialPowerAtLocation(TheSpecialPowerStore->findSpecialPowerTemplate("SuperweaponScudStorm"), &ort[0], 0, 0, TRUE);
	if (b == 2950) if (Object *o = schildObjekt("AmericaParticleCannonUplink", g, m.x + 500, m.y - 420, 0)) o->doSpecialPowerAtLocation(TheSpecialPowerStore->findSpecialPowerTemplate("SuperweaponParticleUplinkCannon"), &ort[1], 0, 0, TRUE);
	if (b == 3500) if (Object *o = schildObjekt("ChinaNuclearMissileLauncher", g, m.x + 500, m.y - 420, 0)) o->doSpecialPowerAtLocation(TheSpecialPowerStore->findSpecialPowerTemplate("SuperweaponNeutronMissile"), &ort[2], 0, 0, TRUE);
	if (b >= 2890) for (Int i = 0; i < 6; ++i)
	{
		static Real war[6]; static Bool tot[6];
		Object *o = TheGameLogic->findObjectByID(paar[i]); const Real l = o ? o->getBodyModule()->getHealth() : 0;
		if (l != war[i] && !tot[i]) fprintf(s_schildOut, "%u SUPER %s %s Leben %.1f Schild %.1f\n", b, i < 2 ? "SCUD" : i < 4 ? "Partikel" : "Atom", i % 2 ? "ohne" : "MIT ", l, o ? o->getBodyModule()->getShield() : 0.0f);
		war[i] = l; tot[i] = l <= 0;
	}
	if (b == 360) for (Int i = 0; i < 4; ++i) schildTreffer(i, 40.0f, DAMAGE_ARMOR_PIERCING);
	if (b == 366) for (Int i = 0; i < 4; ++i) schildTreffer(i, 10.0f, DAMAGE_SMALL_ARMS);
	if (b == 400) { schildTreffer(0, 300.0f, DAMAGE_ARMOR_PIERCING); schildTreffer(1, 200.0f, DAMAGE_SMALL_ARMS); schildTreffer(2, 160.0f, DAMAGE_ARMOR_PIERCING); }
	if (b == 410) schildTreffer(0, 20.0f, DAMAGE_ARMOR_PIERCING);
	if (b == 720) schildTreffer(4, 50.0f, DAMAGE_UNRESISTABLE);
	if (b == 750) schildObjekt("AmericaPatriotBattery", a, m.x + 160, m.y - 60, 0);
	if (b == 840) schildObjekt("AmericaPowerPlant", a, m.x + 220, m.y - 160, 0);
	if (b == 1550) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == g) o->kill();
	if (b == 1600) schildObjekt("EMPPulseEffectSpheroid", g, m.x, m.y, 0);
	if (b == 1160) for (Int i = 0; i < 6; ++i) schildObjekt(i % 3 == 0 ? "GLATankScorpion" : i % 3 == 1 ? "GLAVehicleQuadCannon" : "GLAInfantryRebel", g, m.x - 60 + 30.0f * i, m.y + 130, -1.57f);
	if (const char *spur = getenv("ZH_SCHILD_SPUR"))	// jedes Bild: Zufallsstand und Pruefsumme ueber Lage und Leben aller Objekte
	{
		static FILE *f = fopen(spur, "w"); UnsignedInt h = 2166136261U; Int n = 0;
		for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject(), ++n)
		{
			struct { ObjectID id; Coord3D p; Real w, l; } d = { o->getID(), *o->getPosition(), o->getOrientation(), o->getBodyModule() ? o->getBodyModule()->getHealth() : 0.0f };
			UnsignedInt e = 2166136261U; for (size_t k = 0; k < sizeof(d); ++k) e = (e ^ ((const unsigned char *)&d)[k]) * 16777619U; h += e;
			if (const char *von = getenv("ZH_SCHILD_AB")) if (b >= (UnsignedInt)atoi(von) && b < (UnsignedInt)atoi(von) + 6) fprintf(f, "  %s %d %.6f %.6f %.6f w%.6f L%.4f\n", o->getTemplate()->getName().str(), (Int)o->getID(), d.p.x, d.p.y, d.p.z, d.w, d.l);
		}
		fprintf(f, "%u z%08x n%d h%08x\n", b, GetGameLogicRandomSeedCRC(), n, h); fflush(f);
	}
	if (b % 10 == 0)
	{
		fprintf(s_schildOut, "%u strom %d/%d:", b, a->getEnergy()->getProduction(), a->getEnergy()->getConsumption());
		for (Int i = 0; i < 8; ++i) { Object *o = TheGameLogic->findObjectByID(s_schild[i]); BodyModuleInterface *k = o ? o->getBodyModule() : nullptr; if (k) fprintf(s_schildOut, "  %.1f/%.0f L%.1f%s", k->getShield(), k->getMaxShield(), k->getHealth(), o->isDisabledByType(DISABLED_EMP) ? "E" : ""); else fprintf(s_schildOut, "  tot"); }
		fprintf(s_schildOut, "\n");
	}
	if (b == 4400) { fclose(s_schildOut); s_schildOut = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
# Erst hinter dem Riegel: sonst fehlen neuen Einheiten Rohr- und Rueckstossdaten (Muendungsfeuer dauernd an, Absturz beim ersten Schuss).
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	schildUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
