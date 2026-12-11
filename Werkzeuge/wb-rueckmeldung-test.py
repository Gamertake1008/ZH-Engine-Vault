"""TEST ONLY (Weg Schritt 8, WorldBuilder): Mit ZH_TEST_WBFEEDBACK=line|circle zeichnet der WorldBuilder in jedem
Bild einen festen Auswahlrahmen (Fensterpixel 100,100 bis 300,200) und das Lineal: eine Linie zwischen den
Gelaendepunkten unter den Fensterpixeln (400,300) und (600,400), oder einen Kreis mit Radius 200 um den ersten.
So lassen sich Rahmen und Lineal ohne Mausziehen in DX8 und DX11 aufnehmen und vergleichen.
Nie einchecken.   python wb-rueckmeldung-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
P = E + '/GeneralsMD/Code/Tools/WorldBuilder/src/wbview3d.cpp'
OLD = '''	// In the frame: the overlay collects the labels and the feedback of this frame.
	const Bool inFrame = (hdc == nullptr && m_overlay != nullptr);
'''
NEW = OLD + '''	// ZH-TEST wbfeedback begin
	if (hdc == nullptr && getenv("ZH_TEST_WBFEEDBACK")) {
		const Bool circle = strcmp(getenv("ZH_TEST_WBFEEDBACK"), "circle") == 0;
		RECT box = { 100, 100, 300, 200 };
		m_feedbackBox = box;
		m_doRectFeedback = true;
		viewToDocCoords(CPoint(400, 300), &m_rulerPoints[0], false);
		viewToDocCoords(CPoint(600, 400), &m_rulerPoints[1], false);
		m_rulerLength = 200.0f;
		m_doRulerFeedback = circle ? RULER_CIRCLE : RULER_LINE;
	}
	// ZH-TEST wbfeedback end
'''
raw = open(P, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')
if sys.argv[2] == 'apply':
    assert s.count(OLD) == 1 and 'ZH-TEST wbfeedback' not in s
    s = s.replace(OLD, NEW)
else:
    assert s.count(NEW) == 1
    s = s.replace(NEW, OLD)
if crlf:
    s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8'))
print(sys.argv[2], 'ok')
