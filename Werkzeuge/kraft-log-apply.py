"""TEST-ONLY: jede ausgelöste Generalsfähigkeit und jede gekaufte und jede fertige Forschung in eine Datei schreiben (passt zu ki-szene-apply.py). Nie committen.
  python kraft-log-apply.py <repo>      ZH_KRAFTLOG=<Datei>; Zeile: Bild Spielerplatz Fähigkeit Ort, oder Bild Spielerplatz +Forschung. Zurücksetzen: git checkout auf SpecialPowerModule.cpp und Player.cpp"""
import sys
p = sys.argv[1] + '/GeneralsMD/Code/GameEngine/Source/GameLogic/Object/SpecialPower/SpecialPowerModule.cpp'
s = open(p, 'rb').read().decode('latin-1')
a = '\t// Tell the scripting engine!\r\n' if '\r\n' in s else '\t// Tell the scripting engine!\n'
assert s.count(a) == 1
s = s.replace(a, a + '\tif (const char* kl = getenv("ZH_KRAFTLOG")) if (FILE* kf = fopen(kl, "a")) { fprintf(kf, "%u %d %s %.0f %.0f\\n", TheGameLogic->getFrame(), getObject()->getControllingPlayer()->getPlayerIndex(), getSpecialPowerModuleData()->m_specialPowerTemplate->getName().str(), location ? location->x : -1.0f, location ? location->y : -1.0f); fclose(kf); } // TEST-ONLY\n')
open(p, 'wb').write(s.encode('latin-1'))

p = sys.argv[1] + '/GeneralsMD/Code/GameEngine/Source/Common/RTS/Player.cpp'
s = open(p, 'rb').read().decode('latin-1')
i = s.index('Bool Player::attemptToPurchaseScience')
a = 'addScience(science);'
j = s.index(a, i)
s = s[:j] + 'if (const char* kl = getenv("ZH_KRAFTLOG")) if (FILE* kf = fopen(kl, "a")) { fprintf(kf, "%u %d +%s\\n", TheGameLogic->getFrame(), getPlayerIndex(), TheScienceStore->getInternalNameForScience(science).str()); fclose(kf); } /* TEST-ONLY */ ' + s[j:]
open(p, 'wb').write(s.encode('latin-1'))

# fertige Forschungen der Gebäude (Upgrade_...), nur für Spieler und nicht je Einheit
s = open(p, 'rb').read().decode('latin-1')
i = s.index('Upgrade *Player::addUpgrade')
a = 'else if( status == UPGRADE_STATUS_COMPLETE )'
j = s.index('{', s.index(a, i)) + 1
s = s[:j] + ' if (const char* kl = getenv("ZH_KRAFTLOG")) if (FILE* kf = fopen(kl, "a")) { fprintf(kf, "%u %d +%s\\n", TheGameLogic->getFrame(), getPlayerIndex(), upgradeTemplate->getUpgradeName().str()); fclose(kf); } /* TEST-ONLY */' + s[j:]
open(p, 'wb').write(s.encode('latin-1'))
