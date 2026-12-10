"""C-Laufzeit-Studie: Abweichungen je Wertebereich (Index i&3 im Prueflauf).
   k0: Winkel +-2pi, one in [-1,1], pow-Basis 0..2 / Exponent -4..4
   k1: Winkel +-1000, pow-Basis 0..1e5 / ganzzahliger Exponent -4..4
   k2: Winkel +-0.1, one nahe +-1 (0.99..1), pow-Exponent 0..1
   k3: beliebige Bits.   python bereiche.py a.bin b.bin"""
import sys, numpy as np
from vergleich_namen import NAMES, IS_F
dt=np.dtype([('fin','<u4',8),('din','<u8',2),('r','<u8',28)])
a=np.memmap(sys.argv[1],dt,'r'); b=np.memmap(sys.argv[2],dt,'r'); n=len(a); CH=2_000_000
cnt=np.zeros((28,4),np.int64); big=np.zeros((28,4),np.int64); angmax=np.zeros(28)
for s in range(0,n,CH):
    ra=np.array(a['r'][s:s+CH]); rb=np.array(b['r'][s:s+CH]); k=(np.arange(s,s+len(ra))&3)
    ang=np.abs(np.array(a['fin'][s:s+CH,0]).view(np.float32))
    for i in range(28):
        x,y=ra[:,i],rb[:,i]
        if IS_F[i]:
            fx=(x&0xffffffff).astype(np.uint32).view(np.float32); fy=(y&0xffffffff).astype(np.uint32).view(np.float32)
            d=(x!=y)&~(np.isnan(fx)&np.isnan(fy)); u=np.abs((x&0xffffffff).astype(np.int64)-(y&0xffffffff).astype(np.int64))
        else:
            fx=x.view(np.float64); fy=y.view(np.float64); d=(x!=y)&~(np.isnan(fx)&np.isnan(fy)); u=np.abs(x.astype(np.int64)-y.astype(np.int64))
        for kk in range(4):
            m=d&(k==kk); cnt[i,kk]+=int(m.sum()); big[i,kk]+=int((m&(u>1)).sum())
        if i in (0,1,2,10,11,12):
            m=d&(k!=3)
            if m.any(): angmax[i]=max(angmax[i],float(ang[m].max()))
print(f'{n//4} Werte je Bereich; "anders (davon >1 ULP)"')
print(f'{"":14s} {"k0 +-2pi/[-1,1]":>22s} {"k1 +-1000":>22s} {"k2 +-0.1/nahe 1":>22s} {"k3 beliebig":>22s}')
for i,nm in enumerate(NAMES):
    print(f'{nm:14s}', ' '.join(f'{cnt[i,kk]:>12d} ({big[i,kk]:>6d})' for kk in range(4)), f' groesster Winkel mit Abweichung (k0-2): {angmax[i]:g}' if i in (0,1,2,10,11,12) else '')
