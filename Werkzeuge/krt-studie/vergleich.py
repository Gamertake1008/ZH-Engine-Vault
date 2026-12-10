"""C-Laufzeit-Studie: zwei Laeufe von krt-studie.exe Funktion fuer Funktion vergleichen.
   python vergleich.py a.bin b.bin [beispiele]   |   python vergleich.py tab-a.bin tab-b.bin"""
import sys, numpy as np
NAMES = ["sinf","cosf","tanf","acosf","asinf","atanf","atan2f","powf","expf","logf",
 "(f)sin(d)","(f)cos(d)","(f)tan(d)","(f)acos(d)","(f)asin(d)","(f)atan(d)","(f)atan2(d,d)",
 "sin","cos","tan","acos","asin","atan","atan2","pow","exp","log","(f)pow(f,f)"]
IS_F = [True]*17 + [False]*10 + [True]
INP = {0:'ang',1:'ang',2:'ang',3:'one',4:'one',5:'y',6:'y,x',7:'pb,pe',8:'e',9:'lp',10:'ang',11:'ang',12:'ang',13:'one',14:'one',15:'y',16:'y,x',
       17:'dang',18:'dang',19:'dang',20:'done',21:'done',22:'y',23:'y,x',24:'pb,pe',25:'e',26:'lp',27:'pb,pe'}
FI = dict(ang=0,one=1,y=2,x=3,pb=4,pe=5,e=6,lp=7)
a_, b_ = sys.argv[1], sys.argv[2]
if open(a_,'rb').seek(0,2) == 16384:
    a=np.fromfile(a_,np.uint32).reshape(-1,2); b=np.fromfile(b_,np.uint32).reshape(-1,2)
    for name,(lo,hi) in [('_FastAcosTable',(0,512)),('_FastAsinTable',(0,512))]:
        col=0 if 'Acos' in name else 1; d=a[lo:hi*2:1][:1024,col]!=b[:1024,col]; print(f'{name}: {int(d.sum())} von 1024 anders')
    for name,col in [('_FastSinTable',0),('_FastInvSinTable',1)]:
        d=a[1024:,col]!=b[1024:,col]; print(f'{name}: {int(d.sum())} von 1024 anders', np.nonzero(d)[0][:10])
    sys.exit()
dt=np.dtype([('fin','<u4',8),('din','<u8',2),('r','<u8',28)])
a=np.memmap(a_,dt,'r'); b=np.memmap(b_,dt,'r'); n=len(a)
ex = int(sys.argv[3]) if len(sys.argv)>3 else 0
print(f'{n} Werte je Funktion ({a_} gegen {b_})')
CH=2_000_000
for i,name in enumerate(NAMES):
    cnt=0; mx=0; exs=[]; hist={}
    for s in range(0,n,CH):
        ra=np.array(a['r'][s:s+CH,i]); rb=np.array(b['r'][s:s+CH,i])
        if IS_F[i]:
            fa=(ra&0xffffffff).astype(np.uint32).view(np.float32); fb=(rb&0xffffffff).astype(np.uint32).view(np.float32)
            nan=np.isnan(fa)&np.isnan(fb); d=(ra!=rb)&~nan
            ia=(ra&0xffffffff).astype(np.int64); ib=(rb&0xffffffff).astype(np.int64)
        else:
            fa=ra.view(np.float64); fb=rb.view(np.float64); nan=np.isnan(fa)&np.isnan(fb); d=(ra!=rb)&~nan
            ia=ra.view(np.int64); ib=rb.view(np.int64)
        # ULP-Abstand ueber vorzeichenrichtige Ordnung
        def key(v,bits):
            sign = 1<<(bits-1)
            return np.where(v & sign, sign - (v & (sign-1)) - 1 if False else -(v & (sign-1)), v)
        bits=32 if IS_F[i] else 64
        if IS_F[i]:
            ka=np.where(ia & 0x80000000, -(ia & 0x7fffffff), ia); kb=np.where(ib & 0x80000000, -(ib & 0x7fffffff), ib)
            u=np.abs(ka-kb)
        else:
            m=np.uint64(0x7fffffffffffffff)
            ka=(ra&m).astype(np.int64); kb=(rb&m).astype(np.int64)
            sa=(ra>>np.uint64(63)).astype(bool); sb=(rb>>np.uint64(63)).astype(bool)
            # gleiches Vorzeichen: Abstand der Betraege; verschiedenes: Summe (gekappt, nur fuer die Anzeige)
            u=np.where(sa==sb, np.abs(ka-kb), np.minimum(ka,2**62)+np.minimum(kb,2**62))
        u=np.where(d,u,0); cnt+=int(d.sum())
        if d.any():
            for val,c in zip(*np.unique(np.minimum(u[d],10**6).astype(np.int64),return_counts=True)):
                hist[int(val)]=hist.get(int(val),0)+int(c)
            mx=max(mx,float(u.max()))
            if ex and len(exs)<ex:
                for j in np.argsort(-u)[:ex]:
                    if not d[j]: continue
                    rec=a[s+j]; ins=[]
                    for nm in INP[i].split(','):
                        if nm in ('dang','done'): ins.append(f'{nm}={np.array(rec["din"][0 if nm=="dang" else 1]).view(np.float64)!r}')
                        else: ins.append(f'{nm}={np.array(rec["fin"][FI[nm]],dtype=np.uint32).view(np.float32)!r}')
                    exs.append(f'{" ".join(ins)} -> {fa[j]!r} / {fb[j]!r} ({int(u[j])} ULP)')
    h=', '.join(f'{k} ULP: {v}' for k,v in sorted(hist.items())[:4]) + (f', ... groesser 3: {sum(v for k,v in hist.items() if k>3)}' if any(k>3 for k in hist) else '')
    print(f'  {name:14s} anders: {cnt:9d} ({100.0*cnt/n:7.4f} %), max {mx:.0f} ULP  [{h}]')
    for e in exs[:ex]: print('      ', e)
