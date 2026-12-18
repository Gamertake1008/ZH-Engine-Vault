# TEST-ONLY, never commit. ZH_TEST_QLOG=<file>: every Pathfinder::queueForPath call (frame, id, template, head, tail).
import sys
p='Core/GameEngine/Source/GameLogic/AI/AIPathfind.cpp'
anchor='''	/* Check & see if we are already queued. */
	Int slot = m_queuePRHead;'''
add='''	if (getenv("ZH_TEST_QLOG")) { FILE *qf = fopen(getenv("ZH_TEST_QLOG"), "a"); if (qf) { Object *qo = TheGameLogic->findObjectByID(id); fprintf(qf, "%u q %u %s h%d t%d\\n", TheGameLogic->getFrame(), (unsigned)id, qo ? qo->getTemplate()->getName().str() : "?", m_queuePRHead, m_queuePRTail); fclose(qf); } } // QLOG TEST-ONLY
'''
b=open(p,'rb').read().decode('latin1'); crlf='\r\n' in b; s=b.replace('\r\n','\n')
if '--revert' in sys.argv: assert s.count(add)==1; s=s.replace(add,'')
else: assert s.count(anchor)==1 and add not in s; s=s.replace(anchor,add+anchor)
open(p,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('latin1')); print('ok')
