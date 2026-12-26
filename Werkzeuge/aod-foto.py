# aodfoto.py <Ordner> x,y,zoom[,pitch[,winkel]] ...   Bilder der AOD-Karte per Kunst-Replay auf unsichtbarem Desktop
import sys,os,re,struct,importlib.util,ctypes as C,ctypes.wintypes as W,shutil,time,glob
S=r'C:\Users\tanki\AppData\Local\Temp\claude\s\168253306907\scratchpad'
sp=importlib.util.spec_from_file_location('am',r'C:\Users\tanki\Desktop\ZH-Mercer\scripts\renderer\all-maps.py'); am=importlib.util.module_from_spec(sp); sp.loader.exec_module(am)
t=open(S+r'\aodmap\AOD Eisental.ini').read(); g=lambda f:int(re.search(f+r' = (\d+)',t)[1])
P=[list(map(float,a.split(',')))+[.654,0][len(a.split(','))-3:] for a in sys.argv[2:]]
E={'path':r'maps\aod eisental\aod eisental.map','fileCRC':g('fileCRC'),'fileSize':g('fileSize'),'starts':[(0,0,0)]*2,'extentMin':(0,0,0),'extentMax':(1,1,0)}
am.camera_points=lambda e:[(p[0]*10,p[1]*10) for p in P]
d,fr=am.build_replay(E,2,am.read_version(None))
# Zoom, Neigung und Winkel je Bild nachtragen
d=bytearray(d); muster=struct.pack('<fff',0.0,.654,1.0); o=0; i=0
while (o:=d.find(muster,o))>=0:
    f=i; n=next(k for k,c in enumerate(fr) if c>=f); struct.pack_into('<fff',d,o,P[n][4],P[n][3],P[n][2]); o+=12; i+=1
D=os.path.expanduser(r'~\Documents\Command and Conquer Generals Zero Hour Data'); R=D+r'\Replays\zhaod'; os.makedirs(R,exist_ok=True); open(R+r'\a.rep','wb').write(d)
u=C.WinDLL('user32',use_last_error=True); k=C.WinDLL('kernel32',use_last_error=True)
u.CreateDesktopW.restype=W.HANDLE; u.CreateDesktopW.argtypes=[W.LPCWSTR,W.LPCWSTR,C.c_void_p,W.DWORD,W.DWORD,C.c_void_p]
class SI(C.Structure): _fields_=[('cb',W.DWORD),('r',W.LPWSTR),('desk',W.LPWSTR),('title',W.LPWSTR)]+[(n,W.DWORD) for n in 'x y xs ys xc yc fill flags'.split()]+[('show',W.WORD),('cb2',W.WORD),('r2',C.c_void_p),('i',W.HANDLE),('o',W.HANDLE),('e',W.HANDLE)]
class PI(C.Structure): _fields_=[('p',W.HANDLE),('t',W.HANDLE),('pid',W.DWORD),('tid',W.DWORD)]
k.CreateProcessW.argtypes=[W.LPCWSTR,W.LPWSTR,C.c_void_p,C.c_void_p,W.BOOL,W.DWORD,C.c_void_p,W.LPCWSTR,C.POINTER(SI),C.POINTER(PI)]
k.WaitForSingleObject.argtypes=[W.HANDLE,W.DWORD]; k.TerminateProcess.argtypes=[W.HANDLE,W.UINT]
F=S+'\\'+sys.argv[1]; shutil.rmtree(F,ignore_errors=True); os.makedirs(F); desk=u.CreateDesktopW('zhtest',None,None,0,0x10000000,None)
cmd=f'"{S}\\modellszene\\generalszh.exe" -setCwd C:\\Users\\tanki\\Desktop\\Judgement\\game -mod {S}\\aodmod -mute -win -xres 1600 -yres 900 -noFPSLimit -replay zhaod\\a.rep -captureFrames {",".join(map(str,fr))} -captureDir {F}'
si=SI(); si.cb=C.sizeof(SI); si.desk='zhtest'; pi=PI(); z=time.time()
assert k.CreateProcessW(None,C.create_unicode_buffer(cmd),None,None,False,0,None,S+r'\modellszene',C.byref(si),C.byref(pi)),C.get_last_error()
if k.WaitForSingleObject(pi.p,85000)==0x102: print('laeuft noch, beendet'); k.TerminateProcess(pi.p,1)
shutil.rmtree(R); print(round(time.time()-z,1),'s')
from PIL import Image
b=[Image.open(x).convert('RGB') for x in sorted(glob.glob(F+r'\*.bmp'))]; print(len(b),'Bilder')
if b:
    s=2; B=Image.new('RGB',(s*960,(len(b)+1)//s*540))
    for i,x in enumerate(b): B.paste(x.resize((960,540),Image.LANCZOS),(i%s*960,i//s*540))
    B.save(F+'.jpg',quality=88)
