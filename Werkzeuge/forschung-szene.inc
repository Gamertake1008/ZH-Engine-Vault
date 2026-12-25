// TEST-ONLY Pruefszene Forschung
#include "GameLogic/TerrainLogic.h"
#include "GameLogic/Module/BodyModule.h"
#include "GameLogic/Module/AIUpdate.h"
#include "GameLogic/Module/ProductionUpdate.h"
#include "GameLogic/Module/SpecialPowerModule.h"
#include "GameLogic/Module/CreateModule.h"
#include "GameLogic/Module/OCLSpecialPower.h"
#include "GameLogic/Damage.h"
#include "GameLogic/Weapon.h"
#include "GameLogic/Locomotor.h"
#include "Common/SpecialPower.h"
#include "Common/Science.h"
#include "Common/Upgrade.h"
#include "Common/Energy.h"
#include "Common/Money.h"
#include "Common/ThingTemplate.h"
#include "GameClient/View.h"
#include "GameClient/ControlBar.h"
#include "GameClient/GameText.h"
#include "GameClient/GameWindowManager.h"
#include "GameClient/Display.h"
#include "GameClient/InGameUI.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
static void foUpdate()
{
	static const char *out = getenv("ZH_FORSCHUNG");
	if (!out || !TheGameLogic->isInGame() || TheGameLogic->isInShellGame() || ThePlayerList->getPlayerCount() < 3) return;
	const UnsignedInt b = TheGameLogic->getFrame(); static const Int weg = atoi(getenv("ZH_WEG"));
	static FILE *f = nullptr; static Player *a = nullptr, *g = nullptr; static Bool fertig = FALSE; if (fertig) return;
	auto tt = [&](const char *n) { AsciiString s; s.format("JudgementMercer%s", n); return TheThingFactory->findTemplate(s, FALSE); };
	if (!f)
	{
		f = fopen(out, "w"); setvbuf(f, nullptr, _IONBF, 0);
		for (Int i = 0; i < ThePlayerList->getPlayerCount(); ++i) { Player *q = ThePlayerList->getNthPlayer(i); if (q->getSide() != "AmericaMercerGeneral") continue; if (!a) a = q; else if (!g) g = q; }
		if (!a || !g) { fprintf(f, "Spieler fehlt\n"); fertig = TRUE; TheGameEngine->setQuitting(TRUE); return; }
		fprintf(f, "Baum %s, Punkte %d\n", a->getResearchTree() ? a->getResearchTree()->m_name.str() : "FEHLT", a->getSciencePurchasePoints());
	}
	const Coord3D m = *TheTerrainLogic->getWaypointByName(AsciiString("Player_1_Start"))->getLocation();
	auto neu = [&](const ThingTemplate *t, Player *p, Real x, Real y, Bool gebaut) { Object *o = TheThingFactory->newObject(t, p->getDefaultTeam()); Coord3D q; q.set(m.x + x, m.y + y, TheTerrainLogic->getGroundHeight(m.x + x, m.y + y)); o->setPosition(&q);
		if (gebaut) { for (BehaviorModule **k = o->getBehaviorModules(); *k; ++k) if (CreateModuleInterface *c = (*k)->getCreate()) c->onBuildComplete(); p->onUnitCreated(o, o); } return o; };
	auto zahl = [&](const char *n, Player *p) { const ThingTemplate *t = tt(n); Int z = 0; for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate()->isEquivalentTo(t) && o->getTemplate() == t && (!p || o->getControllingPlayer() == p) && !o->isEffectivelyDead()) ++z; return z; };
	auto finde = [&](ObjectID i) { return TheGameLogic->findObjectByID(i); };
	auto leben = [&](ObjectID i) { Object *o = finde(i); return o && !o->isEffectivelyDead() ? o->getBodyModule()->getHealth() : -1.0f; };
	auto hau = [&](Object *o, Real menge, Object *wer) { if (!o) return; DamageInfo d; d.in.m_amount = menge; d.in.m_damageType = DAMAGE_EXPLOSION; d.in.m_deathType = DEATH_NORMAL; if (wer) { d.in.m_sourceID = wer->getID(); d.in.m_sourcePlayerMask = wer->getControllingPlayer()->getPlayerMask(); } o->attemptDamage(&d); };
	auto tempo = [&](Object *o) { WeaponBonus w; if (TheGlobalData->m_weaponBonusSet) TheGlobalData->m_weaponBonusSet->appendBonuses(o->getWeaponBonusCondition(), w); return REAL_TO_INT(w.getField(WeaponBonus::RATE_OF_FIRE) * 100.0f + 0.5f); };
	static ObjectID zentrale, stein, feindhaus, feindlager; static std::vector<ObjectID> eigene, feinde; static UnsignedInt geld;
	auto werte = [&](const char *was)
	{
		fprintf(f, "---- %s\n", was);
		for (const char *n : { "Vanguard", "Phantom", "Titan", "Cyborg", "Ghost", "Zecke", "Atlas", "Goliath", "Hornisse", "Fressdrohne", "Raptor", "Bomber", "Artillerie", "RailgunTurm", "PhalanxTurm", "Reaktor", "Kaserne", "Zentrale", "Kuppelgenerator" })
		{
			const ThingTemplate *t = tt(n); fprintf(f, "%-16s Preis %5d Zeit %5d", n, t->calcCostToBuild(a), t->calcTimeToBuild(a));
			static const struct { ResearchEffectType e; const char *n; } E[] = { { RESEARCH_DAMAGE, "Schaden" }, { RESEARCH_RANGE, "Reichweite" }, { RESEARCH_RATE_OF_FIRE, "Tempo" }, { RESEARCH_ARMOR, "Panzer" }, { RESEARCH_HEAL, "Heilt" }, { RESEARCH_PIERCE, "Durch" }, { RESEARCH_DAMAGE_STRUCTURE, "Haus" }, { RESEARCH_KILL_HEAL, "Jagd" }, { RESEARCH_VETERAN, "Rang" }, { RESEARCH_STOMP, "Stampf" }, { RESEARCH_SHIELD, "Schild" }, { RESEARCH_TAKEOVER_TIME, "Hackzeit" }, { RESEARCH_TAKEOVER_TARGETS, "Hackziele" }, { RESEARCH_LATCH_TIME, "Klammer" }, { RESEARCH_STEALTH_DELAY, "Tarnung" }, { RESEARCH_DOME_TIME, "Kuppelzeit" }, { RESEARCH_REBUILD_COST, "Neubau" } };
			for (const auto& e : E) { const Real w = a->getResearchBonus(e.e, t); if (w != 0) fprintf(f, " %s %.3g", e.n, w); }
			fprintf(f, "\n");
		}
		fprintf(f, "Spieler: Punkte %d ausgegeben %d Geldtakt %.3g Lieferung %.3g Punkttempo %.3g Farm %.3g Kopfgeld %.3g Aufruestung %.3g Notstrom %.3g EMP %.3g Warten %.3g Laden %.3g Schild eingebaut %.3g\n", a->getSciencePurchasePoints(), a->getResearchPointsSpent(),
			a->getResearchBonus(RESEARCH_PASSIVE_INCOME, nullptr), a->getResearchBonus(RESEARCH_INCOME, nullptr), a->getResearchBonus(RESEARCH_POINT_SPEED, nullptr), a->getResearchBonus(RESEARCH_POWER_INCOME, nullptr), a->getResearchBonus(RESEARCH_BOUNTY, nullptr), a->getResearchBonus(RESEARCH_UPGRADE_COST, nullptr), a->getResearchBonus(RESEARCH_SHIELD_RESERVE, nullptr), a->getResearchBonus(RESEARCH_SHIELD_EMP, nullptr), a->getResearchBonus(RESEARCH_SHIELD_DELAY, nullptr), a->getResearchBonus(RESEARCH_SHIELD_RECHARGE, nullptr), a->getResearchBonus(RESEARCH_SHIELD_BUILT_IN, nullptr));
	};
	auto kaufe = [&](Int seite)
	{
		Int n = 0, runde = 1; while (runde) { runde = 0; for (const AsciiString& s : TheScienceStore->friend_getScienceNames()) { const ScienceType t = TheScienceStore->getScienceFromInternalName(s); const ScienceResearch *r = TheScienceStore->getResearch(t); if (!r || !(r->m_tree == "Mercer") || r->m_page != seite || a->hasScience(t)) continue; if (a->attemptToPurchaseScience(t)) { ++n; ++runde; } } }
		fprintf(f, "Seite %d: %d gekauft\n", seite, n);
		for (const AsciiString& s : TheScienceStore->friend_getScienceNames()) { const ScienceType t = TheScienceStore->getScienceFromInternalName(s); const ScienceResearch *r = TheScienceStore->getResearch(t); if (r && r->m_tree == "Mercer" && r->m_page == seite && !a->hasScience(t)) fprintf(f, "  NICHT kaufbar %s\n", s.str()); }
	};
	auto zeige = [&](Real x, Real y) { if (getenv("ZH_FSCHAU")) { Coord3D q; q.set(m.x + x, m.y + y, 0); TheTacticalView->lookAt(&q); } };
	if (b == 10)
	{
		a->getMoney()->deposit(50000); g->getMoney()->deposit(20000); for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate() == tt("Zentrale") && o->getControllingPlayer() == a) zentrale = o->getID();
		for (Int k = 0; k < 10; ++k) neu(tt("Reaktor"), a, -500.0f + 70 * (k % 5), -330.0f - 90 * (k / 5), TRUE);
		werte("ohne Forschung"); a->addSciencePurchasePoints(200);
	}
	static const Bool foto = getenv("ZH_FFOTO") != nullptr;		// Bilder vom Fenster und von der Leiste, sonst nichts
	if (foto)
	{
		auto klick = [&](Int x, Int y) { const Real k = min(TheDisplay->getWidth() / 1600.0f, TheDisplay->getHeight() / 900.0f); const Int sx = REAL_TO_INT((10 + x) * k), sy = REAL_TO_INT((10 + y) * k); if (GameWindow *w = TheWindowManager->getWindowUnderCursor(sx, sy)) TheWindowManager->winSendInputMsg(w, GWM_LEFT_UP, SHORTTOLONG(sx, sy), 0); };
		if (b == 90) { a->setRankLevel(5); kaufe(0); } if (b == 100) TheControlBar->showPurchaseScience();
		for (Int i = 0; i < 3; ++i) if (b == 112 + 10u * i) klick(14 + 176 * (2 + i) + 60, 45);
		if (b == 142) { TheControlBar->hidePurchaseScience(); kaufe(weg); TheControlBar->showPurchaseScience(); }
		if (b == 152) { TheControlBar->hidePurchaseScience(); TheInGameUI->deselectAllDrawables(); TheInGameUI->selectDrawable(finde(zentrale)->getDrawable()); }
		if (b == 156) { ProductionUpdateInterface *pu = finde(zentrale)->getProductionUpdateInterface(); pu->queueCreateUnit(tt("Bulldozer"), pu->requestUniqueUnitID()); }
		if (b == 176) { extern void JudgementOberflaecheOpen( WindowLayout * ); JudgementOberflaecheOpen(nullptr); }		// Optionsseite Oberflaeche
		if (b == 185) { fertig = TRUE; fclose(f); TheGameEngine->setQuitting(TRUE); } return;
	}
	if (b == 20) { kaufe(0); werte("nach den Grundlagen"); }
	if (b == 25) { kaufe(weg); werte("nach dem Weg"); }
	const Real X = 330, Y = 40;		// Schauplatz neben der Basis
	if (b == 26) zeige(X, Y);
	if (getenv("ZH_FAUSWAHL"))		// Mehrfachauswahl rechts in der Leiste: Bilder 50 (6 Arten), 75 (nach Klick auf Kachel 2), 95 (3 Arten), 120 (Kachel 1 herausgenommen)
	{
		static std::vector<ObjectID> alle;
		auto nimm = [&](Int arten) { TheInGameUI->deselectAllDrawables(); GameMessage *n = TheMessageStream->appendMessage(GameMessage::MSG_CREATE_SELECTED_GROUP); n->appendBooleanArgument(TRUE); std::vector<const ThingTemplate *> t; for (ObjectID i : alle) { Object *o = finde(i); if (std::find(t.begin(), t.end(), o->getTemplate()) == t.end()) t.push_back(o->getTemplate()); if ((Int)t.size() > arten) break; n->appendObjectIDArgument(i); TheInGameUI->selectDrawable(o->getDrawable()); } };
		auto kachel = [&](Int i) { std::vector<SelectedKind> k; TheControlBar->getSelectedKinds(k); GameWindow *w = TheWindowManager->winGetWindowFromId(nullptr, TheNameKeyGenerator->nameToKey("ControlBar.wnd:RightHUD")); IRegion2D r[MAX_SELECTED_KINDS]; const Int n = ControlBar::getSelectedKindTiles(w, (Int)k.size(), r); fprintf(f, "Auswahl: %d Arten, %d Kacheln\n", (Int)k.size(), n); if (i >= n) return; const Int x = (r[i].lo.x + r[i].hi.x) / 2, y = (r[i].lo.y + r[i].hi.y) / 2; GameWindow *u = TheWindowManager->getWindowUnderCursor(x, y); fprintf(f, "Klick trifft %s\n", u == w ? "die Kacheln" : "ETWAS ANDERES"); if (u) { TheWindowManager->winSendInputMsg(u, GWM_LEFT_DOWN, SHORTTOLONG(x, y), 0); TheWindowManager->winSendInputMsg(u, GWM_LEFT_UP, SHORTTOLONG(x, y), 0); } };
		auto stand = [&]() { VecObjectID v; if (AIGroupPtr gr = TheAI->createGroup()) { a->getCurrentSelectionAsAIGroup(gr.Peek()); v = gr->getAllIDs(); } fprintf(f, "Bild %u: Anzeige %d, Spiellogik %d ausgewaehlt\n", b, TheInGameUI->getSelectCount(), (Int)v.size()); };
		static const struct { const char *n; Int z; } E[] = { { "Vanguard", 3 }, { "Titan", 2 }, { "Cyborg", 12 }, { "Goliath", 1 }, { "Hornisse", 4 }, { "Artillerie", 2 } };
		if (b == 12) { Int r = 0; for (const auto &e : E) { for (Int i = 0; i < e.z; ++i) { Object *o = neu(tt(e.n), a, 200.0f + 25 * i, -120.0f + 45 * r, TRUE); alle.push_back(o->getID()); if (r == 1) hau(o, o->getBodyModule()->getHealth() * 0.6f, nullptr); if (r == 3) hau(o, o->getBodyModule()->getHealth() * 0.8f, nullptr); } ++r; } zeige(330, 0); }
		if (getenv("ZH_FBAU"))		// Bau-Uebersicht oben: Bild 90, nach Klick auf Kachel 2 Bild 110, nach zweitem Klick 130
		{
			static ObjectID ka, wf;
			if (b == 30) { ka = neu(tt("Kaserne"), a, 300, 150, TRUE)->getID(); wf = neu(tt("Waffenfabrik"), a, 550, 150, TRUE)->getID(); }
			auto baue = [&](ObjectID i, const char *n, Int z) { ProductionUpdateInterface *pu = finde(i)->getProductionUpdateInterface(); for (Int k = 0; k < z; ++k) pu->queueCreateUnit(tt(n), pu->requestUniqueUnitID()); };
			if (b == 35) { baue(zentrale, "Bulldozer", 1); baue(ka, "Cyborg", 5); baue(wf, "Vanguard", 2); Object *s = neu(tt("Reaktor"), a, 700, -100, FALSE); s->setStatus(MAKE_OBJECT_STATUS_MASK(OBJECT_STATUS_UNDER_CONSTRUCTION)); s->setConstructionPercent(37.0f); if (getenv("ZH_FVIELE")) for (Int k = 0; k < 7; ++k) { Object *v = neu(tt("Reaktor"), a, 700.0f + 90 * k, -300, FALSE); v->setStatus(MAKE_OBJECT_STATUS_MASK(OBJECT_STATUS_UNDER_CONSTRUCTION)); v->setConstructionPercent(10.0f * k); } }
			if (b == 100 || b == 120) { const Int h = TheDisplay->getHeight() * 28 / 600, x = TheDisplay->getWidth() / 2 - h * 4 / 3 * 2 + h * 4 / 3 * 3 / 2, y = h / 2; GameWindow *u = TheWindowManager->getWindowUnderCursor(x, y); fprintf(f, "Bauleiste unter der Maus: %d\n", (Int)(u != nullptr)); if (u) TheWindowManager->winSendInputMsg(u, GWM_LEFT_UP, SHORTTOLONG(x, y), 0); }
			if (b == 134 && getenv("ZH_FSEITE")) { extern void JudgementOberflaecheOpen(WindowLayout *); JudgementOberflaecheOpen(TheShell->getOptionsLayout(TRUE)); }	// Optionsseite "Oberflaeche", Bild 139
			if (b == 108) stand(); if (b == 140) fertig = TRUE; if (b < 142) return;
		}
		if (getenv("ZH_FSTERBEN"))		// Ausgewaehlte sterben nach und nach (Bild 90), dann Partie beenden und zurueck ins Menue (Bild 131)
		{
			if (b == 30) { nimm(6); TheMessageStream->appendMessage(GameMessage::MSG_META_CREATE_TEAM5); }
			if (b >= 50 && b < 50 + 4 * alle.size() && b % 4 == 2) if (Object *o = finde(alle[(b - 50) / 4])) { if (b % 8 == 2) hau(o, 99999.0f, nullptr); else TheGameLogic->destroyObject(o); }
			if (b == 90 || b == 128 || b == 160) { stand(); fflush(f); }
			if (b == 180) { fprintf(f, "Partie wird beendet\n"); fflush(f); TheMessageStream->appendMessage(GameMessage::MSG_CLEAR_GAME_DATA); }
			return;
		}
		if (getenv("ZH_FHINWEIS")) { if (b == 30) { nimm(6); TheMessageStream->appendMessage(GameMessage::MSG_META_CREATE_TEAM2); } const Bool links = b >= 120; const Int mx = links ? 20 : TheDisplay->getWidth() * 660 / 800, my = links ? TheDisplay->getHeight() * 390 / 600 : TheDisplay->getHeight() * 500 / 600; if (b > 40) { TheMouse->setPosition(mx, my); TheMouse->setCursorTooltipDelay(0); } if (b == 200) fertig = TRUE; if (b < 202) return; }		// Hinweistexte: Bilder 110 (Kachel) und 190 (Gruppe)
		if (b == 30) nimm(6); if (b == 55) stand(); if (b == 60) kachel(1); if (b == 72) stand();
		if (b == 80) nimm(3); if (b == 100) { TheInGameUI->setPreferSelectionMode(TRUE); kachel(0); TheInGameUI->setPreferSelectionMode(FALSE); } if (b == 115) stand();
		if (b == 122) { nimm(6); TheMessageStream->appendMessage(GameMessage::MSG_META_CREATE_TEAM1); } if (b == 126) { nimm(2); TheMessageStream->appendMessage(GameMessage::MSG_META_CREATE_TEAM3); } if (b == 130) { nimm(1); TheMessageStream->appendMessage(GameMessage::MSG_META_CREATE_TEAM0); }
		if (b == 136) { TheInGameUI->deselectAllDrawables(); Object *o = finde(alle[3]); TheInGameUI->selectDrawable(o->getDrawable()); }		// Bild 145: ein Titan, Lebenspunkte; links die Gruppen
		if (b == 150) { const Int x = 10, y = TheDisplay->getHeight() * 404 / 600 - TheDisplay->getHeight() * 28 / 600 * 3 / 2; GameWindow *u = TheWindowManager->getWindowUnderCursor(x, y); fprintf(f, "Gruppenleiste unter der Maus: %d\n", (Int)(u != nullptr)); if (u) TheWindowManager->winSendInputMsg(u, GWM_LEFT_UP, SHORTTOLONG(x, y), 0); } if (b == 160) stand();		// zweite Kachel von unten: Gruppe 3
		if (b == 170) fertig = TRUE; if (b < 172) return;
	}
	if (getenv("ZH_FKLICK"))		// Schienenschlag mit zwei echten Klicks (Anteile der Bildbreite und -hoehe: x1,y1,x2,y2)
	{
		Real k[4] = {}; sscanf(getenv("ZH_FKLICK"), "%f,%f,%f,%f", k, k + 1, k + 2, k + 3);
		auto klick = [&](Real x, Real y) { IRegion2D r; r.lo.x = r.hi.x = REAL_TO_INT(x * TheDisplay->getWidth()); r.lo.y = r.hi.y = REAL_TO_INT(y * TheDisplay->getHeight()); GameMessage *n = TheMessageStream->appendMessage(GameMessage::MSG_MOUSE_LEFT_CLICK); n->appendPixelRegionArgument(r); n->appendIntegerArgument(0); };
		if (b == 28) { TheInGameUI->deselectAllDrawables(); TheInGameUI->selectDrawable(finde(zentrale)->getDrawable()); const SpecialPowerTemplate *sp = TheSpecialPowerStore->findSpecialPowerTemplate("JudgementMercerSchienenschlag"); finde(zentrale)->getSpecialPowerModule(sp)->setReadyFrame(b); }
		if (b == 32) TheInGameUI->setGUICommand(TheControlBar->findCommandButton("Command_JudgementMercerSchienenschlagLeiste"));
		if (b >= 32 && b < 44) TheMouse->setPosition(REAL_TO_INT((b < 36 ? k[0] : k[2]) * TheDisplay->getWidth()), REAL_TO_INT((b < 36 ? k[1] : k[3]) * TheDisplay->getHeight()));
		if (b == 36) klick(k[0], k[1]); if (b == 44) klick(k[2], k[3]);
		if (b == 60) { const SpecialPowerTemplate *sp = TheSpecialPowerStore->findSpecialPowerTemplate("JudgementMercerSchienenschlag"); fprintf(f, "Klicktest: ausgeloest %d\n", (Int)!finde(zentrale)->getSpecialPowerModule(sp)->isReady()); }
		if (b == 260) fertig = TRUE; if (b < 262) return;
	}
	auto kraft = [&](const char *n, Real x, Real y, Object *ziel)
	{
		const SpecialPowerTemplate *sp = TheSpecialPowerStore->findSpecialPowerTemplate(n); Object *z = finde(zentrale); SpecialPowerModuleInterface *s = sp && z ? z->getSpecialPowerModule(sp) : nullptr;
		if (!s) { fprintf(f, "%u %s FEHLT\n", b, n); return; }
		s->setReadyFrame(b); const Bool bereit = s->isReady(); Coord3D q; q.set(m.x + x, m.y + y, TheTerrainLogic->getGroundHeight(m.x + x, m.y + y));
		if (ziel) z->doSpecialPowerAtObject(sp, ziel, 0, FALSE); else if (x == 9999) z->doSpecialPower(sp, 0, FALSE); else z->doSpecialPowerAtLocation(sp, &q, 0, 0, FALSE);
		fprintf(f, "%u %s ausgeloest: bereit %d, danach %d\n", b, n, bereit, s->isReady());
	};
	auto raeume = [&]() { for (auto *v : { &eigene, &feinde }) { for (ObjectID i : *v) if (Object *o = finde(i)) TheGameLogic->destroyObject(o); v->clear(); } };
	auto stell = [&](const char *n, Player *p, Real x, Real y) { Object *o = neu(TheThingFactory->findTemplate(n), p, X + x, Y + y, TRUE); if (o->getAIUpdateInterface()) o->getAIUpdateInterface()->setAttitude(ATTITUDE_SLEEP); (p == a ? eigene : feinde).push_back(o->getID()); return o; };
	auto liste = [&](const char *was, std::vector<ObjectID>& v) { fprintf(f, "%u %s:", b, was); for (ObjectID i : v) { Object *o = finde(i); if (!o || o->isEffectivelyDead()) { fprintf(f, " tot"); continue; } BodyModuleInterface *k = o->getBodyModule(); fprintf(f, " %.0f/%.0f", k->getHealth(), k->getMaxHealth()); if (k->getMaxShield() > 0) fprintf(f, "+%.0f/%.0f", k->getShield(), k->getMaxShield()); if (o->isDisabled()) fprintf(f, "L"); if (o->testStatus(OBJECT_STATUS_STEALTHED)) fprintf(f, "T"); } fprintf(f, "\n"); };
	#define BEI(n) if (b == (n))
	if (weg == 1)
	{
		BEI(30) { stell("JudgementMercerVanguard", a, 0, 0); stell("JudgementMercerAtlas", a, 60, 0); stell("JudgementMercerTitan", a, 0, 60); stell("JudgementMercerCyborg", a, 40, 60); for (ObjectID i : eigene) { Object *o = finde(i); fprintf(f, "%s Rang %d Waffe %s\n", o->getTemplate()->getName().str(), (Int)o->getVeterancyLevel(), o->getCurrentWeapon() ? o->getCurrentWeapon()->getName().str() : "-"); } }
		BEI(35) { kraft("JudgementMercerFeuerleitung", X, Y, nullptr); }
		BEI(45) { for (ObjectID i : eigene) if (Object *o = finde(i)) fprintf(f, "%u %s Feuerleitung %d Tempo %d %%\n", b, o->getTemplate()->getName().str(), (Int)o->testWeaponBonusCondition(WEAPONBONUSCONDITION_FIRE_CONTROL), tempo(o)); }
		BEI(50) { Object *o = finde(eigene[0]); o->getBodyModule()->setInitialHealth(50); Object *r = stell("GLATankScorpion", g, 0, 150); hau(r, 9999, o); liste("Jagdheilung (Vanguard war bei halbem Leben)", eigene); feinde.clear(); }
		BEI(700) { for (ObjectID i : eigene) if (Object *o = finde(i)) fprintf(f, "%u danach %d, Tempo %d %%\n", b, (Int)o->testWeaponBonusCondition(WEAPONBONUSCONDITION_FIRE_CONTROL), tempo(o)); }
		// Bebenschritt: der Atlas geht an Infanterie vorbei
		BEI(710) { for (Int k = 0; k < 4; ++k) stell("GLAInfantryRebel", g, 90.0f + 25 * k, 22); liste("Rebellen vor dem Beben", feinde); Coord3D q; q.set(m.x + X + 200, m.y + Y, 0); finde(eigene[1])->getAIUpdateInterface()->aiMoveToPosition(&q, CMD_FROM_AI); }
		BEI(1000) { liste("Rebellen nach dem Beben", feinde); raeume(); }
		BEI(1010) { for (Int k = 0; k < 7; ++k) stell("GLATankScorpion", g, -90.0f + 30 * k, 0); for (ObjectID i : feinde) finde(i)->getBodyModule()->setMaxHealth(3000, FULLY_HEAL); liste("vor dem Schienenschlag", feinde); Coord3D q; q.set(m.x + X + 100, m.y + Y, 0); OCLSpecialPower::setPendingExtraTargets(&q, 1); kraft("JudgementMercerSchienenschlag", X - 90, Y, nullptr); }
		BEI(1200) { liste("nach dem Schienenschlag", feinde); raeume(); }
		BEI(1210) { for (Int r = -1; r <= 1; ++r) for (Int k = 0; k < 4; ++k) stell("GLATankScorpion", g, -90.0f + 50 * k, 45.0f * r); for (ObjectID i : feinde) finde(i)->getBodyModule()->setMaxHealth(3000, FULLY_HEAL); Coord3D q; q.set(m.x + X + 100, m.y + Y, 0); OCLSpecialPower::setPendingExtraTargets(&q, 1); kraft("JudgementMercerOrbitalbatterie", X - 90, Y, nullptr); }
		BEI(1600) { liste("nach der Orbitalbatterie", feinde); raeume(); fprintf(f, "Vanguard %d Titan %d\n", zahl("Vanguard", a), zahl("Titan", a)); kraft("JudgementMercerPanzerabwurf", X, Y, nullptr); }
		BEI(1700) { fprintf(f, "%u Kapseln in der Luft %d\n", b, zahl("Panzerkapsel", nullptr)); }
		if (b > 1700 && b < 2400 && b % 100 == 0) fprintf(f, "%u Panzerkapseln %d, offen %d, Vanguard %d\n", b, zahl("Panzerkapsel", nullptr), zahl("PanzerkapselOffen", nullptr), zahl("Vanguard", a));
		BEI(2400) { kraft("JudgementExosuitAbwurf", X, Y, nullptr); }
		BEI(3200) { fprintf(f, "%u Vanguard %d Titan %d\n", b, zahl("Vanguard", a), zahl("Titan", a)); fertig = TRUE; }
	}
	if (weg == 2)
	{
		BEI(30) { stell("JudgementMercerVanguard", a, 0, 0); stell("JudgementMercerPhantom", a, 40, 0); stell("JudgementMercerGoliath", a, 90, 0); stell("JudgementMercerCyborg", a, 0, 40); liste("neu gebaut (Soforthuelle)", eigene); const UpgradeTemplate *u = TheUpgradeCenter->findUpgrade("Upgrade_JudgementMercerSchild"); fprintf(f, "Schildpreis %d\n", u->calcCostToBuild(a)); }
		BEI(200) { liste("geladen", eigene); for (ObjectID i : eigene) { Object *o = finde(i); hau(o, o->getBodyModule()->getShield() * 0.9f, nullptr); } liste("getroffen", eigene); kraft("JudgementMercerNotladung", X, Y, nullptr); liste("nach der Notladung", eigene); }
		BEI(210) { stell("GLAInfantryRebel", g, 20, 0); stell("GLAInfantryRebel", g, 0, -25); stell("GLAInfantryRebel", g, -70, 0); liste("Rebellen vor dem Rueckschlag", feinde); }
		BEI(213) { Object *o = finde(eigene[0]); hau(o, o->getBodyModule()->getShield() * 1.3f, nullptr); }
		BEI(215) { liste("Rebellen danach", feinde); liste("eigene", eigene); for (ObjectID i : eigene) if (Object *o = finde(i)) { o->getBodyModule()->setInitialHealth(20); } liste("vor der Nanitenwolke", eigene); kraft("JudgementMercerNanitenwolke", X, Y, nullptr); }
		BEI(225) { liste("nach der Nanitenwolke", eigene); for (ObjectID i : eigene) if (Object *o = finde(i)) o->setDisabledUntil(DISABLED_EMP, b + 5); }
		BEI(231) { liste("nach dem EMP", eigene); raeume(); Object *o = stell("JudgementMercerKaserne", a, 0, 0); stein = o->getID(); Real v = leben(stein); hau(o, 100, nullptr); fprintf(f, "Kaserne: 100 Schaden nehmen %.1f\n", v - leben(stein)); kraft("JudgementMercerFestung", 9999, 0, nullptr); v = leben(stein); hau(o, 100, nullptr); fprintf(f, "mit Festung: %.1f\n", v - leben(stein)); }
		BEI(840) { Object *o = finde(stein); Real v = leben(stein); hau(o, 100, nullptr); fprintf(f, "%u danach: %.1f\n", b, v - leben(stein)); kraft("JudgementMercerMiniKuppel", X, Y, nullptr); }
		BEI(900) { Object *s = stell("GLATankScorpion", g, 150, 0); Real v = leben(stein); s->getAIUpdateInterface()->setAttitude(ATTITUDE_PASSIVE); s->getAIUpdateInterface()->aiAttackObject(finde(stein), 99, CMD_FROM_PLAYER); geld = (UnsignedInt)v; fprintf(f, "%u Kaserne unter der Kuppel %.1f\n", b, v); }
		BEI(1200) { fprintf(f, "%u Kaserne nach Beschuss bis zum Ende der Kuppel %.1f\n", b, leben(stein)); }
		BEI(1500) { fprintf(f, "%u Kaserne ohne Kuppel %.1f\n", b, leben(stein)); for (ObjectID i : feinde) if (Object *o = finde(i)) { Object *k = finde(stein); fprintf(f, "Preis der Kaserne %d", tt("Kaserne")->calcCostToBuild(a)); hau(k, 99999, o); fprintf(f, ", vom Gegner zerstoert: %d\n", tt("Kaserne")->calcCostToBuild(a)); } }
		BEI(1520) { raeume(); fprintf(f, "Phalanx %d, Strom %d/%d\n", zahl("PhalanxTurm", a), a->getEnergy()->getProduction(), a->getEnergy()->getConsumption()); kraft("JudgementMercerTurmabwurf", X, Y + 10, nullptr); }
		if (b > 1520 && b < 2300 && b % 100 == 0) fprintf(f, "%u Kapseln %d Pakete %d Phalanx %d Strom %d/%d\n", b, zahl("Kapsel", nullptr), zahl("Turmpaket", nullptr), zahl("PhalanxTurm", a), a->getEnergy()->getProduction(), a->getEnergy()->getConsumption());
		BEI(2310) { Object *k = stell("JudgementMercerSchildkuppel", a, 0, 120); fprintf(f, "Schildkuppel Strom %d/%d, eigen %d\n", a->getEnergy()->getProduction(), a->getEnergy()->getConsumption(), k->getTemplate()->getEnergyProduction()); }
		BEI(2320) { stell("JudgementMercerVanguard", a, 0, 0); }
		BEI(2500) { liste("vor dem Stromausfall", eigene); for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate() == tt("Reaktor") && o->getControllingPlayer() == a) TheGameLogic->destroyObject(o); }
		if (b > 2500 && b <= 3300 && b % 100 == 0) liste("ohne Strom", eigene);
		BEI(3310) fertig = TRUE;
	}
	if (weg == 3)
	{
		BEI(30) { Object *o = stell("JudgementMercerPhantom", a, 0, 0); fprintf(f, "Phantom Tempo %.2f\n", o->getAIUpdateInterface()->getCurLocomotorSpeed() * LOGICFRAMES_PER_SECOND); kraft("JudgementSystemScan", X, Y, nullptr); }
		BEI(40) { fprintf(f, "Scan %d breit %d lang %d\n", 0, zahl("SystemScan2", nullptr), zahl("SystemScan3", nullptr)); }
		BEI(620) fprintf(f, "%u Scan lang noch da: %d\n", b, zahl("SystemScan3", nullptr));
		BEI(50) { raeume(); kraft("JudgementMercerTrugbilder", X, Y, nullptr); }
		BEI(60) { fprintf(f, "Trugbilder %d / %d\n", zahl("Trugbild1", a), zahl("Trugbild3", a)); for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate() == tt("Trugbild3")) { if (o->getAIUpdateInterface()) o->getAIUpdateInterface()->setAttitude(ATTITUDE_AGGRESSIVE); fprintf(f, "  bei %.0f %.0f Leben %.0f\n", o->getPosition()->x - m.x - X, o->getPosition()->y - m.y - Y, o->getBodyModule()->getHealth()); } }
		BEI(100) { stell("GLATankScorpion", g, 0, 110); finde(feinde[0])->getBodyModule()->setMaxHealth(3000, FULLY_HEAL); }
		BEI(400) { liste("Skorpion nach 10 s Beschuss durch Trugbilder", feinde); for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getTemplate() == tt("Trugbild3")) { Coord3D q = *o->getPosition(); q.x += 12; finde(feinde[0])->setPosition(&q); hau(o, 9999, finde(feinde[0])); break; } }
		BEI(405) { liste("Skorpion neben der Sprengfalle", feinde); }
		BEI(1950) { fprintf(f, "%u Trugbilder uebrig %d\n", b, zahl("Trugbild3", a)); raeume(); }
		BEI(1960) { Object *o = stell("JudgementMercerKaserne", g, 0, 0); stell("JudgementMercerRailgunTurm", g, 50, 0); stell("JudgementMercerNachschub", g, 160, 0); feindhaus = o->getID(); }
		BEI(1965) kraft("JudgementMercerSystemabsturz", X, Y, nullptr);
		BEI(1970) { liste("Systemabsturz (L = lahm)", feinde); }
		BEI(2850) { liste("nach 29,7 s", feinde); } BEI(2870) { liste("nach 30,3 s", feinde); kraft("JudgementMercerBlackout", X, Y, nullptr); } BEI(2880) liste("Blackout", feinde); BEI(3180) liste("nach 10,3 s", feinde);
		BEI(3190) { geld = a->getMoney()->countMoney(); const UnsignedInt gg = g->getMoney()->countMoney(); kraft("JudgementMercerKontoangriff", 0, 0, finde(feinde[2])); fprintf(f, "Geld %u -> %u, Gegner %u -> %u\n", geld, a->getMoney()->countMoney(), gg, g->getMoney()->countMoney()); }
		BEI(3195) { geld = a->getMoney()->countMoney(); Object *r = stell("GLATankScorpion", g, 0, 90); hau(r, 9999, finde(zentrale)); fprintf(f, "Kopfgeld fuer einen Skorpion: %d\n", (Int)(a->getMoney()->countMoney() - geld)); feinde.pop_back(); }
		BEI(3200) { fprintf(f, "Radar des Gegners %d", (Int)g->hasRadar()); kraft("JudgementMercerFunkstille", 0, 0, finde(feindhaus)); fprintf(f, "danach %d\n", (Int)g->hasRadar()); }
		BEI(3210) { raeume(); for (Int k = 0; k < 7; ++k) stell(k < 4 ? "JudgementMercerVanguard" : "JudgementMercerCyborg", a, -45.0f + 30 * k, 0); kraft("JudgementMercerTarnfeld", X, Y, nullptr); }
		BEI(3280) liste("Tarnfeld (T = getarnt)", eigene); BEI(3900) liste("nach 23 s", eigene);
		BEI(3910) { kraft("JudgementMercerRueckruf", X, Y, nullptr); for (ObjectID i : eigene) { Object *o = finde(i); Coord3D d = *o->getPosition(); d.sub(*finde(zentrale)->getPosition()); d.z = 0; fprintf(f, "  Abstand zur Zentrale %.0f\n", d.length()); } }
		BEI(4200) { liste("eigene am Ende", eigene); raeume(); for (Int k = 0; k < 7; ++k) stell("JudgementMercerVanguard", g, -45.0f + 15 * k, -20); kraft("JudgementOverlordVirus", X, Y, nullptr); }
		BEI(4330) { Int n = 0; for (ObjectID i : feinde) if (Object *o = finde(i)) if (o->getControllingPlayer() == a) ++n; fprintf(f, "Virus: %d uebernommen\n", n); }
		BEI(4850) { Int n = 0; for (ObjectID i : feinde) if (Object *o = finde(i)) if (o->getControllingPlayer() == a) ++n; fprintf(f, "nach 17 s: %d\n", n); }
		BEI(4950) { Int n = 0; for (ObjectID i : feinde) if (Object *o = finde(i)) if (o->getControllingPlayer() == a) ++n; fprintf(f, "nach 21 s: %d\n", n); }
		BEI(4960) fertig = TRUE;
	}
	if (fertig) { fprintf(f, "%u fertig\n", b); fclose(f); TheGameEngine->setQuitting(TRUE); }
}
// TEST-ONLY Ende
