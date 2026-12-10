// C-Laufzeit-Studie, Teil 2 (Aufgabe 33): (float)f((double)x) fuer ALLE 2^32 float-Bitmuster, x86 gegen x64.
// Je Block von 65536 Bitmustern ein Hash der Ergebnis-Bits; ein Python-Vergleich nennt die abweichenden Bloecke.
// Zwei-Argument-Funktionen (atan2, pow): Zufallswerte, Hash je Block von 65536 Paaren.
//   krt-alle.exe <ausgabe.bin> <funktion> [spiel]
//   funktion: sin cos tan acos asin atan exp log atan2 pow
#include <cfloat>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <thread>
#include <vector>

static bool g_spiel = false;
static void spielModus()
{
#if defined(_M_IX86)
	if (!g_spiel) return;
	_fpreset();
	unsigned int cur = _statusfp(), nv = cur; // wie setFPMode, je Thread
	nv = (nv & ~_MCW_RC) | (_RC_NEAR & _MCW_RC);
	nv = (nv & ~_MCW_PC) | (_PC_24 & _MCW_PC);
	_controlfp(nv, _MCW_PC | _MCW_RC);
#endif
}
static float f32(uint32_t u) { float f; memcpy(&f, &u, 4); return f; }
static uint32_t b32(float f) { uint32_t u; memcpy(&u, &f, 4); return u; }

typedef float (*Fn1)(float);
typedef float (*Fn2)(float, float);
// Genau die Form von WWMath::Sin(float) usw.; noinline, damit nichts zusammengefasst wird.
__declspec(noinline) static float fsin(float x) { return (float)sin((double)x); }
__declspec(noinline) static float fcos(float x) { return (float)cos((double)x); }
__declspec(noinline) static float ftan(float x) { return (float)tan((double)x); }
__declspec(noinline) static float facos(float x) { return (float)acos((double)x); }
__declspec(noinline) static float fasin(float x) { return (float)asin((double)x); }
__declspec(noinline) static float fatan(float x) { return (float)atan((double)x); }
__declspec(noinline) static float fexp(float x) { return (float)exp((double)x); }
__declspec(noinline) static float flog(float x) { return (float)log((double)x); }
__declspec(noinline) static float fatan2(float y, float x) { return (float)atan2((double)y, (double)x); }
__declspec(noinline) static float fpow(float x, float y) { return (float)pow((double)x, (double)y); }

static uint64_t mix(uint64_t h, uint32_t v) { h ^= v; h *= 0x100000001B3ull; return h; }

int main(int argc, char **argv)
{
	if (argc < 3) { puts("krt-alle.exe <ausgabe.bin> <funktion> [spiel]"); return 1; }
	g_spiel = argc > 3 && !strcmp(argv[3], "spiel");
	if (argc > 4) g_spiel = !strcmp(argv[3], "spiel");
	const char *fn = argv[2];
	Fn1 f1 = nullptr; Fn2 f2 = nullptr;
	if (!strcmp(fn, "sin")) f1 = fsin; else if (!strcmp(fn, "cos")) f1 = fcos; else if (!strcmp(fn, "tan")) f1 = ftan;
	else if (!strcmp(fn, "acos")) f1 = facos; else if (!strcmp(fn, "asin")) f1 = fasin; else if (!strcmp(fn, "atan")) f1 = fatan;
	else if (!strcmp(fn, "exp")) f1 = fexp; else if (!strcmp(fn, "log")) f1 = flog;
	else if (!strcmp(fn, "atan2")) f2 = fatan2; else if (!strcmp(fn, "pow")) f2 = fpow;
	else { puts("unbekannte Funktion"); return 1; }
	const uint32_t BLOCKS = 65536;
	std::vector<uint64_t> hashes(BLOCKS);
	const unsigned T = std::thread::hardware_concurrency() ? std::thread::hardware_concurrency() : 8;
	std::vector<std::thread> th;
	for (unsigned t = 0; t < T; ++t) {
		th.emplace_back([&, t] {
			spielModus();
			for (uint32_t blk = t; blk < BLOCKS; blk += T) {
				uint64_t h = 0xCBF29CE484222325ull;
				if (f1) {
					for (uint32_t lo = 0; lo < 65536; ++lo) {
						const float r = f1(f32((blk << 16) | lo));
						uint32_t rb = b32(r);
						if (r != r) rb = 0x7FC00000u; // NaN-Bits nicht vergleichen
						h = mix(h, rb);
					}
				} else {
					uint64_t s = 0x9E3779B97F4A7C15ull ^ ((uint64_t)blk * 0xD1B54A32D192ED03ull);
					for (uint32_t i = 0; i < 65536; ++i) {
						s ^= s << 13; s ^= s >> 7; s ^= s << 17;
						const uint32_t ua = (uint32_t)s, ub = (uint32_t)(s >> 32);
						float a, b;
						const int k = i & 3;
						const float ra = (float)((ua >> 8) / 16777216.0), rb2 = (float)((ub >> 8) / 16777216.0);
						if (k == 3) { a = f32(ua); b = f32(ub); }                       // beliebige Bits
						else if (f2 == fatan2) { a = -5000.f + 10000.f * ra; b = -5000.f + 10000.f * rb2; if (k == 2) { a *= 0.001f; } }
						else { a = k == 0 ? 2.f * ra : 1e5f * ra; b = k == 0 ? -4.f + 8.f * rb2 : (k == 1 ? (float)(int)(-4.f + 9.f * rb2) : rb2); }
						const float r = f2(a, b);
						uint32_t rb = b32(r);
						if (r != r) rb = 0x7FC00000u;
						h = mix(h, rb);
					}
				}
				hashes[blk] = h;
			}
		});
	}
	for (auto &x : th) x.join();
	if (argc > 4 && f2) {
		// Einzelwerte eines Blocks ausgeben: krt-alle.exe <aus.bin> <fn> spiel|-  <block>
		const uint32_t blk = (uint32_t)atol(argv[4]);
		spielModus();
		FILE *d = fopen(argv[1], "wb");
		uint64_t s = 0x9E3779B97F4A7C15ull ^ ((uint64_t)blk * 0xD1B54A32D192ED03ull);
		for (uint32_t i = 0; i < 65536; ++i) {
			s ^= s << 13; s ^= s >> 7; s ^= s << 17;
			const uint32_t ua = (uint32_t)s, ub = (uint32_t)(s >> 32);
			float a, b;
			const int k = i & 3;
			const float ra = (float)((ua >> 8) / 16777216.0), rb2 = (float)((ub >> 8) / 16777216.0);
			if (k == 3) { a = f32(ua); b = f32(ub); }
			else if (f2 == fatan2) { a = -5000.f + 10000.f * ra; b = -5000.f + 10000.f * rb2; if (k == 2) { a *= 0.001f; } }
			else { a = k == 0 ? 2.f * ra : 1e5f * ra; b = k == 0 ? -4.f + 8.f * rb2 : (k == 1 ? (float)(int)(-4.f + 9.f * rb2) : rb2); }
			const float r = f2(a, b);
			fwrite(&a, 4, 1, d); fwrite(&b, 4, 1, d); fwrite(&r, 4, 1, d);
		}
		fclose(d);
		return 0;
	}
	FILE *f = fopen(argv[1], "wb");
	if (!f) return 2;
	fwrite(hashes.data(), 8, BLOCKS, f);
	fclose(f);
	return 0;
}
