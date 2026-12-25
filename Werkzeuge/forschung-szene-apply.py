# TEST-ONLY Pruefszene: Mercers Forschungsbaum (mercer_forschung.py), 2026-12-25. Nie committen.
#   python forschung-szene-apply.py <repo>      Zuruecksetzen: git checkout -- GeneralsMD Core (vorher eigene Aenderungen committen!)
# ZH_FAHR_KARTE=<Karte> ZH_FORSCHUNG=<ausgabe.txt> ZH_WEG=1|2|3 generalszh.exe -headless -mute -mod <Ordner>
#   Echtes Gefecht, Platz 1 = Mercer, Platz 2 = Computer mit Mercer. Kauft alle Grundlagen und den ganzen Weg, zeigt Preise und Wirkungen,
#   loest jede Faehigkeit des Weges aus und misst, was sie tut. Mit Bild: statt -headless -win ... -captureFrames 260,... -captureDir <Ordner>,
#   dazu ZH_FSCHAU=1 (Kamera auf den Schauplatz).
import re, os, sys
repo = sys.argv[1]
alt = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'general-szene-apply.py'), encoding='latin-1').read()
exec(alt[alt.index('def ed('):alt.index("L = 'GeneralsMD")])
L = 'GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp'
ed(L, 'void GameLogic::update()\n{\n', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'forschung-szene.inc'), encoding='latin-1').read() + 'void GameLogic::update()\n{\n')
ed(L, '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n', '	LatchRestore<Bool> inUpdateLatch(m_isInUpdate, TRUE);\n	foUpdate(); // TEST-ONLY\n')
exec(alt[alt.index("E = 'GeneralsMD"):alt.index("W = 'Core/")])
print('ok')
