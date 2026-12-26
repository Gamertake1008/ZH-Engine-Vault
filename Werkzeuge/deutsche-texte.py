"""Legt die deutschen Texte in eine JudgementDaten.big, wenn GermanZH.big fehlt (Haupt-PC).
  py -3.14 deutsche-texte.py <JudgementDaten.big der laufenden Version> <neu gebaute .big> <Ausgabe.big>
Nimmt die deutsche generals.csf der laufenden Version und legt GameData/Judgement/Texte darueber. "Probe Englisch" muss ueberall leer sein."""
import sys,struct,os
J='C:/Users/tanki/Desktop/ZH-Mercer/GameData/Judgement/'
sys.path.insert(0,J); import csf
def lade(p):
    f=open(p,'rb'); k=f.read(16); n=struct.unpack('>I',k[8:12])[0]; r=[]
    for _ in range(n):
        o,l=struct.unpack('>II',f.read(8)); s=b''
        while (c:=f.read(1))!=b'\0': s+=c
        r.append((s.decode('latin-1'),o,l))
    d={}
    for s,o,l in r: f.seek(o); d[s]=f.read(l)
    return d
def key(d,x): return next(d[k] for k in d if k.lower()==x)
live=lade(sys.argv[1]); uns=lade(sys.argv[2])
neu={}
for q in sorted(os.listdir(J+'Texte')):
    if q.endswith('.txt'):
        for z in open(J+'Texte/'+q,encoding='utf-8'):
            if z.strip() and not z.lstrip().startswith('#'):
                l,r=[t.strip() for t in z.split('=',1)]; neu[l.lower()]=(l,)+tuple(t.strip().replace('\\n','\n') for t in r.split('|'))
def ueber(roh,i):
    kopf,la=csf.lies(roh); ix={n.lower():k for k,(n,_) in enumerate(la)}
    for l in sorted(neu,key=lambda x:neu[x][0]):
        n,t=neu[l][0],[(neu[l][i],None)]
        if l in ix: la[ix[l]]=(la[ix[l]][0],t)
        else: la.append((n,t))
    return csf.schreibe(kopf,la)
D=lambda r:{n.lower():t for n,t in csf.lies(r)[1]}
P='data\\english\\generals.csf'; G='data\\german\\generals.csf'
# Probe am Englischen: dasselbe Verfahren auf die laufende Fassung muss genau unsere gebaute Datei ergeben
probe=D(ueber(key(live,P),2)); ist=D(key(uns,P))
print('Probe Englisch: nur Verfahren',sorted(set(probe)-set(ist))[:10],'nur gebaut',sorted(set(ist)-set(probe))[:10],'anders',[k for k in ist if k in probe and ist[k]!=probe[k]][:10])
de=ueber(key(live,G),1); d=D(de)
print('Texte',len(neu),'deutsch',len(d),'englisch',len(ist)); m=[k for k in neu if 'mercer' in k]; print('Mercer',len(m),'leer',[k for k in m if not d[k][0][0]],'gleich wie englisch',sum(d[k]==ist[k] for k in m)); print([d[k][0][0] for k in m[:6]])
alt=key(uns,P); uns['Data\\German\\generals.csf']=de
namen=sorted(uns,key=str.lower); start=16+sum(9+len(k) for k in namen); off=start
with open(sys.argv[3],'wb') as f:
    f.write(b'BIGF'+struct.pack('<I',start+sum(len(uns[k]) for k in namen))+struct.pack('>II',len(namen),start))
    for k in namen: f.write(struct.pack('>II',off,len(uns[k]))+k.encode('ascii')+b'\0'); off+=len(uns[k])
    for k in namen: f.write(uns[k])
z=lade(sys.argv[3]); assert z==uns
print('fehlt gegen live',[k for k in live if k.lower() not in {x.lower() for x in z}],len(z))
