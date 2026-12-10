import sys
def edit(p, pairs, mode):
    s = open(p, newline='', encoding='latin1').read(); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
    for a, b in pairs:
        x, y = (a, b) if mode == 'apply' else (b, a)
        assert s.count(x) == 1, (p, s.count(x), x[:70])
        s = s.replace(x, y)
    open(p, 'w', newline='', encoding='latin1').write(s.replace('\n', nl))
mode = sys.argv[1]
edit('Core/GameEngine/Include/Common/RandomValue.h', [(
'''extern UnsignedInt GetGameLogicRandomSeedCRC();///< Get the seed (used for CRCs)
''',
'''extern UnsignedInt GetGameLogicRandomSeedCRC();///< Get the seed (used for CRCs)
extern void GetGameLogicRandomState( UnsignedInt (&state)[6], UnsignedInt &baseSeed );	///< Get the whole logic generator (used for save games)
extern void SetGameLogicRandomState( const UnsignedInt (&state)[6], UnsignedInt baseSeed );	///< Set the whole logic generator (used for save games)
''')], mode)
edit('Core/GameEngine/Source/Common/RandomValue.cpp', [(
'''UnsignedInt GetGameLogicRandomSeedCRC()
{''',
'''void GetGameLogicRandomState( UnsignedInt (&state)[6], UnsignedInt &baseSeed )
{
	memcpy( state, theGameLogicSeed, sizeof( theGameLogicSeed ) );
	baseSeed = theGameLogicBaseSeed;
}

void SetGameLogicRandomState( const UnsignedInt (&state)[6], UnsignedInt baseSeed )
{
	memcpy( theGameLogicSeed, state, sizeof( theGameLogicSeed ) );
	theGameLogicBaseSeed = baseSeed;
}

UnsignedInt GetGameLogicRandomSeedCRC()
{''')], mode)
for g, ver in (('GeneralsMD', 11), ('Generals', 10)):
    nv = ver + 1
    edit(f'{g}/Code/GameEngine/Include/GameLogic/GameLogic.h', [(
'''	UnsignedInt getFrameObjectsChangedTriggerAreas() {return m_frameObjectsChangedTriggerAreas;}
''',
'''	UnsignedInt getFrameObjectsChangedTriggerAreas() {return m_frameObjectsChangedTriggerAreas;}
	void restoreLoadedLogicState();	///< after a load: put back the state that loading itself changes (random generator, trigger area frame)
'''), (
'''	virtual void xfer( Xfer *xfer ) override;
''',
'''	virtual void xfer( Xfer *xfer ) override;
	void xferLoadedLogicState( Xfer *xfer, XferVersion version );
'''), (
'''	UnsignedInt m_frameObjectsChangedTriggerAreas;					///< Last frame objects moved into/outof trigger areas, or were created/destroyed. jba.
''',
'''	UnsignedInt m_frameObjectsChangedTriggerAreas;					///< Last frame objects moved into/outof trigger areas, or were created/destroyed. jba.

	// read from a save, applied by restoreLoadedLogicState once the whole load is done
	Bool m_hasLoadedLogicState;
	UnsignedInt m_loadedLogicRandomState[6];
	UnsignedInt m_loadedLogicRandomBaseSeed;
	UnsignedInt m_loadedFrameObjectsChangedTriggerAreas;
''')], mode)
    edit(f'{g}/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp', [(
'''	m_hasUpdated = FALSE;
	m_frameObjectsChangedTriggerAreas = 0;
''',
'''	m_hasUpdated = FALSE;
	m_frameObjectsChangedTriggerAreas = 0;
	m_hasLoadedLogicState = FALSE;
	memset( m_loadedLogicRandomState, 0, sizeof( m_loadedLogicRandomState ) );
	m_loadedLogicRandomBaseSeed = 0;
	m_loadedFrameObjectsChangedTriggerAreas = 0;
'''), (
'''	m_frameObjectsChangedTriggerAreas = 0;

	TheGhostObjectManager->reset();
''',
'''	m_frameObjectsChangedTriggerAreas = 0;
	m_hasLoadedLogicState = FALSE;

	TheGhostObjectManager->reset();
'''), (
f'''	const XferVersion currentVersion = {ver};
#endif
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	// logic frame number''',
f'''	const XferVersion currentVersion = {nv};
#endif
	XferVersion version = currentVersion;
	xfer->xferVersion( &version, currentVersion );

	// logic frame number'''), (
'''// ------------------------------------------------------------------------------------------------
/** Load post process entry point */
''',
f'''// ------------------------------------------------------------------------------------------------
/** The logic random generator and the trigger area frame are not part of any object, and loading
	* changes both (making the objects draws random numbers, every object constructor touches the
	* frame). Version {nv} saves them; they are put back once the whole load is done, so a loaded game
	* goes on exactly like the game that was saved. */
// ------------------------------------------------------------------------------------------------
void GameLogic::xferLoadedLogicState( Xfer *xfer, XferVersion version )
{{
	if( version < {nv} )
	{{
		if( xfer->getXferMode() == XFER_LOAD )
			m_hasLoadedLogicState = FALSE;
		return;
	}}

	UnsignedInt state[6];
	UnsignedInt baseSeed;
	UnsignedInt triggerAreaFrame = m_frameObjectsChangedTriggerAreas;
	if( xfer->getXferMode() == XFER_SAVE )
		GetGameLogicRandomState( state, baseSeed );
	for( Int i = 0; i < 6; ++i )
		xfer->xferUnsignedInt( &state[ i ] );
	xfer->xferUnsignedInt( &baseSeed );
	xfer->xferUnsignedInt( &triggerAreaFrame );

	if( xfer->getXferMode() == XFER_LOAD )
	{{
		memcpy( m_loadedLogicRandomState, state, sizeof( m_loadedLogicRandomState ) );
		m_loadedLogicRandomBaseSeed = baseSeed;
		m_loadedFrameObjectsChangedTriggerAreas = triggerAreaFrame;
		m_hasLoadedLogicState = TRUE;
	}}
}}

// ------------------------------------------------------------------------------------------------
// ------------------------------------------------------------------------------------------------
void GameLogic::restoreLoadedLogicState()
{{
	if( !m_hasLoadedLogicState )
		return;
	SetGameLogicRandomState( m_loadedLogicRandomState, m_loadedLogicRandomBaseSeed );
	m_frameObjectsChangedTriggerAreas = m_loadedFrameObjectsChangedTriggerAreas;
	m_hasLoadedLogicState = FALSE;
}}

// ------------------------------------------------------------------------------------------------
/** Load post process entry point */
''')], mode)
    # call at end of xfer
    tail = ('''  else if ( xfer->getXferMode() == XFER_LOAD )
  {
    m_superweaponRestriction = 0;
  }
}
''', '''  else if ( xfer->getXferMode() == XFER_LOAD )
  {
    m_superweaponRestriction = 0;
  }

  xferLoadedLogicState( xfer, version );
}
''') if g == 'GeneralsMD' else ('''	if (version >= 9)
	{
		xfer->xferInt(&m_rankPointsToAddAtGameStart);
	}

}
''', '''	if (version >= 9)
	{
		xfer->xferInt(&m_rankPointsToAddAtGameStart);
	}

	xferLoadedLogicState( xfer, version );
}
''')
    edit(f'{g}/Code/GameEngine/Source/GameLogic/System/GameLogic.cpp', [tail], mode)
    edit(f'{g}/Code/GameEngine/Source/Common/System/SaveGame/GameState.cpp', [(
'''	// evil... must ensure this is updated prior to the script engine running the first time.
	ThePartitionManager->update();
''',
'''	// evil... must ensure this is updated prior to the script engine running the first time.
	ThePartitionManager->update();

	// last: the logic random generator and the trigger area frame as saved (loading changed both)
	TheGameLogic->restoreLoadedLogicState();
''')], mode)
print(mode, 'ok')
