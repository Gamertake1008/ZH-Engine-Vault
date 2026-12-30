"""Drehbuch-Tests starten (exe mit drehbuch-apply.py), stumm und auf unsichtbarem Desktop.
  python dreh.py <Drehbuch.txt>... [--bild] [--seiten Mensch,Gegner:Stufe] [--karte Pfad] [--lade Spielstand] [--exe] [--mod] [--zeit s]
Ohne --bild laufen alle Drehbücher gleichzeitig ohne Fenster (höchstens 5), mit --bild eins nach dem anderen (Bilder im Ordner <aus>/<Name>).
Protokoll: <aus>/<Name>.txt, Ereignisse: <aus>/<Name>-e.txt, Fähigkeiten: <aus>/<Name>-k.txt. Einstellungen des Nutzers werden danach zurückgelegt."""
import argparse, concurrent.futures as cf, ctypes as C, ctypes.wintypes as W, glob, os, shutil, subprocess, tempfile, time
S = r'C:\Users\tanki\Desktop\ZH-Mercer\build-genesis'; U = r'C:\Users\tanki\Documents\Command and Conquer Generals Zero Hour Data'
A = argparse.ArgumentParser(); A.add_argument('dreh', nargs='+'); A.add_argument('--bild', action='store_true'); A.add_argument('--seiten', default='Genesis,America:E'); A.add_argument('--karte', default=r'Maps\Lone Eagle\Lone Eagle.map')
A.add_argument('--lade', default=''); A.add_argument('--exe', default=S + r'\aodmenue\generalszh.exe'); A.add_argument('--mod', default=S + r'\genmod'); A.add_argument('--aus', default=S + r'\lauf'); A.add_argument('--zeit', type=int, default=80); A.add_argument('--saat', default='77')
a = A.parse_args(); a.aus = os.path.abspath(a.aus); os.makedirs(a.aus, exist_ok=True)
u = C.WinDLL('user32'); k = C.WinDLL('kernel32', use_last_error=True)
class SI(C.Structure): _fields_ = [('cb', W.DWORD), ('r', W.LPWSTR), ('desk', W.LPWSTR), ('t', W.LPWSTR)] + [(f'd{i}', W.DWORD) for i in range(8)] + [('sw', W.WORD), ('cr', W.WORD), ('lp', C.c_void_p), ('i', W.HANDLE), ('o', W.HANDLE), ('e', W.HANDLE)]
class PI(C.Structure): _fields_ = [('p', W.HANDLE), ('t', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]
u.CreateDesktopW.restype = W.HANDLE; u.CreateDesktopW.argtypes = [W.LPCWSTR, C.c_void_p, C.c_void_p, W.DWORD, W.DWORD, C.c_void_p]; u.CreateDesktopW('zhtest', None, None, 0, 0x10000000, None)
k.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]; k.TerminateProcess.argtypes = [W.HANDLE, W.UINT]; k.GetExitCodeProcess.argtypes = [W.HANDLE, C.POINTER(W.DWORD)]
k.CreateProcessW.argtypes = [W.LPCWSTR, W.LPWSTR, C.c_void_p, C.c_void_p, W.BOOL, W.DWORD, C.c_void_p, W.LPCWSTR, C.POINTER(SI), C.POINTER(PI)]
def lauf(d):
    n = os.path.splitext(os.path.basename(d))[0]; z = os.path.join(a.aus, n); m, g = a.seiten.split(',', 1); t = time.time()
    for x in glob.glob(z + '.txt') + glob.glob(z + '-[ek].txt'): os.remove(x)
    e = dict(os.environ, ZH_DREH=os.path.abspath(d), ZH_DREH_AUS=z + '.txt', ZH_AUSWERT=z + '-e.txt', ZH_KRAFTLOG=z + '-k.txt')
    if not a.lade: e.update(ZH_KI=g, ZH_KI_MENSCH=m, ZH_KI_KARTE=a.karte, ZH_KI_SAAT=a.saat, ZH_KI_GELD='50000')
    if a.bild: shutil.rmtree(z, ignore_errors=True); os.makedirs(z); e['ZH_AODMENUE'] = z
    cmd = f'"{a.exe}" -setCwd C:\\Users\\tanki\\Desktop\\Judgement\\game -mod "{a.mod}" -mute -nologo -noShellMap ' + ('-win -xres 1600 -yres 900' if a.bild else '-headless -noFPSLimit') + (f' -loadsave "{a.lade}"' if a.lade else '')
    si = SI(); si.cb = C.sizeof(si); si.desk = 'zhtest'; pi = PI(); block = C.create_unicode_buffer('\0'.join(f'{x}={y}' for x, y in sorted(e.items(), key=lambda q: q[0].upper())) + '\0\0')
    assert k.CreateProcessW(None, C.create_unicode_buffer(cmd), None, None, False, 0x400 | 0x4000, block, os.path.dirname(a.exe), C.byref(si), C.byref(pi)), C.get_last_error()
    code = W.DWORD()
    if k.WaitForSingleObject(pi.p, a.zeit * 1000) == 0x102: k.TerminateProcess(pi.p, 1); print(n, 'HAENGT, beendet')
    k.GetExitCodeProcess(pi.p, C.byref(code)); p = open(z + '.txt', encoding='latin-1').read() if os.path.exists(z + '.txt') else ''
    if a.bild:
        from PIL import Image
        for x in glob.glob(z + r'\*.bmp'): Image.open(x).convert('RGB').save(x[:-3] + 'jpg', quality=88); os.remove(x)
    print(f'{n}: {time.time() - t:.0f} s, Ende {code.value:x}{"" if " ENDE" in p else "  KEIN ENDE"}, FEHLT {p.count("FEHLT")}', flush=True)
B = tempfile.mkdtemp(); ini = [x for x in ('Options.ini', 'Skirmish.ini', 'SkirmishStats.ini', 'Skirmish_AOD.ini') if os.path.exists(os.path.join(U, x))]
for x in ini: shutil.copy2(os.path.join(U, x), B)
try:
    with cf.ThreadPoolExecutor(1 if a.bild else 5) as p: list(p.map(lauf, a.dreh))
finally:
    for x in ini:
        if open(os.path.join(B, x), 'rb').read() != open(os.path.join(U, x), 'rb').read(): shutil.copy2(os.path.join(B, x), U); print('zurueck:', x)
