"""basis-fehlt.py <repo>: Klassen, deren xfer() die Grundklasse nicht mitspeichert, obwohl die etwas zu speichern hat."""
import re,subprocess,sys
r=sys.argv[1]; fs=[f for f in subprocess.check_output(['git','-C',r,'ls-files','Core/GameEngine','GeneralsMD/Code/GameEngine','Core/GameEngineDevice','GeneralsMD/Code/GameEngineDevice'],text=True).split() if f.endswith(('.h','.cpp'))]
T={f:re.sub(r'//[^\n]*','',open(r+'/'+f,encoding='latin1').read()) for f in fs}
eltern={}; koerper={}
for f,s in T.items():
    for m in re.finditer(r'^\s*class\s+(\w+)\s*(?:final\s*)?:\s*([^{;]*)\{',s,re.M):
        eltern.setdefault(m[1],re.findall(r'(?:public|protected|private)\s+(\w+)',m[2]))
        k=s[m.end():]; e=re.search(r'^\};|^\s*\};\s*$',k,re.M); k=k[:e.start()] if e else k[:4000]
        i=re.search(r'\bvoid\s+xfer\s*\(\s*Xfer\s*\*\s*\w*\s*\)\s*(?:override)?\s*\{(.*)',k)
        if i: koerper[m[1]]=(f,k[i.start():i.start()+600].split('loadPostProcess')[0])
    for m in re.finditer(r'^void\s+(\w+)::xfer\s*\([^{;]*\)\s*\{(.*?)^\}',s,re.M|re.S): koerper[m[1]]=(f,m[2])
def hat(k,t=0):
    "speichert k oder eine Grundklasse etwas ausser der Version?"
    if k in koerper and re.search(r'xfer\w*\s*\(',re.sub(r'xfer->xferVersion[^;]*;','',koerper[k][1])): return True
    return t<9 and any(hat(e,t+1) for e in eltern.get(k,[]))
for k,(f,b) in sorted(koerper.items(),key=lambda q:q[1][0]):
    for e in eltern.get(k,[]):
        if e in('Snapshot','MemoryPoolObject','SubsystemInterface'): continue
        if hat(e) and not re.search(r'\b\w+::xfer\s*\(',b): print(f.split('/')[-1],k,'<-',e)
