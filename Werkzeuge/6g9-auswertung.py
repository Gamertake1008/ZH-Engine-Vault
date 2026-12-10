"""6g9: DX8 gegen DX11 je Variante (Ordner aus 6g9-flat.ps1). python 6g9-auswertung.py <lauf> [dx8-name dx11-name]"""
import sys, os, numpy as np
def bmp(p):
    d=open(p,'rb').read(); off=int.from_bytes(d[10:14],'little'); w=int.from_bytes(d[18:22],'little'); h=int.from_bytes(d[22:26],'little',signed=True); bpp=int.from_bytes(d[28:30],'little')//8
    row=(w*bpp+3)&~3; return np.frombuffer(d,np.uint8,offset=off,count=row*abs(h)).reshape(abs(h),row)[:,:w*bpp].reshape(abs(h),w,bpp)[:,:,:3].astype(int)
r=sys.argv[1]; e8=sys.argv[2] if len(sys.argv)>2 else 'generalszh-flat-dx8'; e11=sys.argv[3] if len(sys.argv)>3 else 'generalszh-flat-dx11'
for v in sorted(os.listdir(os.path.join(r,e8))):
    out=[]
    for f in sorted(x for x in os.listdir(os.path.join(r,e8,v)) if x.startswith('frame_')):
        a=bmp(os.path.join(r,e8,v,f)); b=bmp(os.path.join(r,e11,v,f)); d=np.abs(a-b).max(axis=2)
        out.append(f'{f[6:12]}: {int((d>0).sum()):6d} px, max {d.max():3d}, >8: {int((d>8).sum())}')
    print(f'{v:15s}', ' | '.join(out))
