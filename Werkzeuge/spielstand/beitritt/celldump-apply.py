# TEST-ONLY, never commit. ZH_TEST_CELLDUMP=<dir> _FROM _TO: dump all pathfind cells before the queue is served.
import sys
p='Core/GameEngine/Source/GameLogic/AI/AIPathfind.cpp'
anchor='''	if (m_zoneManager.needToCalculateZones()) {
		m_zoneManager.calculateZones(m_map, m_layers, m_extent);
		return;
	}
'''
add='''	if (getenv("ZH_TEST_CELLDUMP") && getenv("ZH_TEST_CELLDUMP_FROM") && getenv("ZH_TEST_CELLDUMP_TO")) { UnsignedInt fr = TheGameLogic->getFrame(); if (fr >= (UnsignedInt)atoi(getenv("ZH_TEST_CELLDUMP_FROM")) && fr <= (UnsignedInt)atoi(getenv("ZH_TEST_CELLDUMP_TO"))) { char nm[512]; snprintf(nm, sizeof(nm), "%s/c%u.txt", getenv("ZH_TEST_CELLDUMP"), fr); FILE *cf = fopen(nm, "w"); if (cf) { /* CELLDUMP TEST-ONLY */
		fprintf(cf, "queue h%d t%d zonesNext %u ignore %u tunnel %d\\n", m_queuePRHead, m_queuePRTail, m_zoneManager.getNextFrameToCalculateZones(), (unsigned)search().m_ignoreObstacleID, (int)search().m_isTunneling); /* CELLDUMP TEST-ONLY */
		for (Int l = -1; l <= LAYER_LAST; ++l) { Int cnt = 0; const PathfindCell *blk = nullptr; if (l < 0) { for (Int i = m_extent.lo.x; i <= m_extent.hi.x; ++i) for (Int j = m_extent.lo.y; j <= m_extent.hi.y; ++j) { const PathfindCell &c = m_map[i][j]; if (c.getType() || c.getFlags() || c.getObstacleID() || c.hasInfo() || c.isAircraftGoal() || c.getPinched() || c.getConnectLayer() || c.getLayer()) fprintf(cf, "m %d %d t%d f%d z%d o%u ag%d p%d ba%d fe%d tr%d l%d cl%d g%u ga%u pu%u inf%d\\n", i, j, (int)c.getType(), (int)c.getFlags(), (int)c.getZone(), (unsigned)c.getObstacleID(), (int)c.isAircraftGoal(), (int)c.getPinched(), (int)c.isBlockedByAlly(), (int)c.isObstacleFence(), (int)c.isObstacleTransparent(), (int)c.getLayer(), (int)c.getConnectLayer(), (unsigned)c.getGoalUnit(), (unsigned)c.getGoalAircraft(), (unsigned)c.getPosUnit(), (int)c.hasInfo()); else fprintf(cf, "m %d %d z%d\\n", i, j, (int)c.getZone()); } continue; } /* CELLDUMP TEST-ONLY */
			blk = m_layers[l].getCellBlock(cnt); if (!blk) continue; for (Int k = 0; k < cnt; ++k) { const PathfindCell &c = blk[k]; fprintf(cf, "L%d %d t%d f%d z%d o%u g%u pu%u inf%d\\n", l, k, (int)c.getType(), (int)c.getFlags(), (int)c.getZone(), (unsigned)c.getObstacleID(), (unsigned)c.getGoalUnit(), (unsigned)c.getPosUnit(), (int)c.hasInfo()); } } /* CELLDUMP TEST-ONLY */
		fclose(cf); } } } // CELLDUMP TEST-ONLY
'''
b=open(p,'rb').read().decode('latin1'); crlf='\r\n' in b; s=b.replace('\r\n','\n')
if '--revert' in sys.argv: assert s.count(add)==1; s=s.replace(add,'')
else: assert s.count(anchor)==1 and add not in s; s=s.replace(anchor,add+anchor)
open(p,'wb').write((s.replace('\n','\r\n') if crlf else s).encode('latin1')); print('ok')
