// C-Laufzeit-Studie (Aufgabe 28/33), nur Messung.
// Rechnet jede Mathe-Funktion der C-Laufzeit genau in der Form, in der Logik und WWMath sie aufrufen
// (z. B. WWMath::Sin(float) = (float)sin((double)x)), und schreibt die Ergebnis-Bits als Binaerdatei.
// Ein Python-Vergleich zeigt dann x86 gegen x64.
//   krt-studie.exe <ausgabe.bin> <anzahl> [spiel]
//   "spiel" (nur x86): FPU wie setFPMode (24 Bit, Runden zum Naechsten) vor dem Rechnen.
// Zusaetzlich: tabellen.bin = die vier Tabellen aus WWMath::Init (RETAIL_COMPATIBLE_CRC-Zweig).
//   krt-studie.exe <tabellen.bin> 0 [spiel]  -> nur Tabellen
#include <cfloat>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>

static uint64_t s = 0x9E3779B97F4A7C15ull;
static uint64_t next() { s ^= s << 13; s ^= s >> 7; s ^= s << 17; return s; }
static float uni(float a, float b) { return a + (b - a) * (float)((next() >> 40) / 16777216.0); }
static float anyBits()
{
	for (;;) {
		uint32_t u = (uint32_t)next();
		float f; memcpy(&f, &u, 4);
		if (std::isfinite(f)) return f;
	}
}
static uint32_t fb(float f) { uint32_t u; memcpy(&u, &f, 4); return u; }
static uint64_t db(double d) { uint64_t u; memcpy(&u, &d, 8); return u; }

// Volatile, damit der Compiler nichts zur Uebersetzungszeit ausrechnet oder umformt.
static volatile float vf1, vf2;
static volatile double vd1, vd2;

enum { NF = 28 };
static const char *const NAMES[NF] = {
	// Trig.cpp (Lib) und WWMath::Sinf/Cosf/Acosf/Asinf/Atan2f/Powf/Expf/Logf/Atanf/Tanf (float-Funktion)
	"sinf", "cosf", "tanf", "acosf", "asinf", "atanf", "atan2f", "powf", "expf", "logf",
	// WWMath::Sin/Cos/Tan/Acos/Asin/Atan/Atan2(float) = (float)f((double)x)
	"(f)sin(d)", "(f)cos(d)", "(f)tan(d)", "(f)acos(d)", "(f)asin(d)", "(f)atan(d)", "(f)atan2(d,d)",
	// double-Fassungen (WWMath::...(double), WWMath::Pow, direkte Aufrufe)
	"sin", "cos", "tan", "acos", "asin", "atan", "atan2", "pow", "exp", "log",
	// Pow mit float-Argumenten (WWMath::Pow(Real,Real) -> double), Ergebnis wieder float
	"(f)pow(f,f)",
};

static void tables(FILE *f)
{
	const int ARC = 1024, SIN = 1024;
	const float PI = 3.141592654f; // WWMATH_PI
	for (int a = 0; a < ARC; ++a) {
		float cv = float(a - ARC / 2) * (1.0f / (ARC / 2));
		vf1 = cv;
		float ac = (float)acos(vf1), as = (float)asin(vf1); // _FastAcosTable[a]=acos(cv) (float = double)
		uint32_t r[2] = { fb(ac), fb(as) };
		fwrite(r, sizeof(r), 1, f);
	}
	for (int a = 0; a < SIN; ++a) {
		float cv = (float)a * 2.0f * PI / SIN;
		vf1 = cv;
		float sv = (float)sin(vf1);
		float inv = a > 0 ? 1.0f / sv : FLT_MAX;
		uint32_t r[2] = { fb(sv), fb(inv) };
		fwrite(r, sizeof(r), 1, f);
	}
}

int main(int argc, char **argv)
{
	if (argc < 3) { puts("krt-studie.exe <ausgabe.bin> <anzahl> [spiel]"); return 1; }
	long n = atol(argv[2]);
	if (argc > 3 && !strcmp(argv[3], "spiel")) {
#if defined(_M_IX86)
		_fpreset();
		unsigned int cur = _statusfp(), nv = cur; // genau wie setFPMode
		nv = (nv & ~_MCW_RC) | (_RC_NEAR & _MCW_RC);
		nv = (nv & ~_MCW_PC) | (_PC_24 & _MCW_PC);
		_controlfp(nv, _MCW_PC | _MCW_RC);
#else
		puts("spiel gibt es nur unter x86"); return 1;
#endif
	}
	FILE *f = fopen(argv[1], "wb");
	if (!f) return 2;
	if (n == 0) { tables(f); fclose(f); return 0; }
	for (long i = 0; i < n; ++i) {
		const int k = i & 3; // 3 von 4 Werten im Spielbereich, jeder 4. beliebige Bits
		float ang = k == 3 ? anyBits() : (k == 0 ? uni(-6.2832f, 6.2832f) : (k == 1 ? uni(-1000.0f, 1000.0f) : uni(-0.1f, 0.1f)));
		float one;
		if (k == 3) one = anyBits();
		else if (k == 2) { const float m = uni(0.99f, 1.0f); one = (next() & 1) ? m : -m; }
		else one = uni(-1.0f, 1.0f);
		const float y = k == 3 ? anyBits() : uni(-5000.0f, 5000.0f);
		const float x = k == 3 ? anyBits() : uni(-5000.0f, 5000.0f);
		float pb = k == 3 ? fabsf(anyBits()) : (k == 0 ? uni(0.0f, 2.0f) : uni(0.0f, 1e5f));
		float pe = k == 3 ? anyBits() : (k == 0 ? uni(-4.0f, 4.0f) : (k == 1 ? (float)(int)uni(-4.0f, 5.0f) : uni(0.0f, 1.0f)));
		float e = k == 3 ? anyBits() : uni(-20.0f, 20.0f);
		float lp = k == 3 ? fabsf(anyBits()) : uni(1e-6f, 1e6f);
		// doubles: wie im Spiel meist aus float erweitert, jeder 4. Wert mit vollen 53 Bit
		double dang = (double)ang;
		if (k == 3) { const float d1 = uni(-6.2832f, 6.2832f); const float d2 = uni(-1e-7f, 1e-7f); dang = (double)d1 + (double)d2; } // feste Reihenfolge der Zufallszahlen
		double done = k == 3 ? (double)uni(-1.0f, 1.0f) * 0.99999999 : (double)one;

		uint64_t r[NF];
		vf1 = ang; r[0] = fb(sinf(vf1));
		vf1 = ang; r[1] = fb(cosf(vf1));
		vf1 = ang; r[2] = fb(tanf(vf1));
		vf1 = one; r[3] = fb(acosf(vf1));
		vf1 = one; r[4] = fb(asinf(vf1));
		vf1 = y;   r[5] = fb(atanf(vf1));
		vf1 = y; vf2 = x; r[6] = fb(atan2f(vf1, vf2));
		vf1 = pb; vf2 = pe; r[7] = fb(powf(vf1, vf2));
		vf1 = e;  r[8] = fb(expf(vf1));
		vf1 = lp; r[9] = fb(logf(vf1));

		vf1 = ang; r[10] = fb((float)sin((double)vf1));
		vf1 = ang; r[11] = fb((float)cos((double)vf1));
		vf1 = ang; r[12] = fb((float)tan((double)vf1));
		vf1 = one; r[13] = fb((float)acos((double)vf1));
		vf1 = one; r[14] = fb((float)asin((double)vf1));
		vf1 = y;   r[15] = fb((float)atan((double)vf1));
		vf1 = y; vf2 = x; r[16] = fb((float)atan2((double)vf1, (double)vf2));

		vd1 = dang; r[17] = db(sin(vd1));
		vd1 = dang; r[18] = db(cos(vd1));
		vd1 = dang; r[19] = db(tan(vd1));
		vd1 = done; r[20] = db(acos(vd1));
		vd1 = done; r[21] = db(asin(vd1));
		vd1 = y;    r[22] = db(atan(vd1));
		vd1 = y; vd2 = x; r[23] = db(atan2(vd1, vd2));
		vd1 = pb; vd2 = pe; r[24] = db(pow(vd1, vd2));
		vd1 = e;  r[25] = db(exp(vd1));
		vd1 = lp; r[26] = db(log(vd1));
		vf1 = pb; vf2 = pe; r[27] = fb((float)pow((double)vf1, (double)vf2));

		// Eingaben mitschreiben, damit Ausreisser angesehen werden koennen
		uint32_t in[8] = { fb(ang), fb(one), fb(y), fb(x), fb(pb), fb(pe), fb(e), fb(lp) };
		uint64_t din[2] = { db(dang), db(done) };
		fwrite(in, sizeof(in), 1, f);
		fwrite(din, sizeof(din), 1, f);
		fwrite(r, sizeof(r), 1, f);
	}
	fclose(f);
	return 0;
}
