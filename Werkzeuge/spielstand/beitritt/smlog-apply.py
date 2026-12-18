# TEST-ONLY, never commit. ZH_TEST_SMLOG=<file> ZH_TEST_SMLOG_IDS=<id,id>: every state change of those objects' machines.
import sys
p='GeneralsMD/Code/GameEngine/Source/Common/StateMachine.cpp'
anchor='''		// extract the state associated with the given ID
		newState = internalGetState( newStateID );
'''
add='''		if (getenv("ZH_TEST_SMLOG") && m_owner && getenv("ZH_TEST_SMLOG_IDS")) { char key[32]; snprintf(key, sizeof(key), ",%u,", (unsigned)m_owner->getID()); AsciiString ids; ids.format(",%s,", getenv("ZH_TEST_SMLOG_IDS")); if (strstr(ids.str(), key)) { FILE *sf = fopen(getenv("ZH_TEST_SMLOG"), "a"); if (sf) { State *ns = internalGetState(newStateID); fprintf(sf, "%u obj %u m%p: %u -> %u%s\\n", TheGameLogic->getFrame(), (unsigned)m_owner->getID(), (void*)this, m_currentState ? (unsigned)m_currentState->getID() : 999u, (unsigned)newStateID, ns ? "" : " ?"); fclose(sf); } } } // SMLOG TEST-ONLY
'''
b=open(p,'rb').read().decode('latin1'); crlf='\r\n' in b; s=b.replace('\r\n','\n')
if '--revert' in sys.argv: assert s.count(add)==1; s=s.replace(add,'')
else: assert s.count(anchor)==1 and add not in s; s=s.replace(anchor,add+anchor)
open(p,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('latin1')); print('ok')
