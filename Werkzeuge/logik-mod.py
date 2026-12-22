"""Logik ohne Grafik: gleiche exe, zwei Datenordner, Mismatch-Zeilen muessen gleich sein. python logik-mod.py <exe> <ordnerA> <ordnerB> replay..."""
import subprocess,sys,os,time
from concurrent.futures import ThreadPoolExecutor
g='D:/ZH-Engine-Test-x64-3b/'; exe,A,B,*reps=sys.argv[1:]
def lauf(j):
    m,r=j; t=time.time()
    try: p=subprocess.run([g+exe,'-headless','-mute','-setCwd',r'C:\Users\leonh\Desktop\game','-mod',os.path.abspath(m),'-ignoreReplaySyncErrors','-replay','pruefluecken\\'+r+'.rep'],cwd=g,capture_output=True,text=True,errors='replace',timeout=400,creationflags=0x08004000); o=p.stdout; c=p.returncode
    except subprocess.TimeoutExpired as e: o=(e.stdout or b'').decode('latin1'); c='ZEITLIMIT'
    return r,m,c,time.time()-t,[z for z in o.splitlines() if 'ismatch' in z],o.splitlines()[-3:]
with ThreadPoolExecutor(2) as x: E=list(x.map(lauf,[(m,r) for r in reps for m in(A,B)]))
for a,b in zip(E[::2],E[1::2]): print(a[0],'GLEICH' if a[4]==b[4] and a[2]==b[2] else 'ANDERS','Ende',a[2],b[2],'Zeilen',len(a[4]),len(b[4]),'%.0f/%.0f s'%(a[3],b[3]),a[4][:1],a[5])
