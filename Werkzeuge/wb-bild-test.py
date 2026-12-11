"""TEST ONLY (Aufgabe 42, Kollege): Der WorldBuilder liest sein Bild selbst aus, statt es per PrintWindow zu fotografieren
(PrintWindow sieht D3D8 auf NVIDIA nicht, und bei gesperrtem Bildschirm gibt es kein Bildschirmbild).
ZH_TEST_WBSHOT=<datei.bmp>: das erste fertige Bild (mit Beschriftungen, Rahmen, Lineal) nach ZH_TEST_WBSHOT_MS
(Standard 30000) ms ab dem ersten Bild wird vor End_Render mit Renderer::Read_Render_Target_Rect gelesen
(ZH_TEST_WBSHOT_W x ZH_TEST_WBSHOT_H, Standard 800 x 600, A8R8G8B8) und als 24-Bit-BMP geschrieben. Einmal je Start.
Nie einchecken.   python wb-bild-test.py <engine> apply|revert"""
import sys
E, mode = sys.argv[1], sys.argv[2]
P = E + '/GeneralsMD/Code/Tools/WorldBuilder/src/wbview3d.cpp'
OLD = '''		drawLabels(nullptr);


		WW3D::End_Render();
'''
NEW = '''		drawLabels(nullptr);

		// ZH-TEST wbshot begin
		if (getenv("ZH_TEST_WBSHOT")) {
			static DWORD zhStart = 0; static bool zhDone = false;
			if (zhStart == 0) zhStart = GetTickCount();
			const DWORD zhMs = getenv("ZH_TEST_WBSHOT_MS") ? (DWORD)atoi(getenv("ZH_TEST_WBSHOT_MS")) : 30000;
			if (!zhDone && GetTickCount() - zhStart >= zhMs) {
				zhDone = true;
				const int w = getenv("ZH_TEST_WBSHOT_W") ? atoi(getenv("ZH_TEST_WBSHOT_W")) : 800;
				const int h = getenv("ZH_TEST_WBSHOT_H") ? atoi(getenv("ZH_TEST_WBSHOT_H")) : 600;
				std::vector<unsigned char> px(4 * w * h);
				const int got = Renderer::Read_Render_Target_Rect(0, 0, w, h, px.data(), (int)px.size());
				FILE *f = fopen(getenv("ZH_TEST_WBSHOT"), "wb");
				if (f && got == (int)px.size()) {
					const int row = (3 * w + 3) & ~3; const int size = 54 + row * h;
					unsigned char hd[54] = { 'B', 'M' };
					*(int*)(hd + 2) = size; *(int*)(hd + 10) = 54; *(int*)(hd + 14) = 40; *(int*)(hd + 18) = w; *(int*)(hd + 22) = h;
					*(short*)(hd + 26) = 1; *(short*)(hd + 28) = 24; *(int*)(hd + 34) = row * h;
					fwrite(hd, 1, 54, f);
					std::vector<unsigned char> line(row, 0);
					for (int y = h - 1; y >= 0; --y) {
						for (int x = 0; x < w; ++x) { const unsigned char *s = &px[4 * (y * w + x)]; line[3 * x] = s[0]; line[3 * x + 1] = s[1]; line[3 * x + 2] = s[2]; }
						fwrite(line.data(), 1, row, f);
					}
				}
				if (f) fclose(f);
			}
		}
		// ZH-TEST wbshot end

		WW3D::End_Render();
'''
raw = open(P, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
if mode == 'apply':
    assert s.count(OLD) == 1; s = s.replace(OLD, NEW)
    s = s.replace('#include "StdAfx.h"\n', '#include "StdAfx.h"\n#include <vector> // ZH-TEST wbshot\n', 1)
else:
    assert s.count(NEW) == 1; s = s.replace(NEW, OLD)
    s = s.replace('#include <vector> // ZH-TEST wbshot\n', '', 1)
if crlf: s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8')); print(mode, 'ok')
