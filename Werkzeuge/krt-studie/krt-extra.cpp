// C-Laufzeit-Studie, Zusatz (Aufgabe 33), alle 2^32 float-Bitmuster, Hash je Block von 65536 wie krt-alle.
//   krt-extra.exe <ausgabe.bin> <modus> [spiel]
//   pow2   : pow((double)x, 2.0) als double-Bits (WWMath::Pow(Real, 2) in PartitionManager/BuildAssistant/POWTruck)
//   fsin87 : x87 fsin wie Sinf_Legacy (nur x86)     fcos87 : x87 fcos wie Cosf_Legacy (nur x86)
//   sin, cos: (float)sin((double)x) wie krt-alle (Gegenstueck unter x64)
// Zusaetzlich zaehlt pow2, wie oft pow(x,2) != x*x ist (Ausgabe auf die Konsole).
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <thread>
#include <vector>
#include <atomic>

static bool g_spiel = false;
static void spielModus()
{
#if defined(_M_IX86)
	if (!g_spiel) return;
	_fpreset();
	unsigned int cur = _statusfp(), nv = cur;
	nv = (nv & ~_MCW_RC) | (_RC_NEAR & _MCW_RC);
	nv = (nv & ~_MCW_PC) | (_PC_24 & _MCW_PC);
	_controlfp(nv, _MCW_PC | _MCW_RC);
#endif
}
static float f32(uint32_t u) { float f; memcpy(&f, &u, 4); return f; }
static uint32_t b32(float f) { uint32_t u; memcpy(&u, &f, 4); return u; }
static uint64_t b64(double f) { uint64_t u; memcpy(&u, &f, 8); return u; }

#if defined(_M_IX86)
__declspec(noinline) static float fsin87(float val)
{
	float retval;
	__asm {
		fld [val]
		fsin
		fstp [retval]
	}
	return retval;
}
__declspec(noinline) static float fcos87(float val)
{
	float retval;
	__asm {
		fld [val]
		fcos
		fstp [retval]
	}
	return retval;
}
#endif
__declspec(noinline) static float fsin(float x) { return (float)sin((double)x); }
__declspec(noinline) static float fcos(float x) { return (float)cos((double)x); }
__declspec(noinline) static double dpow2(float x) { return pow((double)x, 2); }

static uint64_t mix(uint64_t h, uint64_t v) { h ^= v; h *= 0x100000001B3ull; return h; }

int main(int argc, char **argv)
{
	if (argc < 3) { puts("krt-extra.exe <ausgabe.bin> <modus> [spiel]"); return 1; }
	g_spiel = argc > 3 && !strcmp(argv[3], "spiel");
	const char *m = argv[2];
	float (*f1)(float) = nullptr; bool p2 = false;
	if (!strcmp(m, "sin")) f1 = fsin; else if (!strcmp(m, "cos")) f1 = fcos; else if (!strcmp(m, "pow2")) p2 = true;
#if defined(_M_IX86)
	else if (!strcmp(m, "fsin87")) f1 = fsin87; else if (!strcmp(m, "fcos87")) f1 = fcos87;
#endif
	else { puts("unbekannter Modus"); return 1; }
	const uint32_t BLOCKS = 65536;
	std::vector<uint64_t> hashes(BLOCKS);
	std::atomic<uint64_t> notSq{0};
	const unsigned T = std::thread::hardware_concurrency() ? std::thread::hardware_concurrency() : 8;
	std::vector<std::thread> th;
	for (unsigned t = 0; t < T; ++t) {
		th.emplace_back([&, t] {
			spielModus();
			uint64_t ns = 0;
			for (uint32_t blk = t; blk < BLOCKS; blk += T) {
				uint64_t h = 0xCBF29CE484222325ull;
				for (uint32_t lo = 0; lo < 65536; ++lo) {
					const float x = f32((blk << 16) | lo);
					if (p2) {
						const double r = dpow2(x);
						const double sq = (double)x * (double)x;
						if (r == r && b64(r) != b64(sq)) ++ns;
						h = mix(h, r != r ? 0x7FF8000000000000ull : b64(r));
					} else {
						const float r = f1(x);
						h = mix(h, r != r ? 0x7FC00000u : b32(r));
					}
				}
				hashes[blk] = h;
			}
			notSq += ns;
		});
	}
	for (auto &x : th) x.join();
	if (p2) printf("pow(x,2) != x*x: %llu\n", (unsigned long long)notSq.load());
	FILE *f = fopen(argv[1], "wb");
	if (!f) return 2;
	fwrite(hashes.data(), 8, BLOCKS, f);
	fclose(f);
	return 0;
}
