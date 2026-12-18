import sys
# Local test patch, never committed. apply / revert.
# ZH_TEST_SAVE_AT/_NAME: save at that frame and quit (ZH_TEST_SAVE_NOQUIT: go on, to check that saving changes nothing).
mode = sys.argv[1]
edits = [
 ('GeneralsMD/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp',
  '''		m_frame++;
		m_hasUpdated = TRUE;
''',
  '''		m_frame++;
		m_hasUpdated = TRUE;
		{ // SAVETEST
			const char *at = getenv("ZH_TEST_SAVE_AT"); const char *nm = getenv("ZH_TEST_SAVE_NAME");
			if (at && nm && (UnsignedInt)atoi(at) == m_frame) {
				SaveResult r = TheGameState->saveGame(AsciiString(nm), UnicodeString(L"savetest"), SAVE_FILE_TYPE_NORMAL);
				FILE *f = fopen("savetest.log", "a"); if (f) { fprintf(f, "save at %u -> %d\\n", m_frame, (int)r.saveCode); fclose(f); }
				if (!getenv("ZH_TEST_SAVE_NOQUIT")) TheGameEngine->setQuitting(TRUE);
			}
		} // SAVETEST
'''),
 ('GeneralsMD/Code/GameEngine/Source/Common/System/SaveGame/GameState.cpp',
  '''	if( loadGame( gameInfo ) != SC_OK )
	{''',
  '''	SaveCode savetestCode = loadGame( gameInfo ); // SAVETEST
	{ FILE *f = fopen("savetest.log", "a"); if (f) { fprintf(f, "load -> %d frame %u\\n", (int)savetestCode, TheGameLogic->getFrame()); fclose(f); } }
	if( savetestCode == SC_OK && getenv("ZH_TEST_SAVE_AFTER_LOAD") ) {
		SaveResult r = saveGame(AsciiString(getenv("ZH_TEST_SAVE_AFTER_LOAD")), UnicodeString(L"savetest"), SAVE_FILE_TYPE_NORMAL);
		FILE *f = fopen("savetest.log", "a"); if (f) { fprintf(f, "resave -> %d\\n", (int)r.saveCode); fclose(f); }
		TheGameEngine->setQuitting(TRUE);
	} // SAVETEST
	if( savetestCode != SC_OK )
	{'''),
]
for p, a, b in edits:
    s = open(p, newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
    x, y = (a, b) if mode == 'apply' else (b, a)
    assert s.count(x) == 1, (p, mode)
    s = s.replace(x, y)
    open(p, 'w', newline='').write(s.replace('\n', nl))
print(mode, 'ok')
