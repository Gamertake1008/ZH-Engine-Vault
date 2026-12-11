"""TEST ONLY (Weg Schritt 8 / Pruefluecke "doppeltes Multiplizieren"): Mit ZH_TEST_WBTRACK=<Objektname> zeigt der
WorldBuilder in jedem Bild das durchsichtige Platzier-Objekt des Objekt-Werkzeugs (m_objectToolTrackingObj, gezeichnet
mit DX8TextureCategoryClass::SetForceMultiply = Renderer::Set_Double_Multiply_Blend) auf dem Gelaende unter dem
Fensterpixel (400,300), ohne dass die Maus darueber stehen muss. So laesst es sich in DX8 und DX11 aufnehmen und vergleichen.
Nie einchecken.   python wb-platzier-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
P = E + '/GeneralsMD/Code/Tools/WorldBuilder/src/wbview3d.cpp'
OLD = '''		if (m_showObjToolTrackingObj && m_objectToolTrackingObj) {
'''
NEW = '''		// ZH-TEST wbtrack begin
		if (getenv("ZH_TEST_WBTRACK")) {
			if (m_objectToolTrackingObj == nullptr) {
				const ThingTemplate *tt = TheThingFactory->findTemplate(AsciiString(getenv("ZH_TEST_WBTRACK")));
				ModelConditionFlags state;
				state.clear();
				if (tt)
					m_objectToolTrackingObj = m_assetManager->Create_Render_Obj(getBestModelName(tt, state).str(), tt->getAssetScale(), 0);
			}
			Coord3D pos;
			if (m_objectToolTrackingObj && viewToDocCoords(CPoint(400, 300), &pos, false)) {
				pos.z = m_heightMapRenderObj->getHeightMapHeight(pos.x, pos.y, nullptr);
				Matrix3D renderObjPos(true);
				renderObjPos.Translate(pos.x, pos.y, pos.z);
				m_objectToolTrackingObj->Set_Transform(renderObjPos);
				m_showObjToolTrackingObj = true;
			}
		}
		// ZH-TEST wbtrack end
''' + OLD
raw = open(P, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')
if sys.argv[2] == 'apply':
    assert s.count(OLD) == 1 and 'ZH-TEST wbtrack' not in s
    s = s.replace(OLD, NEW)
else:
    assert s.count(NEW) == 1
    s = s.replace(NEW, OLD)
if crlf:
    s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8'))
print(sys.argv[2], 'ok')
