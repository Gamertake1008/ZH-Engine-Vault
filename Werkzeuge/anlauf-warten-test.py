"""TEST ONLY (Zeitrauschen, nach Aufgabe 38): Mit ZH_TEST_WARMUP=<ms> wartet die DX11-exe nach jedem der ersten
ZH_TEST_WARMUP_FRAMES (Standard 20) gezeigten Bilder <ms> Millisekunden auf der CPU (Sleep, kein Warten auf die GPU),
danach laeuft alles normal schnell. Verschwindet ein Zeitrauschen spaeter im Spiel trotzdem, kommt es von etwas
Einmaligem am Anfang (z. B. Shader-Uebersetzung im Treiber), nicht von jedem Bild.
Nie einchecken.   python anlauf-warten-test.py <engine> apply|revert"""
import sys
p = sys.argv[1] + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp'
a = '''void Renderer::End_Scene(bool flip_frame)
{
    WWASSERT(Is_Main_Thread());
'''
b = a + '''    { static int zn = 0; const char* zw = getenv("ZH_TEST_WARMUP"); const char* zf = getenv("ZH_TEST_WARMUP_FRAMES"); // ZH-TEST warmup
      if (zw && flip_frame && zn++ < (zf ? atoi(zf) : 20)) Sleep((DWORD)atoi(zw)); }
'''
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
assert s.count(x) == 1; s = s.replace(x, y)
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('warmup', sys.argv[2])
