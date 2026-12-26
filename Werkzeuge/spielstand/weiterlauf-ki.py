"""Laeuft ein geladenes Spiel Bild fuer Bild gleich weiter? Computer gegen Computer, ohne Replay, auf unsichtbarem Desktop.
  py -3.14 weiterlauf-ki.py <Saat> <Voelker> "<Karte>" <Bild> <Anzahl> <Ausgabeordner> [ohne]
Lauf A speichert bei <Bild> und spielt weiter, Lauf B laedt den Stand; beide schreiben je Bild die Pruefsummen, danach Vergleich.
'ohne': Lauf 0 ohne Speichern zusaetzlich (veraendert das Speichern die Partie?).
Braucht eine exe mit KI-Szene (messfassung.diff), savetest.py apply und beitritt/crcdump-apply.py: ZH_WL_EXE; ZH_WL_SPIEL, ZH_WL_MOD."""
import ctypes as C, ctypes.wintypes as W, os, shutil, sys, time
u = C.WinDLL('user32', use_last_error=True); k = C.WinDLL('kernel32', use_last_error=True)
class SI(C.Structure): _fields_ = [('cb', W.DWORD), ('r', W.LPWSTR), ('desk', W.LPWSTR), ('t', W.LPWSTR)] + [(f'd{i}', W.DWORD) for i in range(8)] + [('sw', W.WORD), ('cr', W.WORD), ('lp', C.c_void_p), ('i', W.HANDLE), ('o', W.HANDLE), ('e', W.HANDLE)]
class PI(C.Structure): _fields_ = [('p', W.HANDLE), ('t', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]
u.CreateDesktopW.restype = W.HANDLE; u.CreateDesktopW.argtypes = [W.LPCWSTR, C.c_void_p, C.c_void_p, W.DWORD, W.DWORD, C.c_void_p]
k.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]; k.TerminateProcess.argtypes = [W.HANDLE, W.UINT]; k.GetExitCodeProcess.argtypes = [W.HANDLE, C.POINTER(W.DWORD)]
saat, volk, karte, bild, n, aus = sys.argv[1:7]; bild, n = int(bild), int(n); aus = os.path.abspath(aus)
exe = os.environ['ZH_WL_EXE'].replace('/', '\\'); spiel = os.environ.get('ZH_WL_SPIEL', r'C:\Users\tanki\Desktop\Judgement\game'); mod = os.environ['ZH_WL_MOD'].replace('/', '\\')
sav = f'zhwl{saat}-{bild}.sav'; ordner = os.path.expanduser(r'~\Documents\Command and Conquer Generals Zero Hour Data\Save'); pfad = os.path.join(ordner, sav)
def lauf(name, extra, env):
    d = os.path.join(aus, name); shutil.rmtree(d, ignore_errors=True); os.makedirs(d); alt = dict(os.environ)
    os.environ.update(env, ZH_TEST_CRCDUMP=d, ZH_TEST_CRCDUMP_FROM=str(bild + 1), ZH_TEST_CRCDUMP_TO=str(bild + n))
    dn = f'zhwl{os.getpid()}{name}'; desk = u.CreateDesktopW(dn, None, None, 0, 0x10000000, None); si = SI(); si.cb = C.sizeof(SI); si.desk = dn; pi = PI(); t = time.time()
    ok = k.CreateProcessW(None, C.create_unicode_buffer(f'"{exe}" -setCwd {spiel} -mod {mod} -mute -win -xres 1280 -yres 720 -noFPSLimit {extra}'), None, None, False, 0, None, os.path.dirname(exe), C.byref(si), C.byref(pi))
    os.environ.clear(); os.environ.update(alt); assert ok, C.get_last_error()
    zu = k.WaitForSingleObject(pi.p, 540000) == 0x102
    if zu: k.TerminateProcess(pi.p, 99)
    c = W.DWORD(); k.GetExitCodeProcess(pi.p, C.byref(c)); print(name, 'ZEIT UM' if zu else hex(c.value), round(time.time() - t), 's', len(os.listdir(d)), 'Bilder', flush=True); return d
def vergleich(a, b, was):
    gleich = 0; erste = None; fehlt = 0
    for f in range(bild + 1, bild + n + 1):
        try: x, y = (open(os.path.join(o, f'f{f}.txt')).read().split('\n') for o in (a, b))
        except OSError: fehlt += 1; continue
        if x[0] == y[0]: gleich += 1
        elif erste is None:
            erste = f; mx, my = ({' '.join(z.split()[:-1]): z.split()[-1] for z in q[1:] if z} for q in (x, y))
            print(f'  Bild {f}: {x[0]} | {y[0]}')
            anders = [s for s in sorted(set(mx) | set(my)) if mx.get(s) != my.get(s)]; print('   anders:', len(anders), anders[:12])
    print(f'{was}: gleich {gleich} von {n}, fehlend {fehlt}, erste Abweichung {erste or "keine"}', flush=True)
ki = dict(ZH_KI=volk, ZH_KI_KARTE=f'Maps\\{karte}\\{karte}.map', ZH_KI_SAAT=saat)
if os.path.exists(pfad): os.remove(pfad)
a = lauf('a', '-quickstart', dict(ki, ZH_TEST_SAVE_AT=str(bild), ZH_TEST_SAVE_NAME=sav, ZH_TEST_SAVE_NOQUIT='1'))
if not os.path.exists(pfad): sys.exit('kein Spielstand geschrieben')
b = lauf('b', f'-loadsave "{pfad}"', {}); print(f'== {saat} {volk} {karte} ab {bild}'); vergleich(a, b, 'geladen')
if 'ohne' in sys.argv: vergleich(lauf('0', '-quickstart', ki), a, 'Speichern stoert')
os.remove(pfad)
