// A5: does a plain float C++ copy of the x87 Inv_Sqrt_Legacy (wwmath.h) give the same bits
// as the asm, with the game's FPU mode (24 bit, round to nearest)? x86 only.
#include <cfloat>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>

static uint64_t s = 0x9E3779B97F4A7C15ull;
static uint64_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
static uint32_t bits(float f) { uint32_t u; memcpy(&u, &f, 4); return u; }
static float fromBits(uint32_t u) { float f; memcpy(&f, &u, 4); return f; }

static float asmInvSqrt(float a)
{
	float retval;
	__asm {
		mov		eax, 0be6eb508h
		mov		DWORD PTR [esp-12],03fc00000h
		sub		eax, DWORD PTR [a]
		sub		DWORD PTR [a], 800000h
		shr		eax, 1
		mov		DWORD PTR [esp-8], eax
		fld		DWORD PTR [esp-8]
		fmul	st, st
		fld		DWORD PTR [esp-8]
		fxch	st(1)
		fmul	DWORD PTR [a]
		fld		DWORD PTR [esp-12]
		fld		st(0)
		fsub	st,st(2)
		fld		st(1)
		fxch	st(1)
		fmul	st(3),st
		fmul	st(3),st
		fmulp	st(4),st
		fsub	st,st(2)
		fmul	st(2),st
		fmul	st(3),st
		fmulp	st(2),st
		fxch	st(1)
		fsubp	st(1),st
		fmulp	st(1), st
		fstp retval
	}
	return retval;
}

// The same steps in float, no x87: what an x64 build could use.
static float emulInvSqrt(float a)
{
	const uint32_t ab = bits(a);
	const float r = fromBits((0xBE6EB508u - ab) >> 1);
	const float y0 = fromBits(ab - 0x800000u);
	float y = (r * r) * y0;
	float x = r;
	float k = 1.5f - y;
	y = (y * k) * k;
	x = x * k;
	k = 1.5f - y;
	y = (y * k) * k;
	x = x * k;
	k = 1.5f - y;
	return x * k;
}

int main(int argc, char** argv)
{
	unsigned int old;
	_controlfp_s(&old, _PC_24 | _RC_NEAR, _MCW_PC | _MCW_RC);
	long long n = 0, diff = 0, diffNormal = 0, diffMid = 0; float lowMid = 3.4e38f, highMid = 0;
	float firstBad = 0;
	auto check = [&](float a, bool normalRange) {
		float p = asmInvSqrt(a), q = emulInvSqrt(a);
		++n;
		if (bits(p) != bits(q) && !(p != p && q != q)) {
			if (!diff) firstBad = a;
			++diff;
			if (normalRange) ++diffNormal;
			if (a >= 1.0e-30f && a <= 1.0e30f) { ++diffMid; if (a < lowMid) lowMid = a; if (a > highMid) highMid = a; }
		}
	};
	// every positive float bit pattern (finite)
	for (uint32_t u = 0; u < 0x7F800000u; u += (argc > 1 ? 1 : 7)) check(fromBits(u), u >= 0x00800000u && u < 0x7E800000u);
	// game-like lengths
	for (int i = 0; i < 20000000; ++i) check((float)((next() >> 40) / 16777216.0) * 1.0e6f, true);
	_controlfp_s(&old, _CW_DEFAULT, _MCW_PC | _MCW_RC);
	printf("1e-30..1e30: %lld anders (kleinstes %g, groesstes %g)\n", diffMid, lowMid, highMid);
	printf("%lld Werte, anders: %lld (davon normaler Bereich: %lld), erstes: %g (0x%08X)\n", n, diff, diffNormal, firstBad, bits(firstBad));
	return 0;
}
