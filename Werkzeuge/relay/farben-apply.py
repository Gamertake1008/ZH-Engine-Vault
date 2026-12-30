import subprocess
p='GeneralsMD/Code/GameEngine/Source/GameClient/GUI/GUICallbacks/Menus/LanGameOptionsMenu.cpp'
s=open(p,encoding='latin-1',newline='').read(); a='g->resetAccepted(); TheLAN->RequestGameOptions(GenerateGameOptionsString(), TRUE); zhNext = timeGetTime() + 3000;'
assert s.count(a)==1
s=s.replace(a,'''if (getenv("ZH_NETZTEST_FARBEN")) { char zhF[100]; strncpy(zhF, getenv("ZH_NETZTEST_FARBEN"), 99); zhF[99] = 0; g->getSlot(0)->setColor(atoi(zhF)); }
				g->resetAccepted(); TheLAN->RequestGameOptions(GenerateGameOptionsString(), TRUE); zhNext = timeGetTime() + 3000;
				if (getenv("ZH_NETZTEST_FARBEN")) { zhNext = timeGetTime() + 9000; zhListe = timeGetTime() + 2000; }''')
a='			else if (humans >= want && ready == humans) { zhStarted = TRUE; StartPressed(); }'
assert s.count(a)==1
i=s.index('			const Int want = getenv("ZH_NETZTEST_SPIELER")'); s=s[:i]+'			static UnsignedInt zhDummy = 0;'+('\r\n' if '\r\n' in s else '\n')+s[i:]
# eigene Zeitschaltung am Anfang von LanGameOptionsMenuUpdate
import re
m=re.search(r'void LanGameOptionsMenuUpdate\([^)]*\)\s*\{',s); 
s=s[:m.start()]+'static UnsignedInt zhListe = 0;\n#include "GameClient/GadgetComboBox.h"\n'+s[m.start():m.end()]+'\n	if (zhListe && timeGetTime() > zhListe) { zhListe = 0; ComboBoxData *cd = (ComboBoxData *)comboBoxColor[0]->winGetUserData(); TheWindowManager->winSendSystemMsg(comboBoxColor[0], GBM_SELECTED, (WindowMsgData)cd->dropDownButton, cd->dropDownButton->winGetWindowId()); }\n'+s[m.end():]
a='TheLAN->RequestGameOptions(zhOpt, TRUE); }'
assert s.count(a)==1
s=s.replace(a,a[:-1]+'if (const char *zhF = getenv("ZH_NETZTEST_FARBEN")) { for (Int i = 0; zhF && i < g->getLocalSlotNum(); ++i) { zhF = strchr(zhF, 44); if (zhF) ++zhF; } if (zhF) { zhOpt.format("Color=%d", atoi(zhF)); TheLAN->RequestGameOptions(zhOpt, TRUE); } } }')
a='cd->dropDownButton->winGetWindowId()); }'
assert s.count(a)==1
s=s.replace(a,a[:-1]+'if (getenv("ZH_NETZTEST_UNTEN")) GadgetListBoxSetTopVisibleEntry(cd->listBox, 8); }')
open(p,'w',encoding='latin-1',newline='').write(s)
