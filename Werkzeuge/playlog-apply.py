# Kollege 2026-12-09, 64-Bit-Vorarbeit Aufgabe A3: Zaehl-Patch (nur lokal, nie einchecken).
# ZH_TEST_PLAYLOG=<ordner> schreibt je Spiel <ordner>\<pid>.txt, eine Zeile je Aufruf von
# isCurrentlyPlaying im Tongeraet (Miles und OpenAL):   <logik-frame> <handle> <0|1>
# Anwenden: python playlog-apply.py C:\Users\leonh\ZH-Engine ; bauen ; danach
#   git checkout -- der vier Dateien (Miles/OpenAL, .h und .cpp).
import sys, os
R = sys.argv[1]

LOGFN = '''
static Bool zhPlayLog(AudioHandle handle, Bool result)
{
	static FILE *zf = nullptr; static bool zinit = false; static UnsignedInt zlast = 0;
	if (!zinit) {
		zinit = true;
		if (const char *zd = getenv("ZH_TEST_PLAYLOG")) {
			char zp[512]; sprintf(zp, "%s\\\\%lu.txt", zd, (unsigned long)GetCurrentProcessId());
			zf = fopen(zp, "w");
		}
	}
	if (zf) {
		const UnsignedInt frame = TheGameLogic ? TheGameLogic->getFrame() : 0u;
		if (frame != zlast) { fflush(zf); zlast = frame; }
		fprintf(zf, "%u %u %d\\n", frame, (unsigned)handle, result ? 1 : 0);
	}
	return result;
}
'''

def patch(rel, old, new):
    p = os.path.join(R, rel)
    raw = open(p, 'rb').read().decode('latin-1')
    nl = '\r\n' if '\r\n' in raw else '\n'
    t = raw.replace('\r\n', '\n')
    assert t.count(old) == 1, (rel, old[:60], t.count(old))
    t = t.replace(old, new)
    open(p, 'wb').write(t.replace('\n', nl).encode('latin-1'))
    print('ok', rel)

for dev, cls in (('MilesAudioDevice', 'MilesAudioManager'), ('OpenALAudioDevice', 'OpenALAudioManager')):
    patch(rf'Core\GameEngineDevice\Include\{dev}\{cls}.h',
          '\t\tvirtual Bool isCurrentlyPlaying( AudioHandle handle ) override;\n',
          '\t\tvirtual Bool isCurrentlyPlaying( AudioHandle handle ) override;\n'
          '\t\tBool isCurrentlyPlayingZh( AudioHandle handle );\n')
    patch(rf'Core\GameEngineDevice\Source\{dev}\{cls}.cpp',
          f'Bool {cls}::isCurrentlyPlaying( AudioHandle handle )\n{{\n',
          LOGFN
          + f'Bool {cls}::isCurrentlyPlaying( AudioHandle handle )\n{{\n'
          + '\treturn zhPlayLog(handle, isCurrentlyPlayingZh(handle));\n}\n\n'
          + f'Bool {cls}::isCurrentlyPlayingZh( AudioHandle handle )\n{{\n')
