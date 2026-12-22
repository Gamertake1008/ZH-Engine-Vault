# TEST-ONLY Pruefszene Railgun (General Mercer, 2026-12-23). Nie committen.
#   python rail-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Braucht einen Mod-Ordner mit JGRailPanzer (Kopie des Crusader mit einer Waffe mit PierceTargets = 4,
# PierceDamage = 60%, PierceDistance = 150, RailBeamWidth, AttackRange 250).
# Start: ZH_FAHR_KARTE=<Karte> ZH_RAIL=<ausgabe.txt> [ZH_RAIL_ZOOM=0.5] [ZH_RAIL_WINKEL=<Kamera, Bogenmass>] [ZH_RAIL_VIELE=mit|ohne] generalszh.exe -mod <Ordner> -mute ...
# Ablauf (Bild): ab 42 Schuss durch eine Reihe: Feind A, eigener Panzer, neutrales Auto, Ziel B, Feinde C, D, E (E darf
# nichts abbekommen: hoechstens 4), F daneben, G als Hubschrauber darueber. ab 242 durch Infanterie, ab 442 auf den Boden,
# ab 642 bergauf (Ende im Hang), ab 852 auf Hubschrauber (Waffe braucht AntiAirborneVehicle). Bild 140: alle Toene da (nur im Lauf mit Bild gespielt)? ZH_RAIL_VIELE: 40 Panzer schiessen alle 20 Bilder, Zeit je Bild.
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Railgun
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/LogicRandomValue.h"
#include "GameClient/View.h"
#include "Common/RandomValue.h"
#include "Common/AudioEventInfo.h"
#include "Common/AudioEventRTS.h"
#include "Common/FileSystem.h"
#include "Common/GameAudio.h"
#include <cstdio>
#include <cstdlib>
static FILE *s_railOut = nullptr;
struct RailPruef { ObjectID id; const char *name; Real leben; };
static std::vector<RailPruef> s_rail;
static Object *railObjekt(const char *kurz, const char *name, Player *p, Real x, Real y, Real w, Real hoch = 0.0f)
{
	const ThingTemplate *t = TheThingFactory->findTemplate(name);
	if (!t) { fprintf(s_railOut, "FEHLT %s\n", name); return nullptr; }
	Object *o = TheThingFactory->newObject(t, p->getDefaultTeam());
	Coord3D pos; pos.set(x, y, TheTerrainLogic->getGroundHeight(x, y) + hoch);
	o->setOrientation(w); o->setPosition(&pos); o->setDisabled(DISABLED_PARALYZED);
	s_rail.push_back({ o->getID(), kurz, o->getBodyModule()->getHealth() });
	return o;
}
static void railWeg() { for (const RailPruef& r : s_rail) if (Object *o = TheGameLogic->findObjectByID(r.id)) TheGameLogic->destroyObject(o); s_rail.clear(); }
static void railUpdate()
{
	static const char *out = getenv("ZH_RAIL");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	const UnsignedInt b = TheGameLogic->getFrame();
	static Player *a = nullptr, *g = nullptr, *z = nullptr; static Coord3D m, hang; static Object *schuetze = nullptr; static Real hangW = 0;
	if (b == 30)
	{
		s_railOut = fopen(out, "w"); setvbuf(s_railOut, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i);
			if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q; else if (!z && q->getSide().startsWith("Civilian")) z = q;
		}
		Waypoint *w = TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"));
		if (!a || !g || !z || !w) { fprintf(s_railOut, "Szene fehlt\n"); TheGameEngine->setQuitting(TRUE); return; }
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES);
		m = *w->getLocation();
		// ein Hang: 150 flach, danach steigt der Boden um mindestens 25
		hang = m;
		Region3D rand; TheTerrainLogic->getExtent(&rand);
		for (Real r = 0; r < 2400 && hang.x == m.x; r += 40) for (Int k = 0; k < 32; ++k)
		{
			const Real x = m.x + r * cosf(k * 0.7f), y = m.y + r * sinf(k * 0.7f), v = k * PI / 16; const Real h0 = TheTerrainLogic->getGroundHeight(x, y);
			if (x < rand.lo.x + 250 || y < rand.lo.y + 250 || x > rand.hi.x - 250 || y > rand.hi.y - 250) continue;
			if (fabs(TheTerrainLogic->getGroundHeight(x + 100 * cosf(v), y + 100 * sinf(v)) - h0) < 2 && fabs(TheTerrainLogic->getGroundHeight(x + 50 * cosf(v), y + 50 * sinf(v)) - h0) < 2
				&& TheTerrainLogic->getGroundHeight(x + 160 * cosf(v), y + 160 * sinf(v)) > h0 + 35) { hang.x = x; hang.y = y; hangW = v; break; }
		}
		fprintf(s_railOut, "Hang %.0f %.0f Winkel %.2f\n", hang.x, hang.y, hangW);
	}
	if (b < 30 || !s_railOut) return;
	const Bool bild = TheTacticalView && !TheGlobalData->m_headless;
	Coord3D blick = m; if (b >= 640 && b < 840) { blick = hang; blick.x += 100 * cosf(hangW); blick.y += 100 * sinf(hangW); }
	if (bild) { if (const char *zoom = getenv("ZH_RAIL_ZOOM")) TheTacticalView->setZoom((Real)atof(zoom)); if (const char *w = getenv("ZH_RAIL_WINKEL")) TheTacticalView->setAngle((Real)atof(w)); TheTacticalView->lookAt(&blick); }
	if (b == 32) ThePlayerList->setLocalPlayer(a);
	if (const char *viele = getenv("ZH_RAIL_VIELE"))
	{
		static ObjectID v[40]; static LARGE_INTEGER t0, t1, fq;
		if (b == 60) for (Int i = 0; i < 40; ++i) { Object *o = railObjekt("s", "JGRailPanzer", a, m.x - 140, m.y - 200 + 10 * i, 0); v[i] = o->getID(); railObjekt("z", "GLACommandCenter", g, m.x + 1000, m.y + 1000, 0); }
		if (b >= 400 && b % 20 == 0 && viele[0] == 'm') for (Int i = 0; i < 40; ++i) if (Object *o = TheGameLogic->findObjectByID(v[i])) { Coord3D p = *o->getPosition(); p.x += 200; TheWeaponStore->createAndFireTempWeapon(TheWeaponStore->findWeaponTemplate("JGRailTest"), o, &p); }
		if (b == 600) QueryPerformanceCounter(&t0);
		if (b == 1000) { QueryPerformanceCounter(&t1); QueryPerformanceFrequency(&fq); fprintf(s_railOut, "VIELE %s: %.3f ms je Bild\n", viele, (t1.QuadPart - t0.QuadPart) * 1000.0 / fq.QuadPart / 400.0); fclose(s_railOut); s_railOut = nullptr; TheGameEngine->setQuitting(TRUE); }
		return;
	}
	const Int teil = b < 240 ? 0 : b < 440 ? 1 : b < 640 ? 2 : b < 840 ? 3 : 4;
	if (b == 40 || b == 240 || b == 440 || b == 640 || b == 840) { railWeg(); schuetze = nullptr; }
	if (b == 41 || b == 241 || b == 441 || b == 641 || b == 841)
	{
		const Coord3D& o = teil == 3 ? hang : m; const Real w = teil == 3 ? hangW : 0.0f;
		schuetze = railObjekt("Schuetze", "JGRailPanzer", a, o.x + (teil == 3 ? 0 : -150), o.y, w); schuetze->clearDisabled(DISABLED_PARALYZED);
		if (teil == 0)
		{
			railObjekt("A vor dem Ziel", "GLATankScorpion", g, m.x - 60, m.y + 2, 1.0f); railObjekt("eigener Panzer", "AmericaTankCrusader", a, m.x - 25, m.y, 1.57f);
			railObjekt("neutrales Auto", "AmericaVehicleHumvee", z, m.x + 8, m.y, 1.57f); railObjekt("B ZIEL", "GLATankScorpion", g, m.x + 40, m.y, 2.0f);
			railObjekt("C dahinter", "GLATankScorpion", g, m.x + 75, m.y - 2, 1.57f); railObjekt("D dahinter", "GLATankScorpion", g, m.x + 110, m.y + 2, 1.57f);
			railObjekt("E fuenfter", "GLATankScorpion", g, m.x + 145, m.y, 1.57f); railObjekt("F daneben", "GLATankScorpion", g, m.x + 60, m.y + 32, 0);
			railObjekt("G darueber", "AmericaVehicleComanche", g, m.x + 20, m.y, 0, 70);
		}
		if (teil == 1) { static const char *n[6] = { "I0", "I1 ZIEL", "I2", "I3", "I4", "I5" }; for (Int i = 0; i < 6; ++i) railObjekt(n[i], "GLAInfantryRebel", g, m.x - 40 + 25 * i, m.y + (i % 2 ? 1.0f : -1.0f), 3.1f); }
		if (teil == 2) for (Int i = 0; i < 3; ++i) railObjekt(i == 0 ? "H0" : i == 1 ? "H1" : "H2", "GLATankScorpion", g, m.x - 20 + 50 * i, m.y, 1.57f);
		if (teil == 3) { railObjekt("K ZIEL", "GLATankScorpion", g, hang.x + 95 * cosf(hangW), hang.y + 95 * sinf(hangW), hangW + 1.57f); }
		if (teil == 4)	// in der Luft: L0 und L2 auf gleicher Linie, L3 zu hoch, am Boden darunter bleibt P heil
		{
			static const char *n[4] = { "L0 ZIEL", "L1", "L2", "L3 hoch" }; static const Real px[4] = { 0, 45, 90, 45 }, hz[4] = { 60, 77, 94, 160 };
			for (Int i = 0; i < 4; ++i) if (Object *o = railObjekt(n[i], "AmericaVehicleComanche", g, m.x + px[i], m.y, 1.57f, hz[i])) o->clearDisabled(DISABLED_PARALYZED);
			railObjekt("P am Boden", "GLATankScorpion", g, m.x + 45, m.y, 1.57f);
		}
	}
	if ((b == 42 || b == 242 || b == 442 || b == 642 || b == 852) && schuetze)
	{
		const char *ziel = teil == 0 ? "B ZIEL" : teil == 1 ? "I1 ZIEL" : teil == 3 ? "K ZIEL" : "L0 ZIEL";
		if (teil == 2) { Coord3D p; p.set(m.x + 5, m.y, TheTerrainLogic->getGroundHeight(m.x + 5, m.y)); schuetze->getAIUpdateInterface()->aiAttackPosition(&p, 1, CMD_FROM_SCRIPT); }
		else for (const RailPruef& r : s_rail) if (!strcmp(r.name, ziel)) schuetze->getAIUpdateInterface()->aiAttackObject(TheGameLogic->findObjectByID(r.id), 1, CMD_FROM_SCRIPT);
	}
	for (RailPruef& r : s_rail)
	{
		Object *o = TheGameLogic->findObjectByID(r.id); const Real l = o ? o->getBodyModule()->getHealth() : 0.0f;
		if (l != r.leben) fprintf(s_railOut, "%u teil %d %-16s %.2f -> %.2f (%.2f)\n", b, teil, r.name, r.leben, l, r.leben - l);
		r.leben = l;
	}
	if (teil == 4 && b % 4 == 0 && b < 860) for (const RailPruef& r : s_rail) if (r.name[0] == 'L') if (Object *o = TheGameLogic->findObjectByID(r.id)) fprintf(s_railOut, "%u %s bei %.1f %.1f %.1f\n", b, r.name, o->getPosition()->x - m.x, o->getPosition()->y - m.y, o->getPosition()->z - m.z);
	if (b == 140) for (const char *n : { "CrusaderTankWeapon", "JGShieldHit", "JGShieldBreak", "JGShieldOff", "JGRailgunShot" })
	{
		Coord3D ort = m; ort.x -= 25; AudioEventRTS ton(n, &ort); const AudioEventInfo *info = TheAudio->findAudioEventInfo(n);
		if (!info) { fprintf(s_railOut, "TON %s FEHLT\n", n); continue; }
		for (const AsciiString& klang : info->m_sounds) { AsciiString f = "Data\\Audio\\Sounds\\"; f.concat(klang); f.concat(".wav"); fprintf(s_railOut, "TON %s %s %s\n", n, f.str(), TheFileSystem->doesFileExist(f.str()) ? "da" : "DATEI FEHLT"); }
		fprintf(s_railOut, "TON %s gespielt, Nummer %u (an %d %d, unter 6 = nicht gespielt)\n", n, TheAudio->addAudioEvent(&ton), TheAudio->isOn(AudioAffect_Sound), TheAudio->isOn(AudioAffect_Sound3D));
	}
	if (b % 100 == 0) { Int n = 0; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) ++n; fprintf(s_railOut, "%u z%08x n%d\n", b, GetGameLogicRandomSeedCRC(), n); }
	if (b == 1060) { fclose(s_railOut); s_railOut = nullptr; TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	railUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
