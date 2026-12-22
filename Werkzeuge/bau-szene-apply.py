"""TEST-ONLY, NIE einchecken (Kollege 2026-12-22). Alle Gebaeude der drei Fraktionen nacheinander vor der Kamera.
   python bau-szene-apply.py <repo>     danach bauen, Zuruecksetzen: git checkout -- .
Start: ZH_BAU_SZENE=1 [ZH_BAU_SCHADEN=0.8] [ZH_BAU_ZOOM=0.6] [ZH_BAU_SCHNEE=1] [ZH_BAU_NACHT=1] [ZH_BAU_EINHEITEN=1 Einheiten statt Gebaeude] ... -replay pruefluecken\\superwaffen-nah.rep -captureFrames 108,118,...
Bild 30 stellt die Gebaeude auf; ab Bild 100 schaut die Kamera je 10 Bilder auf das naechste (Nr = (Bild-100)/10)."""
import sys, subprocess
repo = sys.argv[1]
subprocess.check_call([sys.executable, 'D:/ZH-Messung/werkzeuge/kamera-fest-apply.py', repo])
N = ['AmericaCommandCenter','AmericaPowerPlant','AmericaBarracks','AmericaWarFactory','AmericaAirfield','AmericaSupplyCenter','AmericaSupplyDropZone','AmericaStrategyCenter','AmericaPatriotBattery','AmericaFireBase','AmericaDetentionCamp','AmericaParticleCannonUplink',
     'ChinaCommandCenter','ChinaPowerPlant','ChinaBarracks','ChinaWarFactory','ChinaAirfield','ChinaSupplyCenter','ChinaPropagandaCenter','ChinaInternetCenter','ChinaBunker','ChinaGattlingCannon','ChinaSpeakerTower','ChinaNuclearMissileLauncher',
     'GLACommandCenter','GLABarracks','GLAArmsDealer','GLASupplyStash','GLAPalace','GLABlackMarket','GLATunnelNetwork','GLAStingerSite','GLADemoTrap','GLAScudStorm']
E = ['AmericaTankCrusader', 'AmericaTankPaladin', 'AmericaVehicleHumvee', 'AmericaVehicleTomahawk', 'AmericaVehicleMedic', 'AmericaTankAvenger', 'AmericaTankMicrowave', 'AmericaVehicleSentryDrone', 'AmericaVehicleDozer', 'AmericaVehicleBattleDrone', 'AmericaVehicleScoutDrone', 'AmericaVehicleHellfireDrone', 'AmericaJetRaptor', 'AmericaJetAurora', 'AmericaJetStealthFighter', 'AmericaVehicleComanche', 'AmericaVehicleChinook', 'AmericaJetA10Thunderbolt', 'AmericaJetB52', 'AmericaJetSpectreGunship', 'AmericaJetCargoPlane', 'AmericaInfantryRanger', 'AmericaInfantryMissileDefender', 'AmericaInfantryColonelBurton', 'AmericaInfantryPathfinder', 'AmericaInfantryPilot', 'ChinaTankBattleMaster', 'ChinaTankOverlord', 'ChinaTankDragon', 'ChinaTankGattling', 'ChinaTankECM', 'ChinaVehicleTroopCrawler', 'ChinaVehicleInfernoCannon', 'ChinaVehicleNukeLauncher', 'ChinaVehicleSupplyTruck', 'ChinaVehicleListeningOutpost', 'ChinaVehicleHelix', 'ChinaJetMIG', 'ChinaInfantryRedguard', 'ChinaInfantryTankHunter', 'ChinaInfantryHacker', 'ChinaInfantryBlackLotus', 'GLATankScorpion', 'GLATankMarauder', 'GLALightTank', 'GLAVehicleQuadCannon', 'GLAVehicleRocketBuggy', 'GLAVehicleCombatBike', 'GLAVehicleToxinTruck', 'GLAVehicleBombTruck', 'GLAVehicleScudLauncher', 'GLAVehicleTechnical', 'GLAVehicleTechnicalChassisOne', 'GLAVehicleRadarVan', 'GLAVehicleBattleBus', 'GLAInfantryRebel', 'GLAInfantryTunnelDefender', 'GLAInfantryStingerSoldier', 'GLAInfantryTerrorist', 'GLAInfantryJarmenKell', 'GLAInfantryHijacker', 'GLAInfantrySaboteur', 'GLAInfantryWorker', 'GLAInfantryAngryMobPistol01', 'GLAInfantryAngryMobRock02']
def ed(p, reps):
    s = open(repo + '/' + p, 'rb').read().decode('latin-1'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
    for a, b in reps:
        assert s.count(a) == 1, (p, a[:50], s.count(a)); s = s.replace(a, b)
    open(repo + '/' + p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
ed('GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp', [('void GameLogic::update()\n{\n', '''// TEST-ONLY Gebaeude-Szene
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameClient/GameClient.h"
#include "Common/GlobalData.h"
#include <cstdlib>
#include <cstdio>
static void zhBauSzene()
{
	if (!getenv("ZH_BAU_SZENE") || TheGameLogic->getFrame() != 30 || !TheGameLogic->isInGame()) return;
	static const char *namen[] = { ''' + ', '.join('"%s"' % n for n in N) + ''' };
	if (getenv("ZH_BAU_SCHNEE")) TheWritableGlobalData->m_weather = WEATHER_SNOWY;
	if (getenv("ZH_BAU_NACHT")) { TheWritableGlobalData->setTimeOfDay(TIME_OF_DAY_NIGHT); TheGameClient->setTimeOfDay(TIME_OF_DAY_NIGHT); }
	static const char *einh[] = { ''' + ', '.join('"%s"' % n for n in E) + ''' };
	const Bool e = getenv("ZH_BAU_EINHEITEN") != nullptr; const Int anz = e ? ARRAY_SIZE(einh) : ARRAY_SIZE(namen);
	Player *p = nullptr;
	for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i)
		if (ThePlayerList->getNthPlayer(i)->getPlayerType() == PLAYER_HUMAN && ThePlayerList->getNthPlayer(i)->getDefaultTeam()) { p = ThePlayerList->getNthPlayer(i); if (p->getPlayerTemplate() && p->getSide().compareNoCase("Observer") != 0) break; }
	if (!p) return;
	for (Int i = 0; i < anz; ++i)
	{
		const ThingTemplate *t = TheThingFactory->findTemplate(e ? einh[i] : namen[i]);
		if (!t) { FILE *f = fopen("bauszene-fehlt.txt", "a"); if (f) { fprintf(f, "%s\\n", e ? einh[i] : namen[i]); fclose(f); } continue; }
		Object *o = TheThingFactory->newObject(t, p->getDefaultTeam());
		if (!o) continue;
		Coord3D pos; pos.x = e ? 700.0f + 200.0f * (i % 8) : 700.0f + 300.0f * (i % 6); pos.y = e ? 800.0f + 200.0f * (i / 8) : 800.0f + 300.0f * (i / 6);
		pos.z = TheTerrainLogic->getGroundHeight(pos.x, pos.y);
		o->setOrientation(-0.8f); o->setPosition(&pos); if (e) o->setDisabled(DISABLED_HELD);
		if (const char *s = getenv("ZH_BAU_SCHADEN")) { BodyModuleInterface *b = o->getBodyModule(); b->internalChangeHealth(-b->getMaxHealth() * (Real)atof(s)); }
	}
}
void GameLogic::update()
{
	zhBauSzene(); // TEST-ONLY
''')])
ed('GeneralsMD/Code/GameEngine/Source/GameClient/GameClient.cpp', [('	static const char *pos = getenv("ZH_TEST_KAMERA_POS");\n', '''	if (getenv("ZH_BAU_SZENE") && TheTacticalView != nullptr && TheGameLogic->isInGame() && TheGameLogic->getFrame() >= 40)
	{
		Int nr = TheGameLogic->getFrame() < 100 ? 0 : ((Int)(TheGameLogic->getFrame() - 100) / 10) % (getenv("ZH_BAU_EINHEITEN") ? ''' + str(len(E)) + ''' : 34);
		const char *z = getenv("ZH_BAU_ZOOM");
		TheTacticalView->setZoom(z ? (Real)atof(z) : 0.6f);
		Coord3D k; const Bool e = getenv("ZH_BAU_EINHEITEN") != nullptr; k.x = e ? 700.0f + 200.0f * (nr % 8) : 700.0f + 300.0f * (nr % 6); k.y = e ? 800.0f + 200.0f * (nr / 8) : 800.0f + 300.0f * (nr / 6); k.z = 0;
		TheTacticalView->lookAt(&k);
		return;
	}
	static const char *pos = getenv("ZH_TEST_KAMERA_POS");
''')])
print(len(N), 'Gebaeude', len(E), 'Einheiten')
