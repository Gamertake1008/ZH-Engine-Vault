"""TEST ONLY (6g8): W3DProfilerFrameCapture::Capture schreibt mit ZH_TEST_PROFFULL=<ordner> bei den ersten 40 echten
Aufnahmen das volle Bild (full_NNNN.raw, Bytes wie gesperrt: B G R A, Breite x Hoehe aus dims.txt) und das kleine
(small_NNNN.raw, R G B A, 256 breit).  Mit profimg-test.patch zusammen einspielen.  python proffull-test.py <engine>"""
import sys
p = sys.argv[1] + '/Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DProfilerFrameCapture.cpp'
raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
a = '\t// the back buffer scaled down into the surface, bytes in R, G, B, A order\n'
assert s.count(a) == 1
s = s.replace(a, r'''	static int zhFullCount = 0; // ZH-TEST
	const char * zhFullDir = getenv("ZH_TEST_PROFFULL");
	const bool zhFull = zhFullDir != nullptr && zhFullCount < 40;
	if (zhFull)
	{
		SurfaceClass * zb = Renderer::Get_Back_Buffer();
		if (zb)
		{
			SurfaceClass::SurfaceDescription zd; zb->Get_Description(zd);
			SurfaceClass * zc = NEW_REF(SurfaceClass, (zd.Width, zd.Height, zd.Format));
			zc->Copy_Whole(zb); zb->Release_Ref();
			int zp = 0; const unsigned char * zbits = static_cast<const unsigned char *>(zc->Lock(&zp));
			char zn[512]; snprintf(zn, sizeof(zn), "%s/full_%04d.raw", zhFullDir, zhFullCount);
			if (zbits) { if (FILE * zf = fopen(zn, "wb")) { for (unsigned y = 0; y < zd.Height; ++y) fwrite(zbits + y * zp, 1, zd.Width * 4, zf); fclose(zf); } zc->Unlock(); }
			snprintf(zn, sizeof(zn), "%s/dims.txt", zhFullDir);
			if (FILE * zf = fopen(zn, "w")) { fprintf(zf, "%u %u %d\n", zd.Width, zd.Height, (int)zd.Format); fclose(zf); }
			REF_PTR_RELEASE(zc);
		}
	}
''' + a)
a = '\t\tPROFILER_FRAME_IMAGE(m_lastCapturePixels.data(), PROFILER_FRAME_IMAGE_SIZE, m_lastCaptureHeight, 0, false);\n\t\tsurfaceClass->Unlock();\n'
assert s.count(a) == 1
s = s.replace(a, r'''		if (zhFull) // ZH-TEST
		{
			char zn[512]; snprintf(zn, sizeof(zn), "%s/small_%04d.raw", zhFullDir, zhFullCount++);
			if (FILE * zf = fopen(zn, "wb")) { fwrite(m_lastCapturePixels.data(), 1, m_lastCapturePixels.size(), zf); fclose(zf); }
		}
''' + a)
s = '#include <cstdio>\n#include <cstdlib>\n' + s if False else s
if crlf: s = s.replace('\n', '\r\n')
open(p, 'wb').write(s.encode('utf-8')); print('proffull eingespielt')
