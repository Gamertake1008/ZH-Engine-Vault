"""Klickprobe (klick-szene-apply.py) auf einem unsichtbaren Windows-Desktop, meldet Absturz und Hänger.
  py -3.14 klick-probe.py <Saat> <Völker, z. B. AmericaMercerGeneral:H,GLA:H> <Karte> <letztes Bild> <1600x900> [Bilder für Fotos]
  Umgebung: ZH_KLICKEXE=<Ordner mit exe und DLLs> ZH_KLICKMOD=<Ordner mit den .big> ZH_KLICKAUS=<Ausgabe>. Dazu passen zeitmess2-apply.py (ZH_TEST_PROF) und stapelprobe-apply.py (ZH_STAPEL)."""
import ctypes as C, ctypes.wintypes as W, os, sys, time, shutil, glob
u=C.WinDLL('user32',use_last_error=True); k=C.WinDLL('kernel32',use_last_error=True)
u.CreateDesktopW.restype=W.HANDLE; u.CreateDesktopW.argtypes=[W.LPCWSTR,W.LPCWSTR,C.c_void_p,W.DWORD,W.DWORD,C.c_void_p]
class SI(C.Structure): _fields_=[('cb',W.DWORD),('r',W.LPWSTR),('desk',W.LPWSTR),('title',W.LPWSTR)]+[(n,W.DWORD) for n in 'x y xs ys xc yc fill flags'.split()]+[('show',W.WORD),('cb2',W.WORD),('r2',C.c_void_p),('i',W.HANDLE),('o',W.HANDLE),('e',W.HANDLE)]
class PI(C.Structure): _fields_=[('p',W.HANDLE),('t',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
k.CreateProcessW.argtypes=[W.LPCWSTR,W.LPWSTR,C.c_void_p,C.c_void_p,W.BOOL,W.DWORD,C.c_void_p,W.LPCWSTR,C.POINTER(SI),C.POINTER(PI)]
k.WaitForSingleObject.argtypes=[W.HANDLE,W.DWORD]; k.TerminateProcess.argtypes=[W.HANDLE,W.UINT]
saat,volk,karte,ende,gr=sys.argv[1:6]; bilder=sys.argv[6] if len(sys.argv)>6 else ''
E,M,A=(os.path.abspath(os.environ[x]) for x in ('ZH_KLICKEXE','ZH_KLICKMOD','ZH_KLICKAUS')); F=A+'\\'+saat; shutil.rmtree(F,ignore_errors=True); os.makedirs(F)
os.environ.update(ZH_KI=volk,ZH_KI_KARTE=f'Maps\\{karte}\\{karte}.map',ZH_KI_SAAT=saat,ZH_KI_ENDE=ende,ZH_KLICK='1',ZH_KLICKLOG=F+r'\klick.txt',ZH_AUSWERT=F+r'\aus.txt')
name='zhk'+saat; desk=u.CreateDesktopW(name,None,None,0,0x10000000,None); assert desk
x,y=gr.split('x'); cmd=f'"{E}\\generalszh.exe" -setCwd C:\\Users\\tanki\\Desktop\\Judgement\\game -mod {M} -mute -win -xres {x} -yres {y} -noFPSLimit -quickstart'+(f' -captureFrames {bilder} -captureDir {F}' if bilder else '')
si=SI(); si.cb=C.sizeof(SI); si.desk=name; pi=PI(); t=time.time()
assert k.CreateProcessW(None,C.create_unicode_buffer(cmd),None,None,False,0,None,E,C.byref(si),C.byref(pi)),C.get_last_error()
alt=-1
while k.WaitForSingleObject(pi.p,20000)==0x102:
    g=os.path.getsize(F+r'\klick.txt') if os.path.exists(F+r'\klick.txt') else 0
    if g==alt or time.time()-t>540: print('HAENGT' if g==alt else 'Zeit um'); k.TerminateProcess(pi.p,99); break
    alt=g
c=W.DWORD(); k.GetExitCodeProcess(pi.p,C.byref(c)); l=open(F+r'\klick.txt').read().split('\n') if os.path.exists(F+r'\klick.txt') else []
from PIL import Image
for b in glob.glob(F+r'\*.bmp'): Image.open(b).convert('RGB').save(b[:-3]+'png'); os.remove(b)
e=open(F+r'\aus.txt',errors='replace').read().strip().split('\n')[-1][:80] if os.path.exists(F+r'\aus.txt') else ''
print(saat,volk,'Code',hex(c.value),round(time.time()-t),'s,',len(l),'Aktionen, zuletzt',l[-3:-1],e)
