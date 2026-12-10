// GameMath-Studie (nach Aufgabe 33): gm_*-Funktionen x86 (FPU wie setFPMode) gegen x64, Block-Hashes wie krt-alle.
// Gelinkt gegen die gm.lib aus build/win32 bzw. build/win64 (GameMath 59f7ccd4, wie das Spiel sie baut).
//   gm-alle.exe <ausgabe.bin> <art>:<funktion> [spiel] [block]
//   art f1  : float-Funktion, alle 2^32 float-Bitmuster
//       d1  : double-Funktion, alle 2^32 float-Bitmuster als double (so ruft die Logik sie meist)
//       d1r : double-Funktion, 2^32 beliebige double-Bitmuster (Zufall)
//       f2  : float-Funktion mit zwei Argumenten, 2^32 Zufallspaare (3/4 Spielbereich, 1/4 beliebige Bits)
//       d2  : dasselbe fuer double (Argumente aus float erweitert, jeder 4. Paar beliebige double-Bits)
//   Mit [block]: statt der Hashes die Einzelwerte dieses Blocks (Eingaben und Ergebnis-Bits).
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <float.h>
#include <string>
#include <thread>
#include <vector>
#include <gmath.h>

static bool g_spiel = false;
static void spielModus()
{
#if defined(_M_IX86)
	if (!g_spiel) return;
	_fpreset();
	unsigned int cur = _statusfp(), nv = cur; // genau wie setFPMode (GameLogic.cpp), je Thread
	nv = (nv & ~_MCW_RC) | (_RC_NEAR & _MCW_RC);
	nv = (nv & ~_MCW_PC) | (_PC_24 & _MCW_PC);
	_controlfp(nv, _MCW_PC | _MCW_RC);
#endif
}
static float f32(uint32_t u) { float f; memcpy(&f, &u, 4); return f; }
static double f64(uint64_t u) { double f; memcpy(&f, &u, 8); return f; }
static uint64_t bitsF(float f) { if (f != f) return 0x7FC00000u; uint32_t u; memcpy(&u, &f, 4); return u; }
static uint64_t bitsD(double f) { if (f != f) return 0x7FF8000000000000ull; uint64_t u; memcpy(&u, &f, 8); return u; }

struct Fn { const char *name; char kind; float (*f1)(float); double (*d1)(double); float (*f2)(float, float); double (*d2)(double, double); long (*lf)(float); long (*ld)(double); };
static const Fn FNS[] = {
	{"sinf",'f',gm_sinf}, {"cosf",'f',gm_cosf}, {"tanf",'f',gm_tanf}, {"asinf",'f',gm_asinf}, {"acosf",'f',gm_acosf},
	{"atanf",'f',gm_atanf}, {"expf",'f',gm_expf}, {"logf",'f',gm_logf}, {"log10f",'f',gm_log10f}, {"sqrtf",'f',gm_sqrtf},
	{"sinhf",'f',gm_sinhf}, {"coshf",'f',gm_coshf}, {"tanhf",'f',gm_tanhf}, {"ceilf",'f',gm_ceilf}, {"floorf",'f',gm_floorf}, {"fabsf",'f',gm_fabsf},
	{"sin",'d',nullptr,gm_sin}, {"cos",'d',nullptr,gm_cos}, {"tan",'d',nullptr,gm_tan}, {"asin",'d',nullptr,gm_asin}, {"acos",'d',nullptr,gm_acos},
	{"atan",'d',nullptr,gm_atan}, {"exp",'d',nullptr,gm_exp}, {"log",'d',nullptr,gm_log}, {"log10",'d',nullptr,gm_log10}, {"sqrt",'d',nullptr,gm_sqrt},
	{"sinh",'d',nullptr,gm_sinh}, {"cosh",'d',nullptr,gm_cosh}, {"tanh",'d',nullptr,gm_tanh}, {"ceil",'d',nullptr,gm_ceil}, {"floor",'d',nullptr,gm_floor}, {"fabs",'d',nullptr,gm_fabs},
	{"atan2f",'F',nullptr,nullptr,gm_atan2f}, {"powf",'F',nullptr,nullptr,gm_powf},
	{"atan2",'D',nullptr,nullptr,nullptr,gm_atan2}, {"pow",'D',nullptr,nullptr,nullptr,gm_pow},
	{"lrintf",'l',nullptr,nullptr,nullptr,nullptr,gm_lrintf}, {"lrint",'L',nullptr,nullptr,nullptr,nullptr,nullptr,gm_lrint},
};

static uint64_t mix(uint64_t h, uint64_t v) { h ^= v; h *= 0x100000001B3ull; return h; }
static uint64_t step(uint64_t &s) { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }

// Zufallspaar wie krt-alle (atan2: +-5000, pow: Basis 0..2 / 0..1e5, Exponent -4..4 / ganzzahlig / 0..1)
static void pair(uint64_t &s, uint32_t i, bool isAtan2, bool dbl, double &a, double &b)
{
	const uint64_t r = step(s);
	const uint32_t ua = (uint32_t)r, ub = (uint32_t)(r >> 32);
	const int k = i & 3;
	const float ra = (float)((ua >> 8) / 16777216.0), rb = (float)((ub >> 8) / 16777216.0);
	float fa, fb;
	if (k == 3) {
		if (dbl) { const uint64_t r2 = step(s); a = f64(r); b = f64(r2); return; }
		fa = f32(ua); fb = f32(ub);
	} else if (isAtan2) { fa = -5000.f + 10000.f * ra; fb = -5000.f + 10000.f * rb; if (k == 2) fa *= 0.001f; }
	else { fa = k == 0 ? 2.f * ra : 1e5f * ra; fb = k == 0 ? -4.f + 8.f * rb : (k == 1 ? (float)(int)(-4.f + 9.f * rb) : rb); }
	a = fa; b = fb;
}

static uint64_t one(const Fn &f, const std::string &art, uint32_t blk, uint32_t lo, uint64_t &s, double *inA, double *inB)
{
	const uint32_t u = (blk << 16) | lo;
	if (art == "f1") { const float x = f32(u); if (inA) *inA = x; return f.kind == 'l' ? (uint64_t)(uint32_t)f.lf(x) : bitsF(f.f1(x)); }
	if (art == "d1") { const double x = f32(u); if (inA) *inA = x; return f.kind == 'L' ? (uint64_t)(uint32_t)f.ld(x) : bitsD(f.d1(x)); }
	if (art == "d1r") { const double x = f64(step(s)); if (inA) *inA = x; return f.kind == 'L' ? (uint64_t)(uint32_t)f.ld(x) : bitsD(f.d1(x)); }
	double a, b;
	const bool isAtan2 = !strncmp(f.name, "atan2", 5);
	pair(s, lo, isAtan2, art == "d2", a, b);
	if (inA) { *inA = a; *inB = b; }
	if (art == "f2") return bitsF(f.f2((float)a, (float)b));
	return bitsD(f.d2(a, b));
}

int main(int argc, char **argv)
{
	if (argc < 3) { puts("gm-alle.exe <ausgabe.bin> <art>:<funktion> [spiel] [block]"); return 1; }
	g_spiel = argc > 3 && !strcmp(argv[3], "spiel");
	std::string spec = argv[2]; const size_t c = spec.find(':');
	if (c == std::string::npos) { puts("art:funktion"); return 1; }
	const std::string art = spec.substr(0, c), name = spec.substr(c + 1);
	const Fn *fn = nullptr;
	for (const Fn &f : FNS) if (name == f.name) fn = &f;
	if (!fn) { puts("unbekannte Funktion"); return 1; }
	const bool ok = (art == "f1" && (fn->kind == 'f' || fn->kind == 'l')) || ((art == "d1" || art == "d1r") && (fn->kind == 'd' || fn->kind == 'L'))
		|| (art == "f2" && fn->kind == 'F') || (art == "d2" && fn->kind == 'D');
	if (!ok) { puts("art passt nicht zur funktion"); return 1; }
	const uint32_t BLOCKS = 65536;
	auto seed = [](uint32_t blk) { return 0x9E3779B97F4A7C15ull ^ ((uint64_t)blk * 0xD1B54A32D192ED03ull); };
	if (argc > 4) {
		spielModus();
		const uint32_t blk = (uint32_t)atol(argv[4]);
		FILE *d = fopen(argv[1], "wb");
		uint64_t s = seed(blk);
		for (uint32_t lo = 0; lo < 65536; ++lo) {
			double a = 0, b = 0;
			const uint64_t r = one(*fn, art, blk, lo, s, &a, &b);
			fwrite(&a, 8, 1, d); fwrite(&b, 8, 1, d); fwrite(&r, 8, 1, d);
		}
		fclose(d);
		return 0;
	}
	std::vector<uint64_t> hashes(BLOCKS);
	const unsigned T = std::thread::hardware_concurrency() ? std::thread::hardware_concurrency() : 8;
	std::vector<std::thread> th;
	for (unsigned t = 0; t < T; ++t) {
		th.emplace_back([&, t] {
			spielModus();
			for (uint32_t blk = t; blk < BLOCKS; blk += T) {
				uint64_t h = 0xCBF29CE484222325ull, s = seed(blk);
				for (uint32_t lo = 0; lo < 65536; ++lo) h = mix(h, one(*fn, art, blk, lo, s, nullptr, nullptr));
				hashes[blk] = h;
			}
		});
	}
	for (auto &x : th) x.join();
	FILE *f = fopen(argv[1], "wb");
	if (!f) return 2;
	fwrite(hashes.data(), 8, BLOCKS, f);
	fclose(f);
	return 0;
}
