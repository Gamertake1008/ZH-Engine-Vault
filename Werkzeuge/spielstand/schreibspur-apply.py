"""TEST-ONLY: Welche Codestelle schreibt welches Byte eines Spielstands? Nie committen. Dazu savetest.py apply.
  python schreibspur-apply.py <repo>;  ZH_SCHREIBSPUR=<Datei>: je Schreibzugriff Dateistelle, Groesse, Aufrufstapel.
Auswertung: schreibspur.py <Datei> <exe mit pdb> <A.sav> <B.sav>"""
import sys
p = sys.argv[1] + '/Core/GameEngine/Source/Common/System/XferSave.cpp'; s = open(p, 'rb').read()
a = b'void XferSave::xferImplementation( void *data, Int dataSize )'; assert s.count(a) == 1
s = s.replace(a, b'''#include <windows.h>
static void zhSpur(FILE *fp, Int n) { static const char *aus = getenv("ZH_SCHREIBSPUR"); static FILE *f = aus ? fopen(aus, "w") : nullptr; if (!f) return;
	static const char *basis = (const char *)GetModuleHandle(nullptr); void *st[10]; const int k = RtlCaptureStackBackTrace(2, 10, st, nullptr); fprintf(f, "%ld %d", ftell(fp), n); for (int i = 0; i < k; ++i) fprintf(f, " %llx", (unsigned long long)((const char *)st[i] - basis)); fprintf(f, "\\n"); fflush(f); }
''' + a)
a = b'	if( fwrite( data, dataSize, 1, m_fileFP ) != 1 )'; assert s.count(a) == 1
s = s.replace(a, b'	zhSpur( m_fileFP, dataSize );\n' + a); open(p, 'wb').write(s); print('ok')
