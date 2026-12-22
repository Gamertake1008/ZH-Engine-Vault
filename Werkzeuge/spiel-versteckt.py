"""Test-Spiel auf einem eigenen, unsichtbaren Windows-Desktop starten (CreateDesktop): es kann dem Spiel des Nutzers den Vordergrund nicht nehmen.
   python spiel-versteckt.py <exe> <Mod-Ordner> <Bilder> <Zielordner> <Breite> <Hoehe> [Replay]
Protokolliert jeden Wechsel des Vordergrunds und ob World of Tanks verkleinert wurde; beendet den Lauf sofort, wenn sich etwas aendert.
Umgebung (ZH_BAU_SZENE usw.) wird weitergegeben. Nur ein Spiel zugleich."""
import ctypes as C, ctypes.wintypes as W, sys, os, time, glob, hashlib, subprocess
u=C.WinDLL('user32',use_last_error=True); k=C.WinDLL('kernel32',use_last_error=True); ps=C.WinDLL('psapi')
u.CreateDesktopW.restype=W.HANDLE; u.CreateDesktopW.argtypes=[W.LPCWSTR,W.LPCWSTR,C.c_void_p,W.DWORD,W.DWORD,C.c_void_p]; u.CloseDesktop.argtypes=[W.HANDLE]
u.GetForegroundWindow.restype=W.HWND; u.GetWindowThreadProcessId.argtypes=[W.HWND,C.POINTER(W.DWORD)]; u.IsIconic.argtypes=[W.HWND]
class SI(C.Structure): _fields_=[('cb',W.DWORD),('r',W.LPWSTR),('desk',W.LPWSTR),('title',W.LPWSTR)]+[(n,W.DWORD) for n in 'x y xs ys xc yc fill flags'.split()]+[('show',W.WORD),('cb2',W.WORD),('r2',C.c_void_p),('i',W.HANDLE),('o',W.HANDLE),('e',W.HANDLE)]
class PI(C.Structure): _fields_=[('p',W.HANDLE),('t',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
class PMC(C.Structure): _fields_=[('cb',W.DWORD),('pf',W.DWORD)]+[(n,C.c_size_t) for n in 'peak ws a b c d e f'.split()]
k.CreateProcessW.argtypes=[W.LPCWSTR,W.LPWSTR,C.c_void_p,C.c_void_p,W.BOOL,W.DWORD,C.c_void_p,W.LPCWSTR,C.POINTER(SI),C.POINTER(PI)]
k.WaitForSingleObject.argtypes=[W.HANDLE,W.DWORD]; k.TerminateProcess.argtypes=[W.HANDLE,W.UINT]; ps.GetProcessMemoryInfo.argtypes=[W.HANDLE,C.POINTER(PMC),W.DWORD]
def opt(): return [hashlib.sha256(open(f,'rb').read()).hexdigest() for f in sorted(glob.glob(r'C:\Users\leonh\OneDrive\Dokumente\Command and Conquer Generals Zero Hour Data\Options*.ini'))]
def vorn():
    h=u.GetForegroundWindow(); p=W.DWORD(); u.GetWindowThreadProcessId(h,C.byref(p)); return h or 0,p.value
exe,mod,bilder,ziel,b,h=sys.argv[1:7]; mod,ziel=os.path.abspath(mod),os.path.abspath(ziel); rep=sys.argv[7] if len(sys.argv)>7 else r'pruefluecken\superwaffen-nah.rep'
if 'generalszh' in subprocess.run('tasklist',capture_output=True,text=True,errors='replace').stdout.lower(): sys.exit('Abbruch: es laeuft ein Spiel')
os.makedirs(ziel,exist_ok=True); vor=opt(); desk=u.CreateDesktopW('zhtest',None,None,0,0x10000000,None); assert desk,C.get_last_error()
g=r'D:\ZH-Engine-Test-x64-3b'; cmd=f'"{g}\\{exe}" -win -background -xres {b} -yres {h} -mute -noFPSLimit -setCwd C:\\Users\\leonh\\Desktop\\game -mod {mod} -ignoreReplaySyncErrors -replay {rep} -captureFrames {bilder} -captureDir {ziel}'
si=SI(); si.cb=C.sizeof(SI); si.desk='zhtest'; pi=PI(); v0=vorn(); t0=time.time(); print('vorn vor dem Start: PID',v0[1],flush=True)
assert k.CreateProcessW(None,C.create_unicode_buffer(cmd),None,None,False,0x4000,None,g,C.byref(si),C.byref(pi)),C.get_last_error()
gpu=None; last=v0; n=0; wechsel=0; peak=0; ende=t0+100
while k.WaitForSingleObject(pi.p,5)==0x102:
    v=vorn(); n+=1
    if v!=last or u.IsIconic(v0[0]):
        wechsel+=1; print(f'{time.time()-t0:.2f}s Wechsel: PID {last[1]} -> {v[1]}, verkleinert: {bool(u.IsIconic(v0[0]))}',flush=True); last=v; k.TerminateProcess(pi.p,1); print('Lauf abgebrochen'); break
    m=PMC(); m.cb=C.sizeof(PMC); ps.GetProcessMemoryInfo(pi.p,C.byref(m),m.cb); peak=max(peak,m.peak)
    if gpu is None and time.time()-t0>10:
        q='((Get-Counter "'+chr(92)+'GPU Process Memory(pid_%d_*)'%pi.pid+chr(92)+'Dedicated Usage").CounterSamples | Measure-Object CookedValue -Sum).Sum/1MB'
        gpu=subprocess.Popen(['powershell','-NoProfile','-Command',q.replace('"',"'")],stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,creationflags=0x08000000)
    if time.time()>ende: k.TerminateProcess(pi.p,1); print('Zeitlimit'); break
u.CloseDesktop(desk)
f=sorted((os.path.getmtime(x),x) for x in glob.glob(ziel+'/*.bmp') if os.path.getmtime(x)>t0)
print(f'{time.time()-t0:.1f}s, {n} Stichproben, {wechsel} Wechsel, {len(f)} Bilder, RAM {peak/1e6:.0f} MB, Optionen', 'unveraendert' if opt()==vor else 'GEAENDERT')
if gpu: print('Grafikspeicher MB:',(gpu.communicate()[0] or '?').strip())
if len(f)==2:
    a,z=[int(os.path.basename(x)[6:-4]) for _,x in f]; print(f'{(z-a)/(f[1][0]-f[0][0]):.1f} Bilder/s, Laden {f[0][0]-t0:.1f} s')
