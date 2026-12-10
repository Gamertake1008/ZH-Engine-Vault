"""6g9: Pixel ueber 8 je Variante einordnen: wie normal (gleiche Stelle auch ohne flaches Gelaende), Kante (Wert der
einen Seite in der 3x3-Nachbarschaft der anderen, Abstand <= 2), Rest.  python 6g9-ausreisser.py <lauf>"""
import sys, os, numpy as np
def bmp(p):
    d=open(p,'rb').read(); off=int.from_bytes(d[10:14],'little'); w=int.from_bytes(d[18:22],'little'); h=int.from_bytes(d[22:26],'little',signed=True); bpp=int.from_bytes(d[28:30],'little')//8
    row=(w*bpp+3)&~3; return np.frombuffer(d,np.uint8,offset=off,count=row*abs(h)).reshape(abs(h),row)[:,:w*bpp].reshape(abs(h),w,bpp)[:,:,:3].astype(int)
r=sys.argv[1]; e8='generalszh-flat-dx8'; e11='generalszh-flat-dx11'
vs=sorted(os.listdir(os.path.join(r,e8)))
for f in sorted(x for x in os.listdir(os.path.join(r,e8,'A-normal')) if x.startswith('frame_')):
    n8=bmp(os.path.join(r,e8,'A-normal',f)); n11=bmp(os.path.join(r,e11,'A-normal',f)); nbig=np.abs(n8-n11).max(axis=2)>8
    for v in vs[1:]:
        a=bmp(os.path.join(r,e8,v,f)); b=bmp(os.path.join(r,e11,v,f)); d=np.abs(a-b).max(axis=2)
        same=kante=rest=0; rest_pos=[]
        H,W=d.shape
        for y,x in zip(*np.nonzero(d>8)):
            if nbig[y,x]: same+=1; continue
            y0,y1,x0,x1=max(0,y-1),min(H,y+2),max(0,x-1),min(W,x+2)
            if np.abs(a[y0:y1,x0:x1]-b[y,x]).max(axis=2).min()<=2 or np.abs(b[y0:y1,x0:x1]-a[y,x]).max(axis=2).min()<=2: kante+=1
            else: rest+=1; rest_pos.append((int(y),int(x),int(d[y,x])))
        print(f[6:12], f'{v:15s} >8: {int((d>8).sum()):3d} = wie normal {same}, Kante {kante}, Rest {rest}', rest_pos[:6])
