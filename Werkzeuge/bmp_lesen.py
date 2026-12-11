"""Ersatz fuer PIL beim Lesen der 24/32-Bit-BMP der Aufnahmen (Kanalreihenfolge BGR; fuer Abweichungen egal)."""
import numpy as np
def bmp(p):
    d=open(p,'rb').read(); off=int.from_bytes(d[10:14],'little'); w=int.from_bytes(d[18:22],'little'); h=int.from_bytes(d[22:26],'little',signed=True); bpp=int.from_bytes(d[28:30],'little')//8
    row=(w*bpp+3)&~3; a=np.frombuffer(d,np.uint8,offset=off,count=row*abs(h)).reshape(abs(h),row)[:,:w*bpp].reshape(abs(h),w,bpp)[:,:,:3].astype(int)
    return a[::-1] if h>0 else a
