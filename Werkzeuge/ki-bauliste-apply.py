"""TEST-ONLY, zusätzlich zu ki-szene-apply.py: schreibt alle 10 s die Bauliste jedes Computergegners nach ZH_BAULOG (was gewünscht ist, was steht, was daran hindert).
  python ki-bauliste-apply.py <Engine-Ordner>   Danach: git checkout -- GeneralsMD Core"""
import sys
p = sys.argv[1] + '/GeneralsMD/Code/GameEngine/Source/GameLogic/AI/AISkirmishPlayer.cpp'
s = open(p, encoding='latin-1', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
a = 'void AISkirmishPlayer::processBaseBuilding()\n{\n'
assert s.count(a) == 1
s = s.replace(a, a + r'''	if (const char *zhLog = getenv("ZH_BAULOG")) // TEST-ONLY
	{
		static FILE *f = fopen(zhLog, "w"); static UnsignedInt zuletzt[64] = {0}; const UnsignedInt b = TheGameLogic->getFrame(); const Int ich = m_player->getPlayerIndex();
		if (b >= zuletzt[ich] + 300)
		{
			zuletzt[ich] = b;
			fprintf(f, "%u SPIELER %d bereit %d Timer %d Geld %u\n", b, ich, m_readyToBuildStructure, m_structureTimer, m_player->getMoney()->countMoney());
			for (Object *o = TheGameLogic->getFirstObject(); o; o = o->getNextObject()) if (o->getControllingPlayer() == m_player && o->isKindOf(KINDOF_DOZER) && o->getAI() && o->getAI()->getDozerAIInterface()) { DozerAIInterface *d = o->getAI()->getDozerAIInterface(); Object *z = TheGameLogic->findObjectByID(d->getTaskTarget(DOZER_TASK_BUILD)); fprintf(f, "%u  DOZER %d %d bei %.0f,%.0f Auftrag %d baut %s Leben %.0f\n", b, ich, o->getID(), o->getPosition()->x, o->getPosition()->y, d->isAnyTaskPending(), z ? z->getTemplate()->getName().str() : "-", o->getBodyModule()->getHealth()); }
			for (BuildListInfo *i = m_player->getBuildList(); i; i = i->getNext())
			{
				const ThingTemplate *t = TheThingFactory->findTemplate(i->getTemplateName()); if (!t) continue; Object *o = TheGameLogic->findObjectByID(i->getObjectID());
				if (!i->isPriorityBuild() && !i->isAutomaticBuild() && !o) continue;
				fprintf(f, "%u  BAU %d %s dringend %d selbst %d baubar %d steht %d fertig %.0f sicher %d Bauer %d\n", b, ich, t->getName().str(), i->isPriorityBuild(), i->isAutomaticBuild(), i->isBuildable(), o ? 1 : 0, o ? (o->getStatusBits().test(OBJECT_STATUS_UNDER_CONSTRUCTION) ? o->getConstructionPercent() : 100.0f) : -1.0f, isLocationSafe(i->getLocation(), t), o && TheGameLogic->findObjectByID(o->getBuilderID()) ? 1 : 0);
				if (!o && !isLocationSafe(i->getLocation(), t)) for (Object *q = TheGameLogic->getFirstObject(); q; q = q->getNextObject()) // wer macht den Platz unsicher
				{
					const Real x = q->getPosition()->x - i->getLocation()->x, y = q->getPosition()->y - i->getLocation()->y;
					if (q->getControllingPlayer() && m_player->getRelationship(q->getTeam()) == ENEMIES && x*x + y*y < 420.0f*420.0f && !q->isEffectivelyDead())
						fprintf(f, "%u   FEIND %d %s %d bei %.0f,%.0f,%.0f Platz %.0f,%.0f\n", b, ich, q->getTemplate()->getName().str(), q->getID(), q->getPosition()->x, q->getPosition()->y, q->getPosition()->z, i->getLocation()->x, i->getLocation()->y);
				}
			}
			fflush(f);
		}
	}
''')
open(p, 'w', encoding='latin-1', newline='').write(s.replace('\n', nl))
