"""TEST ONLY (Replay-Mismatch Retail aus): gibt beim Anlegen jeder AIGroup im logicMessageDispatcher Frame,
Nachrichtentyp und Gruppen-ID auf stdout aus (bis Frame ZH_TEST_GROUPLOG_FRAMES, Standard 3), und je erzeugter
Logik-Pruefsumme Frame und Wert. Nie einchecken.   python gruppen-test.py <engine> apply|revert"""
import sys
E, mode = sys.argv[1], sys.argv[2]
P1 = E + '/Core/GameEngine/Source/GameLogic/System/GameLogicDispatch.cpp'
A1 = '''				currentlySelectedGroup = TheAI->createGroup(); // can't do this outside a game - it'll cause sync errors galore.
'''
B1 = A1 + '''				{ static int lim = getenv("ZH_TEST_GROUPLOG_FRAMES") ? atoi(getenv("ZH_TEST_GROUPLOG_FRAMES")) : 3; if ((int)getFrame() <= lim) { printf("ZHGRP frame %u msg %d (%s) group %u player %d\\n", getFrame(), (int)msg->getType(), msg->getCommandAsString(), currentlySelectedGroup ? currentlySelectedGroup->getID() : 0, msg->getPlayerIndex()); fflush(stdout); } } // ZH-TEST grp
'''
def rw(p, a, b):
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    if mode == 'apply': assert s.count(a) == 1, p; s = s.replace(a, b)
    else: assert s.count(b) == 1, p; s = s.replace(b, a)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
rw(P1, A1, B1)
print(mode, 'ok')
