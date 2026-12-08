// Compares DDS_Format_To_WW3DFormat (ddsfile.cpp, neu.inc) with the old
// D3DFormat_To_WW3DFormat (formconv.cpp) for 0..0x7fffffff. Above that the old function
// indexes its table with a negative number (D3DFORMAT is a signed enum) and reads
// outside of it; the new one must return WW3D_FORMAT_UNKNOWN there.
#include <cstdio>
#include "formconv.h"
namespace neu {
#include "neu.inc"
}
int main()
{
	Init_D3D_To_WW3_Conversion();
	unsigned long long bad = 0, known = 0;
	unsigned v = 0;
	do {
		WW3DFormat a = D3DFormat_To_WW3DFormat((D3DFORMAT)v);
		WW3DFormat b = neu::DDS_Format_To_WW3DFormat(v);
		if (a != WW3D_FORMAT_UNKNOWN) ++known;
		if (a != b) { if (bad < 10) printf("anders: %u alt %d neu %d\n", v, a, b); ++bad; }
	} while (++v != 0x80000000u);
	for (unsigned w = 0x80000000u; w != 0; ++w) {
		if (neu::DDS_Format_To_WW3DFormat(w) != WW3D_FORMAT_UNKNOWN) {
			if (bad < 10) printf("oben bekannt: %u\n", w);
			++bad;
		}
	}
	printf("Abweichungen: %llu; Werte mit bekanntem Format (alt): %llu\n", bad, known);
	return bad != 0;
}
