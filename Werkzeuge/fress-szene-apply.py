# TEST-ONLY Pruefszene Fressdrohne (General Mercer, 2026-12-26). Nie committen.
#   python fress-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD/Code/GameEngine/Source
# Start: ZH_FAHR_KARTE=<Karte> ZH_FRESS_AUS=<ausgabe.txt> generalszh.exe -mute -headless -mod <Ordner>
# ZH_FRESS_ART: faelle (Faelle mit Abstand nebeneinander: eigener, neutraler, fahrender, beschirmter, Infanterie, Strahl) | wasser (schwimmt ueber den Fluss, frisst drueben)
# ZH_FRESS_LISTE=<Datei>: alle 5 Bilder Leben und Ort von allem, auch in einem geladenen Spiel (Vergleich vor und nach dem Laden); dann ohne Halt der Strahlen.
# ZH_FRESS_NUR=<Nummer>: nur dieser Fall, die Kamera steht davor. ZH_FRESS_ENDE=<Bild>. ZH_FRESS_ZOOM.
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
ed(L, 'void GameLogic::update()\n{\n', r'''// TEST-ONLY Pruefszene Fressdrohne
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/PartitionManager.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/DevourUpdate.h"
#include "GameLogic/Module/PhysicsUpdate.h"
#include "GameClient/Drawable.h"
#include "Common/ThingTemplate.h"
#include "GameClient/View.h"
#include "GameClient/InGameUI.h"
#include "GameClient/ControlBar.h"
#include "GameClient/GameText.h"
#include <cstdio>
#include <cstdlib>
static void frUpdate()
{
	const UnsignedInt b = TheGameLogic->getFrame();
	static const char *liste = getenv("ZH_FRESS_LISTE"); static const UnsignedInt ende = getenv("ZH_FRESS_ENDE") ? atoi(getenv("ZH_FRESS_ENDE")) : 1100;
	if (liste && TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())
	{
		static FILE *l = fopen(liste, "w");
		if (b % 5 == 0) for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject())
			if (o->getBodyModule()) fprintf(l, "%u %u %s %a %a %a %a %a %a z%08x\n", b, o->getID(), o->getTemplate()->getName().str(), o->getBodyModule()->getHealth(), o->getBodyModule()->getShield(), o->getPosition()->x, o->getPosition()->y, o->getPosition()->z, o->getOrientation(), GetGameLogicRandomSeedCRC());
		if (b == ende) { fclose(l); l = nullptr; liste = nullptr; TheGameEngine->setQuitting(TRUE); return; }
	}
	static const char *out = getenv("ZH_FRESS_AUS");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	static FILE *f = nullptr; static Player *a = nullptr, *g = nullptr;
	struct Fall { const char *name; ObjectID d, z; Coord3D fahr; Bool strahl; UnsignedInt halt; std::string alt; };
	static std::vector<Fall> faelle; static Coord3D blick; static Coord3D ueber;
	const char *art = getenv("ZH_FRESS_ART"); if (!art) art = "faelle";
	const Int nur = getenv("ZH_FRESS_NUR") ? atoi(getenv("ZH_FRESS_NUR")) : -1;
	if (b < 30) return;
	if (!f)
	{
		f = fopen(out, "w"); setvbuf(f, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		{
			Player *q = ThePlayerList->getNthPlayer(i); if (!q->getDefaultTeam()) continue;
			if (!a && q->getSide().startsWith("America")) a = q; else if (!g && q->getSide().startsWith("GLA")) g = q;
		}
		a->setPlayerRelationship(g, ENEMIES); g->setPlayerRelationship(a, ENEMIES); ThePlayerList->setLocalPlayer(a);
	}
	if (b == 32) ThePlayerList->setLocalPlayer(a);
	const Coord3D m = *TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))->getLocation();
	auto neu = [&](const char *t, Player *p, Real x, Real y) { const ThingTemplate *tt = TheThingFactory->findTemplate(t); if (!tt) { fprintf(f, "FEHLT %s\n", t); return (Object *)nullptr; } Object *o = TheThingFactory->newObject(tt, p->getDefaultTeam()); Coord3D z; z.set(x, y, TheTerrainLogic->getGroundHeight(x, y)); o->setPosition(&z); if (o->getAIUpdateInterface()) o->getAIUpdateInterface()->setAttitude(ATTITUDE_PASSIVE); return o; };
	if (b == 60)
	{
		ThePartitionManager->revealMapForPlayer(a->getPlayerIndex()); blick = m;
		if (!strcmp(art, "wasser"))
		{
			Real beste = 1e9f, w0 = 0, vor = 0;
			for (Int i = 0; i < 64; ++i)
			{
				const Real w = 2 * PI * i / 64; Real an = 0;
				for (Real d = 40; d < 1500; d += 10)
				{
					const Real x = m.x + d * cosf(w), y = m.y + d * sinf(w); if (x < 60 || y < 60) break; const Bool nass = TheTerrainLogic->isUnderwater(x, y);
					if (nass && an == 0) an = d;
					if (!nass && an > 0) { if (d - an > 80 && d < beste) { beste = d; w0 = w; vor = an; } break; }
				}
			}
			fprintf(f, "Wasser von %.0f bis %.0f\n", vor, beste);
			if (beste > 5000) { TheGameEngine->setQuitting(TRUE); return; }
			const Real c = cosf(w0), s = sinf(w0); blick.set(m.x + (vor + beste) * 0.5f * c, m.y + (vor + beste) * 0.5f * s, 0);
			ueber.set(m.x + (beste + 60) * c, m.y + (beste + 60) * s, 0);
			Object *d = neu("JudgementMercerFressdrohne", a, m.x + (vor - 60) * c, m.y + (vor - 60) * s), *z = neu("AmericaTankCrusader", g, m.x + (beste + 80) * c, m.y + (beste + 80) * s);
			Fall k; k.name = "Wasser"; k.d = d->getID(); k.z = z->getID(); k.fahr.zero(); k.strahl = FALSE; k.halt = 0; faelle.push_back(k);
			// was schon im Fluss schwimmt: eine zweite haelt mitten im Wasser an, eine springt dort einen Phantom an
			Object *e = neu("JudgementMercerFressdrohne", a, blick.x - 50 * s, blick.y + 50 * c), *p = neu("JudgementMercerPhantom", g, blick.x - 120 * s, blick.y + 120 * c);
			Fall q; q.name = "ImWasser"; q.d = e->getID(); q.z = p->getID(); q.fahr.zero(); q.strahl = FALSE; q.halt = 0; faelle.push_back(q);
		}
		else
		{
			struct { const char *name, *ziel; Int seite; Real vor; Bool fahrt, strahl; UnsignedInt halt; Bool schild; } v[] = {
				{ "EigenerTraeger", "JudgementMercerTraeger", 0, 140, FALSE, FALSE, 0, FALSE }, { "NeutralesAuto", "AmericaVehicleHumvee", 2, 140, FALSE, FALSE, 0, FALSE },
				{ "FeindFaehrt", "ChinaTankBattleMaster", 1, 140, TRUE, FALSE, 0, FALSE }, { "FeindSchild", "JudgementMercerVanguard", 1, 140, FALSE, FALSE, 0, TRUE },
				{ "Infanterie", "GLAInfantryRebel", 1, 140, FALSE, FALSE, 0, FALSE }, { "StrahlFeind", "ChinaTankBattleMaster", 1, 110, TRUE, TRUE, 330, FALSE },
				{ "StrahlEigener", "AmericaTankCrusader", 0, 110, TRUE, TRUE, 330, FALSE }, { "StrahlStehend", "ChinaTankOverlord", 1, 110, FALSE, TRUE, 0, FALSE }, { "FeindSchnell", "GLAVehicleTechnical", 1, 100, TRUE, FALSE, 0, FALSE } };
			for (Int i = 0; i < 9; ++i)
			{
				const Real y = m.y - 420 + 120 * i, x = m.x - 100; if (nur >= 0 && nur != i) continue;
				Object *d = neu("JudgementMercerFressdrohne", a, x, y), *z = neu(v[i].ziel, v[i].seite == 0 ? a : v[i].seite == 1 ? g : ThePlayerList->getNeutralPlayer(), x + v[i].vor, y);
				if (v[i].schild) z->getBodyModule()->collapseShield(0), z->giveUpgrade(TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild"));
				Fall k; k.name = v[i].name; k.d = d->getID(); k.z = z->getID(); k.fahr.zero(); if (v[i].fahrt) k.fahr.set(x + v[i].vor + 420, y, 0); k.strahl = v[i].strahl; k.halt = v[i].halt; faelle.push_back(k);
				if (nur >= 0) blick.set(x + v[i].vor * 0.7f + (v[i].fahrt && !v[i].strahl ? 140 : 0), y, 0);
			}
		}
	}
	if (b < 60) return;
	for (Fall& k : faelle)
	{
		if ((b == 90 || b == 110) && k.strahl) if (Object *o = TheGameLogic->findObjectByID(k.d))		// Knopfleiste
			for (Int i = 0; i < 14; ++i) if (const CommandButton *kn = TheControlBar->findCommandSet(o->getCommandSetString())->getCommandButton(i))
			{
				AsciiString t; t.translate(TheGameText->fetch(kn->getTextLabel()));
				fprintf(f, "%u KNOPF %d %s \"%s\" Bild %d\n", b, i + 1, kn->getName().str(), t.str(), kn->getButtonImage() != nullptr);
			}
		Object *d = TheGameLogic->findObjectByID(k.d), *z = TheGameLogic->findObjectByID(k.z);
		if (b == 70 && z && k.fahr.x != 0) { k.fahr.z = TheTerrainLogic->getGroundHeight(k.fahr.x, k.fahr.y); z->getAIUpdateInterface()->aiMoveToPosition(&k.fahr, CMD_FROM_PLAYER); }
		if (b == 100 && d && z)
		{
			if (k.strahl) d->setWeaponLock(SECONDARY_WEAPON, LOCKED_PERMANENTLY);
			if (!strcmp(k.name, "Wasser")) d->getAIUpdateInterface()->aiMoveToPosition(&ueber, CMD_FROM_PLAYER);
			else if (strcmp(k.name, "ImWasser")) d->getAIUpdateInterface()->aiForceAttackObject(z, NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER);
		}
		if (b == 400 && d && z && !strcmp(art, "wasser")) d->getAIUpdateInterface()->aiForceAttackObject(z, NO_MAX_SHOTS_LIMIT, CMD_FROM_PLAYER);
		if (b == 80 && d && !TheGlobalData->m_headless && faelle.size() == 1) { TheControlBar->setControlBarSchemeByPlayer(a); TheInGameUI->selectDrawable(d->getDrawable()); }		// Knopfleiste
		if (k.halt && b == k.halt && d && !liste) d->getAIUpdateInterface()->aiIdle(CMD_FROM_PLAYER);
		char zeile[400]; Real wz = 0; const Coord3D *p = d ? d->getPosition() : nullptr; const Bool nass = d && TheTerrainLogic->isUnderwater(p->x, p->y, &wz);
		Real vz = 0; if (z && z->getPhysics()) vz = z->getPhysics()->getVelocityMagnitude() * 30;
		sprintf(zeile, "%s%s%s%s%s", d ? "" : "Drohne weg ", d && d->testStatus(OBJECT_STATUS_MASKED) ? "INNEN " : "", d && d->getDrawable()->getModelConditionFlags().test(MODELCONDITION_CLIMBING) ? "SPRUNG/BOHREN " : "", d && d->getDrawable()->getModelConditionFlags().test(MODELCONDITION_OVER_WATER) ? "SCHWIMMT " : "", z && !z->isEffectivelyDead() ? "" : "Ziel tot");
		static const Bool genau = getenv("ZH_FRESS_GENAU") != nullptr;		// jedes Bild: Abstand, Tempo der Drohne, Pfad
		if (genau && d && z) fprintf(f, "%u G %s Abstand %.1f Tempo %.1f Pfad %d Zustand %d wartet %d\n", b, k.name, (Real)hypot(z->getPosition()->x - p->x, z->getPosition()->y - p->y), d->getPhysics()->getVelocityMagnitude() * 30, d->getAI()->getPath() != nullptr, (Int)d->getAI()->getCurrentStateID(), (Int)d->getAI()->isWaitingForPath());
		if (k.alt != zeile || b % 60 == 0)
		{
			k.alt = zeile;
			fprintf(f, "%4u %-15s %s| Drohne %.0f %.0f Hoehe %.1f%s Leben %.0f | Ziel Leben %.0f Schild %.0f Tempo %.1f x %.0f\n", b, k.name, zeile, p ? p->x : 0, p ? p->y : 0, p ? p->z - (nass ? wz : TheTerrainLogic->getGroundHeight(p->x, p->y)) : 0, nass ? " ueber Wasser" : "",
				d ? d->getBodyModule()->getHealth() : 0, z ? z->getBodyModule()->getHealth() : 0, z ? z->getBodyModule()->getShield() : 0, vz, z ? z->getPosition()->x : 0);
		}
	}
	if (TheTacticalView && !TheGlobalData->m_headless) { if (const char *zoom = getenv("ZH_FRESS_ZOOM")) TheTacticalView->setZoom((Real)atof(zoom)); TheTacticalView->lookAt(&blick); }
	if (b % 100 == 0) fprintf(f, "%u z%08x\n", b, GetGameLogicRandomSeedCRC());
	if (b == ende) TheGameEngine->setQuitting(TRUE);
}
// TEST-ONLY Ende
void GameLogic::update()
{
''')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	frUpdate(); // TEST-ONLY\n')
E = 'GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
ed(E, '''		// This allows us to run a map from the command line
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''', '''		// This allows us to run a map from the command line
		if (getenv("ZH_FAHR_KARTE")) TheWritableGlobalData->m_initialFile = getenv("ZH_FAHR_KARTE"); // TEST-ONLY (-file gibt es nur im Debug-Bau)
		if (TheGlobalData->m_initialFile.isEmpty() == FALSE)''')
print('ok')
