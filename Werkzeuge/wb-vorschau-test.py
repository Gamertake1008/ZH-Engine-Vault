"""TEST ONLY (Weg Schritt 8, WorldBuilder): Mit ZH_TEST_WBPREVIEW=<Objektname> zeigt die Objekt-Vorschau
(Objekt-Werkzeug) dieses Objekt, solange in der Liste nichts gewaehlt ist, und mit ZH_TEST_WBPREVIEW_OUT=<datei>
schreibt sie die 128 x 128 Vorschau-Pixel (3 Byte je Pixel, wie DrawMyTexture sie bekommt) roh in die Datei.
So laesst sich die Vorschau ohne Bedienen der Objektliste in DX8 und DX11 aufnehmen und vergleichen.
Nie einchecken.   python wb-vorschau-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
P = E + '/GeneralsMD/Code/Tools/WorldBuilder/src/ObjectPreview.cpp'
OLD = '''	UnsignedByte *pData;
	pData = generatePreview(m_tTempl);
'''
NEW = '''	UnsignedByte *pData;
	// ZH-TEST wbpreview begin
	if (m_tTempl == nullptr && getenv("ZH_TEST_WBPREVIEW"))
		m_tTempl = TheThingFactory->findTemplate(AsciiString(getenv("ZH_TEST_WBPREVIEW")));
	// ZH-TEST wbpreview end
	pData = generatePreview(m_tTempl);
	// ZH-TEST wbpreview begin
	if (pData && getenv("ZH_TEST_WBPREVIEW_OUT")) {
		FILE *f = fopen(getenv("ZH_TEST_WBPREVIEW_OUT"), "wb");
		if (f) { fwrite(pData, 1, 3*PREVIEW_WIDTH*PREVIEW_HEIGHT, f); fclose(f); }
	}
	// ZH-TEST wbpreview end
'''
raw = open(P, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')
if sys.argv[2] == 'apply':
    assert s.count(OLD) == 1 and 'ZH-TEST wbpreview' not in s
    s = s.replace(OLD, NEW)
else:
    assert s.count(NEW) == 1
    s = s.replace(NEW, OLD)
if crlf:
    s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8'))
print(sys.argv[2], 'ok')
