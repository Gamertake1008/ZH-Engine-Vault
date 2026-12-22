"""python gleich.py : (1) KI-Partie zweimal -> gleiche Pruefsummen; (2) alte und neue exe mit Release-Daten -> gleiche Pruefsummen"""
import subprocess,os,time,re; from concurrent.futures import ThreadPoolExecutor
g='D:/ZH-Engine-Test-x64-3b/'
def lauf(j):
    exe,mod,r,env=j; t=time.time(); p=subprocess.run([g+exe,'-headless','-mute','-setCwd',r'C:\Users\leonh\Desktop\game','-mod',os.path.abspath(mod),'-ignoreReplaySyncErrors','-replay','pruefluecken\\'+r+'.rep'],cwd=g,env=dict(os.environ,**env),capture_output=True,text=True,errors='replace',timeout=110,creationflags=0x08004000)
    return p.returncode,re.findall(r'Mismatch.*',p.stdout),time.time()-t
J=[('generalszh-glaluft.exe','modneu','tournament-city',{'ZH_GLA_KI':'1'})]*2+[(e,'modtest0','tournament-city',{}) for e in('generalszh-glabasis.exe','generalszh-glaluft.exe')]
with ThreadPoolExecutor(4) as x: E=list(x.map(lauf,J))
for n,a,b in(('KI-Partie zweimal',E[0],E[1]),('alte/neue exe, Release-Daten',E[2],E[3])): print(n,'GLEICH' if a[:2]==b[:2] else 'ANDERS','Ende',a[0],b[0],'Zeilen',len(a[1]),len(b[1]),'%.0f/%.0f s'%(a[2],b[2]),'erste Abweichung:',next(((x,y) for x,y in zip(a[1],b[1]) if x!=y),None))
