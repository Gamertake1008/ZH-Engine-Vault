"""TEST ONLY (frueher filter-test.patch): erzwingt waehrend einer Aufnahme einen Bildschirmfilter, damit die Aufnahmen
das Zeichnen in eine Textur abdecken. ZH_TEST_FILTER=<FilterTypes> und ZH_TEST_FILTER_MODE=<FilterModes>
(1/1 = Schwarz-Weiss, 3/4-5 Ueberblenden, 2/6-12 und 14 Zoom-Unschaerfe, Modus -1 = negativer Modus);
ZH_TEST_NOSOFTWATER=1 schaltet den weichen Wasserrand aus. capture_info.txt zeigt TESTfilter, mode, rtt, chip, softwater.
Ohne die Variablen aendert sich nichts. Nie einchecken.   python filter-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
P = E + '/Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DDisplay.cpp'
EDITS = [
('''	if (TheGlobalData->m_headless)
		return;

	// TheSuperHackers @feature bobtista 10/07/2026 Show messages for screenshots finished by the screenshot thread.
''', '''	if (TheGlobalData->m_headless)
		return;

	// ZH-TEST filter begin: Bildschirmfilter erzwingen
	if (TheFrameCapture.isActive() && getenv("ZH_TEST_NOSOFTWATER"))
		TheWritableGlobalData->m_showSoftWaterEdge = FALSE;
	if (TheFrameCapture.isActive() && getenv("ZH_TEST_FILTER") && TheTacticalView
		&& TheTacticalView->getViewFilterType() != (FilterTypes)atoi(getenv("ZH_TEST_FILTER")))
	{
		TheTacticalView->setViewFilterMode((FilterModes)atoi(getenv("ZH_TEST_FILTER_MODE")));
		TheTacticalView->setViewFilter((FilterTypes)atoi(getenv("ZH_TEST_FILTER")));
		TheTacticalView->setFadeParameters(1, 1);
	}
	// ZH-TEST filter end

	// TheSuperHackers @feature bobtista 10/07/2026 Show messages for screenshots finished by the screenshot thread.
'''),
('''							TheGlobalData->m_useShadowDecals ? 1 : 0, (int)TheGameLODManager->getStaticLODLevel());
						fclose(info);
''', '''							TheGlobalData->m_useShadowDecals ? 1 : 0, (int)TheGameLODManager->getStaticLODLevel());
						fprintf(info, "TESTfilter=%d mode=%d rtt=%d chip=%d softwater=%d\\n", (int)TheTacticalView->getViewFilterType(), // ZH-TEST filter
							(int)TheTacticalView->getViewFilterMode(), W3DShaderManager::canRenderToTexture() ? 1 : 0, // ZH-TEST filter
							(int)W3DShaderManager::getChipset(), TheGlobalData->m_showSoftWaterEdge ? 1 : 0); // ZH-TEST filter
						fclose(info);
'''),
]
raw = open(P, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')
for old, new in EDITS:
    if sys.argv[2] == 'apply':
        assert s.count(old) == 1, old[:60]
        s = s.replace(old, new)
    else:
        assert s.count(new) == 1, new[:60]
        s = s.replace(new, old)
assert (sys.argv[2] == 'apply') == ('ZH-TEST' in s)
if crlf:
    s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8'))
print(sys.argv[2], 'ok')
