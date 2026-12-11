"""TEST ONLY (Weg Schritt 9, Pruefluecke WorldBuilder-Ufer): Mit ZH_TEST_WBWATERSTILL=1 schreibt der WorldBuilder das
Wasser nicht fort (DrawObject ruft WaterRenderObjClass::update nicht), Fluss und Wasserflaechen stehen still.
So sind DX8 und DX11 auch dort vergleichbar, wo sonst der laufende Fluss alles ueberdeckt. Mit ZH_TEST_WBSHORE_LOG=<datei>
schreibt der WorldBuilder-Zweig von renderShoreLines je Bild, wie viele Ufer-Kacheln er im Bild davor ins Ziel-Alpha gezeichnet hat
(und ob er wegen des Rueckpuffer-Formats ausgestiegen ist). Nie einchecken.   python wb-wasser-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
FILES = {
E + '/GeneralsMD/Code/Tools/WorldBuilder/src/DrawObject.cpp': [
('''		curHighlight = 0;
	}
	m_waterDrawObject->update();
''', '''		curHighlight = 0;
	}
	if (getenv("ZH_TEST_WBWATERSTILL") == nullptr) // ZH-TEST wbwater
	m_waterDrawObject->update();
'''),
],
E + '/Core/GameEngineDevice/Source/W3DDevice/GameClient/BaseHeightMap.cpp': [
('''		return;
	}

	m_numVisibleShoreLineTiles=0;

	if (!TheGlobalData->m_showSoftWaterEdge || TheWaterTransparency->m_transparentWaterDepth==0 || m_numShoreLineTiles == 0)
		return;

	//Check if video card is capable of using this effect
	if (Renderer::Get_Back_Buffer_Format() != WW3D_FORMAT_A8R8G8B8)
		return;	//can't apply effect on cards without destination alpha

	Int vertexCount = 0;
''', '''		return;
	}

	if (getenv("ZH_TEST_WBSHORE_LOG")) { FILE *zf = fopen(getenv("ZH_TEST_WBSHORE_LOG"), "a"); if (zf) { fprintf(zf, "ufer %d von %d\\n", m_numVisibleShoreLineTiles, m_numShoreLineTiles); fclose(zf); } } // ZH-TEST wbwater (Wert des letzten Bildes)
	m_numVisibleShoreLineTiles=0;

	if (!TheGlobalData->m_showSoftWaterEdge || TheWaterTransparency->m_transparentWaterDepth==0 || m_numShoreLineTiles == 0)
		return;

	//Check if video card is capable of using this effect
	if (Renderer::Get_Back_Buffer_Format() != WW3D_FORMAT_A8R8G8B8)
	{	if (getenv("ZH_TEST_WBSHORE_LOG")) { FILE *zf = fopen(getenv("ZH_TEST_WBSHORE_LOG"), "a"); if (zf) { fprintf(zf, "format %d, kein Ziel-Alpha\\n", (int)Renderer::Get_Back_Buffer_Format()); fclose(zf); } } // ZH-TEST wbwater
		return;	//can't apply effect on cards without destination alpha
	}

	Int vertexCount = 0;
'''),
],
}
out = {}
for P, EDITS in FILES.items():
    raw = open(P, 'rb').read().decode('utf-8')
    crlf = '\r\n' in raw
    s = raw.replace('\r\n', '\n')
    for old, new in EDITS:
        if sys.argv[2] == 'apply':
            assert s.count(old) == 1, (P, old[:60])
            s = s.replace(old, new)
        else:
            assert s.count(new) == 1, (P, new[:60])
            s = s.replace(new, old)
    assert (sys.argv[2] == 'apply') == ('ZH-TEST' in s)
    out[P] = s.replace('\n', '\r\n') if crlf else s
for P, s in out.items():
    open(P, 'wb').write(s.encode('utf-8'))
print(sys.argv[2], 'ok')
