"""TEST ONLY (Kollege, 64 Bit): Mit ZH_TEST_VEH=<datei> schreibt ein Vectored Exception Handler bei jeder
Zugriffsverletzung die Stelle (Offset zur exe bzw. Modulname+Offset) und die Aufrufkette (RtlCaptureStackBackTrace)
in die Datei. Fuer Abstuerze, die der Absturz-Handler des Spiels nicht mehr sieht (z. B. beim Beenden).
Auswerten: python veh-auswertung.py <datei> <exe-mit-pdb>.   Nie einchecken.
  python veh-test.py <engine> apply|revert"""
import sys
E, mode = sys.argv[1], sys.argv[2]
P = E + '/GeneralsMD/Code/Main/WinMain.cpp'
OLD = '''Int APIENTRY WinMain( HINSTANCE hInstance, HINSTANCE hPrevInstance,
                      LPSTR lpCmdLine, Int nCmdShow )
{
	Int exitcode = 1;
'''
NEW = '''// ZH-TEST veh begin
static LONG CALLBACK zhTestVeh(EXCEPTION_POINTERS* ep)
{
	if (ep->ExceptionRecord->ExceptionCode != EXCEPTION_ACCESS_VIOLATION) return EXCEPTION_CONTINUE_SEARCH;
	const char* fn = getenv("ZH_TEST_VEH"); if (!fn) return EXCEPTION_CONTINUE_SEARCH;
	FILE* f = fopen(fn, "a"); if (!f) return EXCEPTION_CONTINUE_SEARCH;
	auto out = [f](const char* what, void* a) {
		HMODULE m = nullptr; char name[MAX_PATH] = "?";
		if (GetModuleHandleExA(GET_MODULE_HANDLE_EX_FLAG_FROM_ADDRESS | GET_MODULE_HANDLE_EX_FLAG_UNCHANGED_REFCOUNT, (LPCSTR)a, &m)) GetModuleFileNameA(m, name, MAX_PATH);
		const char* s = strrchr(name, '\\\\'); s = s ? s + 1 : name;
		fprintf(f, "%s %s+0x%llX\\n", what, s, (unsigned long long)((char*)a - (char*)m));
	};
	fprintf(f, "AV lesen/schreiben %llu Adresse 0x%llX\\n", (unsigned long long)ep->ExceptionRecord->ExceptionInformation[0], (unsigned long long)ep->ExceptionRecord->ExceptionInformation[1]);
	out("Stelle", ep->ExceptionRecord->ExceptionAddress);
	void* frames[48]; const USHORT n = RtlCaptureStackBackTrace(0, 48, frames, nullptr);
	for (USHORT i = 0; i < n; ++i) out("  ", frames[i]);
	fclose(f);
	return EXCEPTION_CONTINUE_SEARCH;
}
// ZH-TEST veh end

Int APIENTRY WinMain( HINSTANCE hInstance, HINSTANCE hPrevInstance,
                      LPSTR lpCmdLine, Int nCmdShow )
{
	if (getenv("ZH_TEST_VEH")) AddVectoredExceptionHandler(1, zhTestVeh); // ZH-TEST veh
	Int exitcode = 1;
'''
raw = open(P, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
if mode == 'apply':
    assert s.count(OLD) == 1; s = s.replace(OLD, NEW)
else:
    assert s.count(NEW) == 1; s = s.replace(NEW, OLD)
if crlf: s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8')); print(mode, 'ok')
