"""TEST-ONLY: Drehbuch. Ein Mensch (Platz 1) gegen Computer, eine Textdatei gibt die Befehle wie ein Klick. Nie committen.
  python drehbuch-apply.py <repo>     nach aod-menue-apply.py und ki-szene-apply.py. Zurücksetzen: git checkout auf die geänderten Dateien
  ZH_KI=<Seite>:<Stufe> ZH_KI_MENSCH=<Seite> ZH_KI_KARTE=<Karte> ZH_DREH=<Drehbuch> ZH_DREH_AUS=<Protokoll> [ZH_AODMENUE=<Bilderordner>] generalszh.exe ...   Starter: dreh.py
Zeile: <Bild|+n> <Befehl> ...   Orte sind relativ zu "ort". Spieler 0 = Mensch, 1 = erster Computer. '#' = Kommentar.
  ort x y | suche R (flachste Stelle wird "ort", Neutrales dort weg) | ortan L dx dy | lagernah L | tau | geld p n | punkte p n | rangp p n | sicht | bes p          (bes = Computer schläft: seine Einheiten tun von selbst nichts Neues)
  neu L Vorlage p x y [Winkel] | nimm L Vorlage [p] | rang L 0..3 | leben L Prozent | tot L | weg L | setz L x y
  bau L Vorlage x y [Winkel] | linie L Vorlage x y x2 y2 | prod L Vorlage | forsch L Upgrade | wissen Name | kraft L Kraft x y | kraftan L Kraft Ziel | bereit L Kraft
  greif L Ziel | lauf L x y | marsch L x y | rein L Ziel | raus L | halt L | dock L Ziel
  sag L... | zaehl Vorlage p | konto p | waehl L... | kam L|- [x y] Zoom [Winkel] [Neigung] | foto Name | film L Name Schritt Anzahl Zoom | speicher Name | schnee | ende
  alle n bis m <Befehl...>   wiederholt"""
import sys
R = sys.argv[1]
def ed(p, *paare):
    s = open(R + '/' + p, 'rb').read().decode('latin-1'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
    for a, b in paare:
        assert s.count(a) == 1, (p, a[:70], s.count(a)); s = s.replace(a, b)
    open(R + '/' + p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
G = 'GeneralsMD/Code/GameEngine/Source/'
CODE = r'''// TEST-ONLY Drehbuch
#include "Common/SpecialPower.h"
#include "GameLogic/ExperienceTracker.h"
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/ContainModule.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameLogic/Module/PhysicsUpdate.h"
#include "GameLogic/Module/DozerAIUpdate.h"
#include "Common/Upgrade.h"
#include "Common/Energy.h"
#include <vector>
#include <sstream>
#include <algorithm>
void (*zhFoto)(const char *name) = nullptr;
static void zhDreh()
{
	static const char *datei = getenv("ZH_DREH"); if (!datei || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame()) return;
	struct Z { UnsignedInt b; std::vector<std::string> w; }; static std::vector<Z> plan; static size_t nr = 0; static FILE *f = nullptr; static std::map<std::string, std::vector<ObjectID>> namen; static Coord3D ort = { 0, 0, 0 };
	const UnsignedInt jetzt = TheGameLogic->getFrame(); static UnsignedInt zuletzt = 0; static std::string film, folge; static Int filmSchritt = 0, filmRest = 0, filmNr = 0; static Real filmZoom = 0.5f;
	if (!f)
	{
		f = fopen(getenv("ZH_DREH_AUS"), "w"); setvbuf(f, nullptr, _IONBF, 0); FILE *q = fopen(datei, "r"); char zeile[1024]; UnsignedInt b = 0;
		while (q && fgets(zeile, sizeof(zeile), q))
		{
			std::istringstream s(zeile); std::string t; Z z; if (!(s >> t) || t[0] == '#') continue; b = t[0] == '+' ? b + atoi(t.c_str() + 1) : atoi(t.c_str()); while (s >> t) { if (t[0] == '#') break; z.w.push_back(t); }
			if (z.w[0] == "alle") { const UnsignedInt n = atoi(z.w[1].c_str()), bis = atoi(z.w[3].c_str()); std::vector<std::string> r(z.w.begin() + 4, z.w.end()); for (UnsignedInt x = b; x <= bis; x += n) plan.push_back({ x, r }); }
			else { z.b = b; plan.push_back(z); }
		}
		if (q) fclose(q); std::stable_sort(plan.begin(), plan.end(), [](const Z &a, const Z &b) { return a.b < b.b; }); fprintf(f, "Start %u Zeilen %d\n", jetzt, (int)plan.size()); zuletzt = jetzt;
		if (jetzt > 5) while (nr < plan.size() && plan[nr].b < jetzt) ++nr;
	}
	std::vector<Player *> sp; sp.push_back(ThePlayerList->getLocalPlayer()); for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (q != sp[0] && q->getPlayerType() == PLAYER_COMPUTER && !q->getSide().isEmpty() && q->getSide() != "Civilian") sp.push_back(q); }
	for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (q->getPlayerType() == PLAYER_COMPUTER && !q->isPlayableSide()) { } }
	auto echt = [&](const std::string &l) { std::vector<Object *> r; for (ObjectID id : namen[l]) if (Object *o = TheGameLogic->findObjectByID(id)) if (!o->isEffectivelyDead()) r.push_back(o); return r; };
	auto stelle = [&](const std::string &x, const std::string &y) { Coord3D c; c.x = ort.x + (Real)atof(x.c_str()); c.y = ort.y + (Real)atof(y.c_str()); c.z = TheTerrainLogic->getGroundHeight(c.x, c.y); return c; };
	auto msg = [&](GameMessage::Type t, Player *p) { GameMessage *m = newInstance(GameMessage)(t); TheCommandList->appendMessage(m); m->friend_setPlayerIndex(p->getPlayerIndex()); return m; };
	auto wahl = [&](const std::string &l) { std::vector<Object *> o = echt(l); Player *p = o.empty() ? sp[0] : o[0]->getControllingPlayer(); GameMessage *m = msg(GameMessage::MSG_CREATE_SELECTED_GROUP_NO_SOUND, p); m->appendBooleanArgument(TRUE); for (Object *x : o) m->appendObjectIDArgument(x->getID()); if (o.empty()) fprintf(f, "%u LEER %s\n", jetzt, l.c_str()); return p; };
	auto sag = [&](Object *o, const std::string &l) {
		const Coord3D *c = o->getPosition(); AIUpdateInterface *ai = o->getAI(); Object *z = ai ? ai->getCurrentVictim() : nullptr; Weapon *w = o->getCurrentWeapon(); Drawable *d = o->getDrawable(); std::string zustand; Int an = 0;
		if (d) for (Int i = 0; i < MODELCONDITION_COUNT; ++i) if (d->getModelConditionFlags().test(i) && an++ < 8) { zustand += ModelConditionFlags::getNameFromSingleBit(i); zustand += ' '; }
		if (ai) if (DozerAIInterface *di = ai->getDozerAIInterface()) { char t[160]; const Coord3D *g = di->getDockPoint(DOZER_TASK_BUILD, DOZER_DOCK_POINT_START); sprintf(t, "Auftrag %d Ziel %d ruht %d nach %.0f,%.0f ", (int)di->getCurrentTask(), (int)di->getTaskTarget(DOZER_TASK_BUILD), (int)ai->isIdle(), g ? g->x - ort.x : 0.0f, g ? g->y - ort.y : 0.0f); zustand += t; }
		fprintf(f, "%u SAG %s %s %d Ort %.0f,%.0f,%.0f Leben %.0f/%.0f Rang %d Groesse %.2f Tempo %.2f Waffe %s Ziel %s Bonus %x Drin %d Aus %d Spieler %d Bau %.0f [%s]\n", jetzt, l.c_str(), o->getTemplate()->getName().str(), (int)o->getID(), c->x - ort.x, c->y - ort.y, c->z - TheTerrainLogic->getGroundHeight(c->x, c->y), o->getBodyModule()->getHealth(), o->getBodyModule()->getMaxHealth(), (int)o->getVeterancyLevel(), d ? d->getInstanceScale() : 0.0f, o->getPhysics() ? o->getPhysics()->getVelocityMagnitude() : 0.0f, w ? w->getName().str() : "-", z ? z->getTemplate()->getName().str() : "-", (unsigned)o->getWeaponBonusCondition(), o->getContain() ? (int)o->getContain()->getContainCount() : -1, o->isDisabled() ? 1 : 0, o->getControllingPlayer()->getPlayerIndex(), o->getConstructionPercent(), zustand.c_str());
	};
	while (nr < plan.size() && plan[nr].b <= jetzt)
	{
		const std::vector<std::string> w = plan[nr++].w; const std::string &c = w[0]; const size_t n = w.size(); auto zahl = [&](size_t i, float sonst) { return i < n ? (Real)atof(w[i].c_str()) : sonst; };
		std::string z; for (const std::string &x : w) z += x + ' '; if (c != "sag" && c != "zaehl" && c != "konto") fprintf(f, "%u > %s\n", jetzt, z.c_str());
		if (c == "ort") { ort.x = zahl(1, 0); ort.y = zahl(2, 0); }
		else if (c == "suche")	// flachste freie Stelle: ort = Mitte eines Feldes mit halber Breite R, dann alles Neutrale dort weg
		{
			const Real r = zahl(1, 500); Region3D k; TheTerrainLogic->getExtent(&k); Real best = 1e9f; for (Real y = k.lo.y + r + 60; y <= k.hi.y - r - 60; y += 50) for (Real x = k.lo.x + r + 60; x <= k.hi.x - r - 60; x += 50) { Real lo = 1e9f, hi = -1e9f; Int schlecht = 0; for (Real v = y - r; v <= y + r; v += 40) for (Real u = x - r; u <= x + r; u += 40) { const Real h = TheTerrainLogic->getGroundHeight(u, v); lo = min(lo, h); hi = max(hi, h); if (TheTerrainLogic->isCliffCell(u, v) || TheTerrainLogic->isUnderwater(u, v)) ++schlecht; } const Real g = hi - lo + schlecht * 20; if (g < best) { best = g; ort.x = x; ort.y = y; } }
			std::vector<Object *> weg; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (fabs(o->getPosition()->x - ort.x) < r && fabs(o->getPosition()->y - ort.y) < r && std::find(sp.begin(), sp.end(), o->getControllingPlayer()) == sp.end()) weg.push_back(o); for (Object *o : weg) TheGameLogic->destroyObject(o); fprintf(f, "%u SUCHE %.0f %.0f Unebenheit %.1f, %d weg\n", jetzt, ort.x, ort.y, best, (int)weg.size());
		}
		else if (c == "lagernah")	// ort = naechstes Nachschublager
		{
			std::vector<Object *> o = echt(w[1]); Real best = 1e9f; Object *g = nullptr; for (Object *x = TheGameLogic->getFirstObject(); x; x = x->getNextObject()) if (x->isKindOf(KINDOF_SUPPLY_SOURCE) && !o.empty()) { const Real d = (Real)hypot(x->getPosition()->x - o[0]->getPosition()->x, x->getPosition()->y - o[0]->getPosition()->y); if (d < best) { best = d; g = x; } }
			if (g) { ort = *g->getPosition(); namen["lager"] = { g->getID() }; fprintf(f, "%u LAGER %s Abstand %.0f\n", jetzt, g->getTemplate()->getName().str(), best); }
		}
		else if (c == "geld") sp[atoi(w[1].c_str())]->getMoney()->deposit((UnsignedInt)zahl(2, 0), FALSE, FALSE);
		else if (c == "punkte") sp[atoi(w[1].c_str())]->addSciencePurchasePoints((Int)zahl(2, 0));
		else if (c == "rangp") sp[atoi(w[1].c_str())]->setRankLevel((Int)zahl(2, 1));
		else if (c == "sicht") ThePartitionManager->revealMapForPlayerPermanently(sp[0]->getPlayerIndex());
		else if (c == "bes") { Player *p = sp[atoi(w[1].c_str())]; p->setUnitsShouldHunt(FALSE, CMD_FROM_SCRIPT); p->getMoney()->withdraw(p->getMoney()->countMoney()); std::vector<Object *> weg; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == p && !o->isKindOf(KINDOF_COMMANDCENTER)) weg.push_back(o); for (Object *o : weg) TheGameLogic->destroyObject(o); for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == p) { Object *k = TheThingFactory->newObject(TheThingFactory->findTemplate("AmericaPowerPlant"), p->getDefaultTeam()); Coord3D q = *o->getPosition(); q.y += 220; q.z = TheTerrainLogic->getGroundHeight(q.x, q.y); k->setPosition(&q); break; } }
		else if (c == "tau") TheWritableGlobalData->m_weather = WEATHER_NORMAL;
		else if (c == "ortan") { std::vector<Object *> o = echt(w[1]); if (!o.empty()) { ort = *o[0]->getPosition(); ort.x += zahl(2, 0); ort.y += zahl(3, 0); } }
		else if (c == "schnee") TheWritableGlobalData->m_weather = WEATHER_SNOWY;
		else if (c == "neu") { const ThingTemplate *t = TheThingFactory->findTemplate(w[2].c_str()); if (!t) { fprintf(f, "%u FEHLT Vorlage %s\n", jetzt, w[2].c_str()); continue; } Object *o = TheThingFactory->newObject(t, sp[atoi(w[3].c_str())]->getDefaultTeam()); Coord3D p = stelle(w[4], w[5]); if (t->isKindOf(KINDOF_AIRCRAFT)) p.z += 70; o->setPosition(&p); o->setOrientation(zahl(6, 0) * PI / 180); if (o->isKindOf(KINDOF_STRUCTURE)) { TheTerrainLogic->flattenTerrain(o); TheAI->pathfinder()->addObjectToPathfindMap(o); } for (BehaviorModule **m = o->getBehaviorModules(); *m; ++m) if (CreateModuleInterface *k = (*m)->getCreate()) k->onBuildComplete(); namen[w[1]].push_back(o->getID()); }
		else if (c == "nimm") { Object *g = nullptr; Player *p = sp[(Int)zahl(3, 0)]; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->getName() == w[2].c_str() && o->getControllingPlayer() == p && !o->isEffectivelyDead() && (!g || o->getID() > g->getID())) g = o; if (g) { namen[w[1]] = { g->getID() }; sag(g, w[1]); } else fprintf(f, "%u FEHLT %s nicht auf der Karte\n", jetzt, w[2].c_str()); }
		else if (c == "rang") { for (Object *o : echt(w[1])) o->getExperienceTracker()->setVeterancyLevel((VeterancyLevel)(Int)zahl(2, 0)); }
		else if (c == "leben") { for (Object *o : echt(w[1])) { DamageInfo d; d.in.m_damageType = DAMAGE_UNRESISTABLE; d.in.m_deathType = DEATH_NORMAL; d.in.m_sourceID = INVALID_ID; d.in.m_amount = o->getBodyModule()->getHealth() - o->getBodyModule()->getMaxHealth() * zahl(2, 100) / 100; if (d.in.m_amount > 0) o->attemptDamage(&d); } }
		else if (c == "tot") { for (Object *o : echt(w[1])) o->kill(); }
		else if (c == "weg") { for (Object *o : echt(w[1])) TheGameLogic->destroyObject(o); }
		else if (c == "setz") { for (Object *o : echt(w[1])) { Coord3D p = stelle(w[2], w[3]); o->setPosition(&p); } }
		else if (c == "bau" || c == "linie")
		{
			const ThingTemplate *t = TheThingFactory->findTemplate(w[2].c_str()); std::vector<Object *> o = echt(w[1]); if (!t || o.empty()) { fprintf(f, "%u FEHLT %s\n", jetzt, z.c_str()); continue; }
			Coord3D p = stelle(w[3], w[4]); const Bool linie = c == "linie"; Coord3D q = linie ? stelle(w[5], w[6]) : p; const Real a = linie ? (Real)atan2(q.y - p.y, q.x - p.x) : zahl(5, 0) * PI / 180;
			fprintf(f, "%u BAU %s machbar %d Ort %d\n", jetzt, w[2].c_str(), (int)TheBuildAssistant->canMakeUnit(o[0], t), (int)TheBuildAssistant->isLocationLegalToBuild(&p, t, a, BuildAssistant::USE_QUICK_PATHFIND | BuildAssistant::TERRAIN_RESTRICTIONS | BuildAssistant::CLEAR_PATH | BuildAssistant::NO_OBJECT_OVERLAP | BuildAssistant::SHROUD_REVEALED, o[0], nullptr));
			Player *s = wahl(w[1]); GameMessage *m = msg(linie ? GameMessage::MSG_DOZER_CONSTRUCT_LINE : GameMessage::MSG_DOZER_CONSTRUCT, s); m->appendIntegerArgument(t->getTemplateID()); m->appendLocationArgument(p); m->appendRealArgument(a); if (linie) m->appendLocationArgument(q);
		}
		else if (c == "prod") { const ThingTemplate *t = TheThingFactory->findTemplate(w[2].c_str()); std::vector<Object *> o = echt(w[1]); if (!t || o.empty() || !o[0]->getProductionUpdateInterface()) { fprintf(f, "%u FEHLT %s\n", jetzt, z.c_str()); continue; } fprintf(f, "%u PROD %s machbar %d\n", jetzt, w[2].c_str(), (int)TheBuildAssistant->canMakeUnit(o[0], t)); Player *s = wahl(w[1]); GameMessage *m = msg(GameMessage::MSG_QUEUE_UNIT_CREATE, s); m->appendIntegerArgument(t->getTemplateID()); m->appendIntegerArgument(o[0]->getProductionUpdateInterface()->requestUniqueUnitID()); }
		else if (c == "forsch") { const UpgradeTemplate *t = TheUpgradeCenter->findUpgrade(w[2].c_str()); if (!t) { fprintf(f, "%u FEHLT %s\n", jetzt, w[2].c_str()); continue; } std::vector<Object *> o = echt(w[1]); fprintf(f, "%u FORSCH %s bezahlbar %d fertig %d Vorgang %d\n", jetzt, w[2].c_str(), (int)TheUpgradeCenter->canAffordUpgrade(sp[0], t), (int)sp[0]->hasUpgradeComplete(t), o.empty() ? -1 : o[0]->getProductionUpdateInterface() ? 1 : 0); Player *s = wahl(w[1]); GameMessage *m = msg(GameMessage::MSG_QUEUE_UPGRADE, s); m->appendObjectIDArgument(o.empty() ? INVALID_ID : o[0]->getID()); m->appendIntegerArgument(t->getUpgradeNameKey()); }
		else if (c == "fertig") { const UpgradeTemplate *t = TheUpgradeCenter->findUpgrade(w[1].c_str()); fprintf(f, "%u FERTIG %s %d\n", jetzt, w[1].c_str(), t ? (int)sp[0]->hasUpgradeComplete(t) : -1); }
		else if (c == "wissen") { const ScienceType t = TheScienceStore->getScienceFromInternalName(w[1].c_str()); fprintf(f, "%u WISSEN %s gibt %d kaufbar %d Punkte %d Rang %d\n", jetzt, w[1].c_str(), (int)t, (int)sp[0]->isCapableOfPurchasingScience(t), sp[0]->getSciencePurchasePoints(), sp[0]->getRankLevel()); msg(GameMessage::MSG_PURCHASE_SCIENCE, sp[0])->appendIntegerArgument(t); }
		else if (c == "bereit") { const SpecialPowerTemplate *t = TheSpecialPowerStore->findSpecialPowerTemplate(w[2].c_str()); for (Object *o : echt(w[1])) if (SpecialPowerModuleInterface *m = t ? o->getSpecialPowerModule(t) : nullptr) { m->setReadyFrame(jetzt); if (t->isSharedNSync()) o->getControllingPlayer()->expressSpecialPowerReadyFrame(t, jetzt); } else fprintf(f, "%u FEHLT Kraft %s\n", jetzt, w[2].c_str()); }
		else if (c == "kraft" || c == "kraftan")
		{
			const SpecialPowerTemplate *t = TheSpecialPowerStore->findSpecialPowerTemplate(w[2].c_str()); std::vector<Object *> o = echt(w[1]); SpecialPowerModuleInterface *pm = t && !o.empty() ? o[0]->getSpecialPowerModule(t) : nullptr; fprintf(f, "%u KRAFT %s Modul %d bereit %d\n", jetzt, w[2].c_str(), pm ? 1 : 0, pm ? (int)pm->isReady() : -1); if (!pm) continue; Player *s = wahl(w[1]);
			if (c == "kraft") { GameMessage *m = msg(GameMessage::MSG_DO_SPECIAL_POWER_AT_LOCATION, s); m->appendIntegerArgument(t->getID()); m->appendLocationArgument(stelle(w[3], w[4])); m->appendRealArgument(INVALID_ANGLE); m->appendObjectIDArgument(INVALID_ID); m->appendIntegerArgument(0); m->appendObjectIDArgument(o[0]->getID()); }
			else { std::vector<Object *> q = echt(w[3]); GameMessage *m = msg(GameMessage::MSG_DO_SPECIAL_POWER_AT_OBJECT, s); m->appendIntegerArgument(t->getID()); m->appendObjectIDArgument(q.empty() ? INVALID_ID : q[0]->getID()); m->appendIntegerArgument(0); m->appendObjectIDArgument(o[0]->getID()); }
		}
		else if (c == "greif" || c == "rein" || c == "dock") { std::vector<Object *> q = echt(w[2]); if (q.empty()) { fprintf(f, "%u FEHLT Ziel %s\n", jetzt, w[2].c_str()); continue; } Player *s = wahl(w[1]); GameMessage *m = msg(c == "greif" ? GameMessage::MSG_DO_ATTACK_OBJECT : c == "rein" ? GameMessage::MSG_ENTER : GameMessage::MSG_DOCK, s); if (c == "rein") m->appendObjectIDArgument(INVALID_ID); m->appendObjectIDArgument(q[0]->getID()); }
		else if (c == "lauf" || c == "marsch") { Player *s = wahl(w[1]); msg(c == "lauf" ? GameMessage::MSG_DO_MOVETO : GameMessage::MSG_DO_ATTACKMOVETO, s)->appendLocationArgument(stelle(w[2], w[3])); }
		else if (c == "raus") msg(GameMessage::MSG_EVACUATE, wahl(w[1]));
		else if (c == "halt") msg(GameMessage::MSG_DO_STOP, wahl(w[1]));
		else if (c == "sag") { for (size_t i = 1; i < n; ++i) { std::vector<Object *> o = echt(w[i]); if (o.empty()) fprintf(f, "%u SAG %s TOT\n", jetzt, w[i].c_str()); for (Object *x : o) sag(x, w[i]); } }
		else if (c == "zaehl") { Int a = 0, b = 0; Player *p = sp[(Int)zahl(2, 0)]; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->getName() == w[1].c_str() && o->getControllingPlayer() == p && !o->isEffectivelyDead()) ++(o->testStatus(OBJECT_STATUS_UNDER_CONSTRUCTION) ? b : a); fprintf(f, "%u ZAEHL %s %d fertig %d im Bau\n", jetzt, w[1].c_str(), a, b); }
		else if (c == "konto") { Player *p = sp[(Int)zahl(1, 0)]; fprintf(f, "%u KONTO Geld %u Strom %d/%d Rang %d Punkte %d\n", jetzt, p->getMoney()->countMoney(), p->getEnergy()->getProduction(), p->getEnergy()->getConsumption(), p->getRankLevel(), p->getSciencePurchasePoints()); }
		else if (c == "waehl") { if (TheInGameUI) { TheInGameUI->deselectAllDrawables(); for (size_t i = 1; i < n; ++i) for (Object *o : echt(w[i])) if (o->getDrawable()) TheInGameUI->selectDrawable(o->getDrawable()); } }
		else if (c == "kam") { folge.clear(); size_t i = 2; Coord3D p = ort; if (w[1] == "-") { p = stelle(w[2], w[3]); i = 4; } else { std::vector<Object *> o = echt(w[1]); if (!o.empty()) p = *o[0]->getPosition(); } TheTacticalView->lookAt(&p); TheTacticalView->setAngle(zahl(i + 1, 0) * PI / 180); TheTacticalView->setZoom(zahl(i, 0.5f)); if (i + 2 < n) TheTacticalView->setPitch(zahl(i + 2, 0) * PI / 180); }
		else if (c == "folge") folge = n > 1 ? w[1] : "";
		else if (c == "foto") { if (zhFoto) zhFoto(w[1].c_str()); }
		else if (c == "film") { folge = w[1]; film = w[2]; filmSchritt = atoi(w[3].c_str()); filmRest = atoi(w[4].c_str()); filmZoom = zahl(5, 0.5f); filmNr = 0; }
		else if (c == "speicher") { SaveResult r = TheGameState->saveGame(AsciiString(w[1].c_str()), UnicodeString(L"Pruefung"), SAVE_FILE_TYPE_NORMAL); fprintf(f, "%u SPEICHER %d\n", jetzt, (int)r.saveCode); }
		else if (c == "ende") { fprintf(f, "%u ENDE\n", jetzt); TheGameEngine->setQuitting(TRUE); }
		else fprintf(f, "%u UNBEKANNT %s\n", jetzt, z.c_str());
	}
	if (!folge.empty() && folge != "-") { std::vector<Object *> o = echt(folge); if (!o.empty()) TheTacticalView->lookAt(o[0]->getPosition()); if (filmRest) TheTacticalView->setZoom(filmZoom); }
	if (filmRest && jetzt % filmSchritt == 0) { char t[128]; sprintf(t, "%s-%03d", film.c_str(), filmNr++); if (zhFoto) zhFoto(t); --filmRest; }
}
'''
ed(G + 'GameLogic/System/GameLogic.cpp', ('static void zhArena() // TEST-ONLY\n', CODE + 'static void zhArena() // TEST-ONLY\n'), ('	if (aodLogik) aodLogik(); // TEST-ONLY\n', '	if (aodLogik) aodLogik(); zhDreh(); // TEST-ONLY\n'))
ed('Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp', ('	if (TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())\n	{\n		static Int k = 0; if (TheGameLogic->getFrame() < 60) return;\n', '	if (getenv("ZH_DREH")) { zhFoto = [](const char *t) { aodBild = t; }; if (TheGameLogic->isInGame() && !aodBild.empty()) { bild(aodBild.c_str()); aodBild.clear(); } return; }\n	if (TheGameLogic->isInGame() && !TheGameLogic->isInShellGame())\n	{\n		static Int k = 0; if (TheGameLogic->getFrame() < 60) return;\n'), ('void (*aodLogik)() = nullptr;', 'extern void (*zhFoto)(const char *name); void (*aodLogik)() = nullptr;'))
ed(G + 'Common/GameEngine.cpp', ('s.setPlayerTemplate(PLAYERTEMPLATE_OBSERVER); TheSkirmishGameInfo->setSlot(0, s);', 'const char *mensch = getenv("ZH_KI_MENSCH"); s.setPlayerTemplate(PLAYERTEMPLATE_OBSERVER); if (mensch) { AsciiString mn; mn.format("Faction%s", mensch); s.setPlayerTemplate(ThePlayerTemplateStore->getTemplateNumByName(mn)); s.setStartPos(0); s.setColor(0); } TheSkirmishGameInfo->setSlot(0, s);'),
   ('c.setStartPos(n - 1); c.setColor(n - 1);', 'c.setStartPos(mensch ? n : n - 1); c.setColor(mensch ? n : n - 1);'))
print('Drehbuch ok')
ed(G + 'GameLogic/ScriptEngine/VictoryConditions.cpp', ('void VictoryConditions::update()\n{\n', 'void VictoryConditions::update()\n{\n	if (getenv("ZH_DREH")) return; // TEST-ONLY: niemand gewinnt\n'))
ed(G + 'Common/RTS/Player.cpp', ('void Player::killPlayer()\n{\n', 'void Player::killPlayer()\n{\n	if (getenv("ZH_DREH")) return; // TEST-ONLY\n'))
