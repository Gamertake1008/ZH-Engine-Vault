"""TEST ONLY (Kantenrest MSAA eingrenzen): zaehlt die Renderer::Draw_*-Aufrufe je Bild (Zaehler auf 0 in
WW3D::Begin_Render), in beiden Backends gleich. ZH_TEST_DRAWMAX=N zeichnet nur die Aufrufe 0..N-1 jedes Bildes,
ZH_TEST_DRAWLOG=<datei> schreibt je Bild die Zahl der Aufrufe. Nie einchecken.
  python drawmax-test.py <engine> apply|revert"""
import sys, re
E, mode = sys.argv[1], sys.argv[2]
W = E + '/Core/Libraries/Source/WWVegas/WW3D2/'
B = [W + 'Backend/DX8Backend.cpp', W + 'Backend/DX8Effects.cpp', W + 'Backend/D3D11Backend.cpp']
DECL = 'extern "C" int zhTestSkipDraw(const char *); // ZH-TEST drawmax\n'
GATE = '\tif (zhTestSkipDraw(__FUNCSIG__)) return; // ZH-TEST drawmax\n'
DEF = '''// ZH-TEST drawmax begin
static int zhTestDrawIdx = 0, zhTestDrawMax = -2, zhTestDrawFrameNo = 0, zhTestDrawSeq = -2;
static FILE * zhTestDrawLog = nullptr;
extern "C" int zhTestSkipDraw(const char * name)
{
	if (zhTestDrawMax == -2) { const char * s = getenv("ZH_TEST_DRAWMAX"); zhTestDrawMax = s ? atoi(s) : -1; }
	if (zhTestDrawSeq == -2) { const char * s = getenv("ZH_TEST_DRAWSEQ"); zhTestDrawSeq = s ? atoi(s) : -1; }
	if (zhTestDrawLog && zhTestDrawFrameNo == zhTestDrawSeq) fprintf(zhTestDrawLog, "  %d %s\\n", zhTestDrawIdx, name);
	static int lo = -2, hi = -1;
	if (lo == -2) { lo = -1; if (const char * s = getenv("ZH_TEST_DRAWSKIP")) sscanf(s, "%d,%d", &lo, &hi); }
	const int i = zhTestDrawIdx++;
	if (i >= lo && i < hi) return 1;
	return zhTestDrawMax >= 0 && i >= zhTestDrawMax ? 1 : 0;
}
static void zhTestDrawFrame()
{
	static bool first = true;
	if (first) { first = false; if (const char * s = getenv("ZH_TEST_DRAWLOG")) zhTestDrawLog = fopen(s, "w"); }
	if (zhTestDrawLog) fprintf(zhTestDrawLog, "%d\\n", zhTestDrawIdx);
	zhTestDrawIdx = 0;
	++zhTestDrawFrameNo;
}
// ZH-TEST drawmax end

'''
BR = 'WW3DErrorType WW3D::Begin_Render(bool clear,bool clearz,const Vector3 & color, float dest_alpha, void(*network_callback)())\n{\n'
def rw(p, fn):
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n'); s = fn(s)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
pat = re.compile(r'(\nvoid Renderer::Draw_\w+\([^)]*\)\s*\n\{\n)')
def backend(s):
    if mode == 'apply':
        m = pat.search(s); assert m
        s = s[:m.start() + 1] + DECL + s[m.start() + 1:]
        s, n = pat.subn(lambda m: m.group(1) + GATE, s); print('  gates', n)
    else:
        s = s.replace(DECL, '').replace(GATE, '')
    return s
for p in B: rw(p, backend)
def ww3d(s):
    if mode == 'apply':
        assert s.count(BR) == 1
        s = s.replace(BR, DEF + BR + '\tzhTestDrawFrame(); // ZH-TEST drawmax\n')
    else:
        s = s.replace(DEF, '').replace('\tzhTestDrawFrame(); // ZH-TEST drawmax\n', '')
    return s
rw(W + 'ww3d.cpp', ww3d)
print(mode, 'ok')
