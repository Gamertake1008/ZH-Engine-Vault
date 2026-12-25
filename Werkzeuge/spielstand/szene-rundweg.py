"""Speichern und Laden mitten in der Forschungsszene, ohne Options.ini anzufassen (anders als rundweg.ps1).
exe = savetest.py apply + forschung-szene-apply.py. Umgebung: ZH_SV_EXE=<exe>, ZH_SV_MOD=<Ordner mit den .big>
  py -3.14 szene-rundweg.py <Weg 1-3> <Bild>     Danach zhfs*.sav im Speicherordner und savetest.log im Spielordner loeschen.
Immer verschieden und harmlos: GameState, GameStateMap, ScriptEngine, GameClient, ParticleSystem, TerrainVisual."""
import ctypes as C, ctypes.wintypes as W, os, subprocess, sys, time
exe,mod=os.environ['ZH_SV_EXE'],os.environ['ZH_SV_MOD']; S=os.path.dirname(exe)
u=C.WinDLL('user32',use_last_error=True); k=C.WinDLL('kernel32',use_last_error=True)
u.CreateDesktopW.restype=W.HANDLE; u.CreateDesktopW.argtypes=[W.LPCWSTR,W.LPCWSTR,C.c_void_p,W.DWORD,W.DWORD,C.c_void_p]
class SI(C.Structure): _fields_=[('cb',W.DWORD),('r',W.LPWSTR),('desk',W.LPWSTR),('title',W.LPWSTR)]+[(n,W.DWORD) for n in 'x y xs ys xc yc fill flags'.split()]+[('show',W.WORD),('cb2',W.WORD),('r2',C.c_void_p),('i',W.HANDLE),('o',W.HANDLE),('e',W.HANDLE)]
class PI(C.Structure): _fields_=[('p',W.HANDLE),('t',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
k.CreateProcessW.argtypes=[W.LPCWSTR,W.LPWSTR,C.c_void_p,C.c_void_p,W.BOOL,W.DWORD,C.c_void_p,W.LPCWSTR,C.POINTER(SI),C.POINTER(PI)]
k.WaitForSingleObject.argtypes=[W.HANDLE,W.DWORD]; k.TerminateProcess.argtypes=[W.HANDLE,W.UINT]
weg,bild=sys.argv[1:3]; D=r'C:\Users\tanki\Documents\Command and Conquer Generals Zero Hour Data\Save'; A,B=f'zhfs{weg}-{bild}-a.sav',f'zhfs{weg}-{bild}-b.sav'
def lauf(extra,env,max=150):
    e=dict(os.environ); os.environ.update(env); name='zhs'+str(os.getpid())+str(time.time_ns()); desk=u.CreateDesktopW(name,None,None,0,0x10000000,None)
    cmd=f'"{exe}" -setCwd C:\\Users\\tanki\\Desktop\\Judgement\\game -mod {mod} -mute -win -xres 1280 -yres 720 -noFPSLimit {extra}'
    si=SI(); si.cb=C.sizeof(SI); si.desk=name; pi=PI()
    assert k.CreateProcessW(None,C.create_unicode_buffer(cmd),None,None,False,0,None,S,C.byref(si),C.byref(pi)),C.get_last_error()
    zu=k.WaitForSingleObject(pi.p,max*1000)==0x102
    if zu: k.TerminateProcess(pi.p,1)
    c=W.DWORD(); k.GetExitCodeProcess(pi.p,C.byref(c)); os.environ.clear(); os.environ.update(e); return 'ZEIT' if zu else hex(c.value)
for x in (A,B):
    if os.path.exists(D+'\\'+x): os.remove(D+'\\'+x)
r1=lauf('-quickstart',dict(ZH_FAHR_KARTE='maps\\twilight flame\\twilight flame.map',ZH_WEG=weg,ZH_FORSCHUNG=S+f'\\sv{weg}.txt',ZH_TEST_SAVE_AT=bild,ZH_TEST_SAVE_NAME=A))
r2=lauf(f'-loadsave "{D}\\{A}"',dict(ZH_TEST_SAVE_AFTER_LOAD=B))
print('== Weg',weg,'Bild',bild,r1,r2,[os.path.exists(D+'\\'+x) and os.path.getsize(D+'\\'+x) for x in (A,B)],flush=True)
if os.path.exists(D+'\\'+B): print(subprocess.run([sys.executable,r'C:\Users\tanki\Desktop\Contra-Engine-Dev\Werkzeuge\spielstand\savediff.py',D+'\\'+A,D+'\\'+B],capture_output=True,text=True).stdout[:900])
