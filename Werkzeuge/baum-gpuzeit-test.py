"""TEST ONLY (Messung zur Baum-Tiefe, 2026-12-11): misst die GPU-Zeit jeder Baum-Zeichnung der DX11-exe mit
Zeitstempel-Abfragen. Vor der Zeichnung wird auf die GPU gewartet (nur die Zeichnung selbst wird gemessen), danach
blockierend gelesen. ZH_TEST_TREETIME=<datei> schaltet es ein und haengt beim Beenden eine Zeile an
(Shader, Anzahl Zeichnungen, Mittel und Median in Mikrosekunden). ZH_TEST_TREE_OLDPS=1 zeichnet die Baeume mit dem
Material-Pixel-Shader ohne eigene Tiefe (Stand vor der Aenderung), sonst mit Trees_PS (eigene Tiefe).
Nie einchecken.   python baum-gpuzeit-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
R = E + '/Core/Libraries/Source/RHI/Source/D3D11Device.cpp'
B = E + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp'
T = '''} } // ZH-TEST treetime begin (global)
#include <vector>
#include <algorithm>
static ID3D11Device* ZtDev = nullptr; static ID3D11DeviceContext* ZtCtx = nullptr;
static ID3D11Query *ZtDis = nullptr, *ZtT0 = nullptr, *ZtT1 = nullptr;
static std::vector<double> ZtTimes;
static void ztIdle() { D3D11_QUERY_DESC qd = { D3D11_QUERY_EVENT, 0 }; ID3D11Query* q = nullptr; if (FAILED(ZtDev->CreateQuery(&qd, &q))) return; ZtCtx->End(q); BOOL d = FALSE; while (ZtCtx->GetData(q, &d, sizeof(d), 0) != S_OK || !d) {} q->Release(); }
bool zhTreeTimeOn() { static int on = -1; if (on < 0) on = getenv("ZH_TEST_TREETIME") ? 1 : 0; return on == 1; }
void zhTreeTimeBegin()
{
	if (!ZtDev) return;
	if (!ZtDis) { D3D11_QUERY_DESC a = { D3D11_QUERY_TIMESTAMP_DISJOINT, 0 }, b = { D3D11_QUERY_TIMESTAMP, 0 }; ZtDev->CreateQuery(&a, &ZtDis); ZtDev->CreateQuery(&b, &ZtT0); ZtDev->CreateQuery(&b, &ZtT1); }
	ztIdle(); ZtCtx->Begin(ZtDis); ZtCtx->End(ZtT0);
}
void zhTreeTimeEnd()
{
	if (!ZtDis) return;
	ZtCtx->End(ZtT1); ZtCtx->End(ZtDis);
	D3D11_QUERY_DATA_TIMESTAMP_DISJOINT dj; UINT64 t0 = 0, t1 = 0;
	while (ZtCtx->GetData(ZtDis, &dj, sizeof(dj), 0) != S_OK) {}
	while (ZtCtx->GetData(ZtT0, &t0, sizeof(t0), 0) != S_OK) {}
	while (ZtCtx->GetData(ZtT1, &t1, sizeof(t1), 0) != S_OK) {}
	if (!dj.Disjoint && dj.Frequency) ZtTimes.push_back(double(t1 - t0) * 1e6 / double(dj.Frequency));
}
struct ZtReport { ~ZtReport() {
	const char* f = getenv("ZH_TEST_TREETIME"); if (!f || ZtTimes.empty()) return;
	std::vector<double> v = ZtTimes; std::sort(v.begin(), v.end()); double s = 0; for (double x : v) s += x;
	FILE* o = fopen(f, "a"); if (!o) return;
	fprintf(o, "%s n=%u mittel=%.2f median=%.2f\\n", getenv("ZH_TEST_TREE_OLDPS") ? "alt" : "neu", (unsigned)v.size(), s / v.size(), v[v.size() / 2]); fclose(o); } };
static ZtReport ZtReportAtExit;
namespace rhi { namespace { // ZH-TEST treetime end

void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)
'''
edits = {
 R: [('void D3D11Device::draw(uint32_t vertexCount, uint32_t firstVertex)\n', T),
     ('	m_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n', '	ZtDev = m_device.get(); ZtCtx = m_context.get(); // ZH-TEST treetime\n	m_context->DrawIndexed(indexCount, firstIndex, baseVertex);\n')],
 B: [('    context.drawIndexed(index_count, first_index, int32_t(DrawDevice.baseVertex));\n',
      '''    const bool ztTree = ActiveEffect == DrawEffect::Trees && zhTreeTimeOn(); // ZH-TEST treetime
    if (ztTree) zhTreeTimeBegin(); // ZH-TEST treetime
    context.drawIndexed(index_count, first_index, int32_t(DrawDevice.baseVertex));
    if (ztTree) zhTreeTimeEnd(); // ZH-TEST treetime
'''),
     ('static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;\n', 'static std::unique_ptr<rhi::Buffer> TreeConstantsBuffer;\nbool zhTreeTimeOn(); void zhTreeTimeBegin(); void zhTreeTimeEnd(); // ZH-TEST treetime\n'),
     ('        shaders.pixelShader = EffectShaders.treePixelShader[alpha_test].get();\n',
      '        shaders.pixelShader = getenv("ZH_TEST_TREE_OLDPS") ? MaterialShaders.pixelShaderFor(bits) : EffectShaders.treePixelShader[alpha_test].get(); // ZH-TEST treetime\n'),
     ('        shaders.id = 0x400 | alpha_test;\n', '        shaders.id = 0x400 | alpha_test | (getenv("ZH_TEST_TREE_OLDPS") ? 2 : 0); // ZH-TEST treetime\n')],
}
for p, es in edits.items():
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in es:
        x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
        assert s.count(x) == 1, (p, x[:60]); s = s.replace(x, y)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
print('treetime', sys.argv[2])
