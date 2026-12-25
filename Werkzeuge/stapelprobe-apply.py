"""TEST-ONLY: Wo geht die Zeit in TheMessageStream->propagateMessages() hin (Maus, Auswahl, Befehle)? Nie committen.
  python stapelprobe-apply.py <repo>   Zurücksetzen: git checkout auf GameEngine.cpp
  ZH_STAPEL=<Datei>: jede Millisekunde ein Aufrufstapel, solange die Stelle läuft (Adressen relativ zur exe), dazu je Bild über 5 ms die Auswahl. Auswertung: stapelprobe.py.
  ZH_STAPELALLES=1: Stapel über das ganze Bild, mit Bildnummer. Auswertung nur der langsamen Bilder: stapelprobe-spitzen.py."""
import sys
p = sys.argv[1] + '/GeneralsMD/Code/GameEngine/Source/Common/GameEngine.cpp'
s = open(p, 'rb').read().decode('latin-1')
nl = '\r\n' if '\r\n' in s else '\n'
s = s.replace('\r\n', '\n')
C = r'''// TEST-ONLY Stapelprobe
#include <windows.h>
#include <map>
#include <string>
#include "GameClient/Drawable.h"
#include "GameLogic/Object.h"
#include "Common/ThingTemplate.h"
static volatile LONG s_probeAn = 0; static HANDLE s_haupt = nullptr; static FILE *s_stapel = nullptr;
static DWORD WINAPI probeFaden(LPVOID)
{
	const DWORD64 basis = (DWORD64)GetModuleHandle(nullptr);
	for (;;)
	{
		Sleep(1); if (!s_probeAn) continue; DWORD64 pc[48]; int n = 0;
		if (SuspendThread(s_haupt) == (DWORD)-1) continue;
		CONTEXT c; memset(&c, 0, sizeof(c)); c.ContextFlags = CONTEXT_FULL;
		if (s_probeAn && GetThreadContext(s_haupt, &c)) while (n < 48 && c.Rip) { pc[n++] = c.Rip; DWORD64 b; PRUNTIME_FUNCTION r = RtlLookupFunctionEntry(c.Rip, &b, nullptr); if (!r) { c.Rip = *(DWORD64 *)c.Rsp; c.Rsp += 8; } else { PVOID h; DWORD64 e; RtlVirtualUnwind(UNW_FLAG_NHANDLER, b, c.Rip, r, &c, &h, &e, nullptr); } }
		ResumeThread(s_haupt);
		if (n) { fprintf(s_stapel, "S"); for (int i = 0; i < n; ++i) fprintf(s_stapel, " %llx", (unsigned long long)(pc[i] - basis)); fprintf(s_stapel, "\n"); }
	}
}
static void probeNachrichten()
{
	static const char *aus = getenv("ZH_STAPEL"); if (!aus) { TheMessageStream->propagateMessages(); return; }
	if (!s_stapel) { s_stapel = fopen(aus, "w"); DuplicateHandle(GetCurrentProcess(), GetCurrentThread(), GetCurrentProcess(), &s_haupt, 0, FALSE, DUPLICATE_SAME_ACCESS); timeBeginPeriod(1); CreateThread(nullptr, 0, probeFaden, nullptr, 0, nullptr); }
	LARGE_INTEGER a, b, q; QueryPerformanceCounter(&a); static const bool alles = getenv("ZH_STAPELALLES") != nullptr; s_probeAn = 1; TheMessageStream->propagateMessages(); if (!alles) s_probeAn = 0; QueryPerformanceCounter(&b); QueryPerformanceFrequency(&q); const double ms = (b.QuadPart - a.QuadPart) * 1000.0 / q.QuadPart;
	if (ms > 5) { std::map<std::string, int> w; const DrawableList *l = TheInGameUI->getAllSelectedDrawables(); for (DrawableListCIt i = l->begin(); i != l->end(); ++i) if ((*i)->getObject()) ++w[(*i)->getObject()->getTemplate()->getName().str()]; std::string t; for (auto &x : w) t += " " + std::to_string(x.second) + "x" + x.first; fprintf(s_stapel, "B %u %.1f%s\n", TheGameLogic->getFrame(), ms, t.c_str()); }
}
'''
for a, b in (('void GameEngine::update()\n', C + 'void GameEngine::update()\n'), ('			TheMessageStream->propagateMessages();\n', '			probeNachrichten(); // TEST-ONLY\n')):
    assert s.count(a) == 1, (a, s.count(a))
    s = s.replace(a, b)
open(p, 'wb').write(s.replace('\n', nl).encode('latin-1'))
print('Stapelprobe drin')
