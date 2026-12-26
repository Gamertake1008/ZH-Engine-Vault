# TEST-ONLY patch, never commit. apply / --revert. Needs savetest.py applied first (same spot after m_frame++).
# ZH_TEST_CRCDUMP=<dir> ZH_TEST_CRCDUMP_FROM=<f> ZH_TEST_CRCDUMP_TO=<t>: at the end of each logic frame in [f,t]
# write <dir>/f<frame>.txt (normal CRC, per-object CRC, partition/players/AI/seed) and <dir>/f<frame>.deep
# ZH_TEST_CRCDUMP_OBJ=<id>: lines "genau ..." in the .txt with position, weapons and speed of one object.
# (XferDeepCRC, only with ZH_TEST_CRCDUMP_DEEP); quit after t.
import sys
p='GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
anchor='''		} // SAVETEST
'''
add='''		{ // CRCDUMP TEST-ONLY
			const char *dir = getenv("ZH_TEST_CRCDUMP");
			if (dir && getenv("ZH_TEST_CRCDUMP_FROM") && getenv("ZH_TEST_CRCDUMP_TO")) { // CRCDUMP TEST-ONLY
				const UnsignedInt f0 = (UnsignedInt)atoi(getenv("ZH_TEST_CRCDUMP_FROM")), f1 = (UnsignedInt)atoi(getenv("ZH_TEST_CRCDUMP_TO")); // CRCDUMP TEST-ONLY
				if (m_frame >= f0 && m_frame <= f1) { // CRCDUMP TEST-ONLY
					char name[512]; snprintf(name, sizeof(name), "%s/f%u.txt", dir, m_frame); // CRCDUMP TEST-ONLY
					FILE *f = fopen(name, "w"); // CRCDUMP TEST-ONLY
					if (f) { // CRCDUMP TEST-ONLY
						fprintf(f, "crc %08X seed %08X\\n", getCRC(CRC_RECALC), GetGameLogicRandomSeedCRC()); // CRCDUMP TEST-ONLY
						for (Object *o = m_objList; o; o = o->getNextObject()) { XferCRC x; x.open("o"); x.xferSnapshot(o); x.close(); fprintf(f, "obj %u %s %08X\\n", (unsigned)o->getID(), o->getTemplate()->getName().str(), x.getCRC()); } // CRCDUMP TEST-ONLY
						{ XferCRC x; x.open("p"); x.xferSnapshot(ThePartitionManager); x.close(); fprintf(f, "partition %08X\\n", x.getCRC()); } // CRCDUMP TEST-ONLY
						{ XferCRC x; x.open("p"); x.xferSnapshot(ThePlayerList); x.close(); fprintf(f, "players %08X\\n", x.getCRC()); } // CRCDUMP TEST-ONLY
						{ XferCRC x; x.open("p"); x.xferSnapshot(TheAI); x.close(); fprintf(f, "ai %08X\\n", x.getCRC()); } // CRCDUMP TEST-ONLY
						if (const char *want = getenv("ZH_TEST_CRCDUMP_OBJ")) if (Object *o = findObjectByID((ObjectID)atoi(want))) { // CRCDUMP TEST-ONLY
							const Real *m = (const Real *)o->getTransformMatrix(); fprintf(f, "genau matrix"); for (int i = 0; i < 12; ++i) fprintf(f, " %.9g", m[i]); // CRCDUMP TEST-ONLY
							fprintf(f, "\\ngenau leben %.9g bonus %08X mass %.9g\\n", o->getBodyModule()->getHealth(), (unsigned)o->getWeaponBonusCondition(), o->getBodyModule()->getDamageScalar()); // CRCDUMP TEST-ONLY
							for (int i = 0; i < WEAPONSLOT_COUNT; ++i) if (Weapon *w = o->getWeaponInWeaponSlot((WeaponSlotType)i)) { XferCRC x; x.open("w"); x.xferSnapshot(w); x.close(); fprintf(f, "genau waffe %d %s %08X status %d kugeln %u feuer %u letzter %u reichweite %d\\n", i, w->getName().str(), x.getCRC(), (int)w->getStatus(), w->getRemainingAmmo(), w->getPossibleNextShotFrame(), w->getLastShotFrame(), (int)w->hasLeechRange()); } // CRCDUMP TEST-ONLY
							if (o->getExperienceTracker()) { XferCRC x; x.open("e"); x.xferSnapshot(o->getExperienceTracker()); x.close(); fprintf(f, "genau erfahrung %08X\\n", x.getCRC()); } // CRCDUMP TEST-ONLY
							if (PhysicsBehavior *ph = o->getPhysics()) fprintf(f, "genau tempo %.9g %.9g %.9g\\n", ph->getVelocity()->x, ph->getVelocity()->y, ph->getVelocity()->z); // CRCDUMP TEST-ONLY
						} // CRCDUMP TEST-ONLY
						fclose(f); // CRCDUMP TEST-ONLY
					} // CRCDUMP TEST-ONLY
					if (getenv("ZH_TEST_CRCDUMP_DEEP") && m_frame >= (UnsignedInt)atoi(getenv("ZH_TEST_CRCDUMP_DEEP"))) { snprintf(name, sizeof(name), "%s/f%u.deep", dir, m_frame); getCRC(CRC_RECALC, AsciiString(name)); } // CRCDUMP TEST-ONLY
					if (m_frame == f1) TheGameEngine->setQuitting(TRUE); // CRCDUMP TEST-ONLY
				} // CRCDUMP TEST-ONLY
			} // CRCDUMP TEST-ONLY
		} // CRCDUMP TEST-ONLY
'''
b=open(p,'rb').read().decode('utf-8'); crlf='\r\n' in b; s=b.replace('\r\n','\n')
if '--revert' in sys.argv:
    assert s.count(add)==1; s=s.replace(add,'')
else:
    assert s.count(anchor)==1 and add not in s; s=s.replace(anchor,anchor+add)
open(p,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('utf-8'))
print('ok')
