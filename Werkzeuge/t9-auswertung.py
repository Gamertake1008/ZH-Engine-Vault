"""Weg Schritt 9: Varianten aus t9-varianten.ps1 auswerten. Je Variante und Bild: DX8 gegen DX11 (Pixel anders, davon
um 1, um 2, 3-8, >8, groesste Abweichung), ob beide Seiten fuer sich wiederholbar sind, und wie viele Pixel die Variante
in der DX8-exe gegen 'ohne' aendert (zeigt, dass der Schalter wirkt).   python t9-auswertung.py <t9-ordner> [variante ...]"""
import sys, os, numpy as np
def bmp(p):
    d=open(p,'rb').read(); off=int.from_bytes(d[10:14],'little'); w=int.from_bytes(d[18:22],'little'); h=int.from_bytes(d[22:26],'little',signed=True); bpp=int.from_bytes(d[28:30],'little')//8
    row=(w*bpp+3)&~3; return np.frombuffer(d,np.uint8,offset=off,count=row*abs(h)).reshape(abs(h),row)[:,:w*bpp].reshape(abs(h),w,bpp)[:,:,:3].astype(int)
root=sys.argv[1]; want=sys.argv[2:]
for v in sorted(x for x in os.listdir(root) if os.path.isdir(os.path.join(root,x)) and x!='options-sicherung'):
    if want and v not in want: continue
    for rep in sorted(os.listdir(os.path.join(root,v))):
        d8=os.path.join(root,v,rep,'dx8-1')
        if not os.path.isdir(d8): continue
        for f in sorted(x for x in os.listdir(d8) if x.startswith('frame_')):
            try:
                a=bmp(os.path.join(d8,f)); a2=bmp(os.path.join(root,v,rep,'dx8-2',f))
                b=bmp(os.path.join(root,v,rep,'dx11-1',f)); b2=bmp(os.path.join(root,v,rep,'dx11-2',f))
            except FileNotFoundError: print(f'{v:12s} {rep:14s} {f[6:12]} FEHLT'); continue
            d=np.abs(a-b).max(axis=2)
            s8=int((a!=a2).any(axis=2).sum()); s11=int((b!=b2).any(axis=2).sum())
            o=os.path.join(root,'ohne',rep,'dx8-1',f); eff=int((np.abs(bmp(o)-a).max(axis=2)>0).sum()) if os.path.exists(o) and v!='ohne' else -1
            print(f'{v:12s} {rep:14s} {f[6:12]} anders {int((d>0).sum()):6d} =1 {int((d==1).sum()):6d} =2 {int((d==2).sum()):5d} 3-8 {int(((d>2)&(d<9)).sum()):5d} >8 {int((d>8).sum()):5d} max {int(d.max()):3d} | DX8/DX8 {s8} DX11/DX11 {s11} | Wirkung {eff}')
