"""krt-alle/krt-extra: Block-Hashes x86 gegen x64 vergleichen. Ein Block = 65536 aufeinanderfolgende float-Bitmuster
   (Block b: Bits b<<16 .. b<<16|0xFFFF). Gibt die Betragsbereiche der abweichenden Bloecke aus.
   python alle-vergleich.py a.bin b.bin [zweiarg]"""
import sys, numpy as np
a=np.fromfile(sys.argv[1],np.uint64); b=np.fromfile(sys.argv[2],np.uint64)
d=np.nonzero(a!=b)[0]
if len(sys.argv)>3:
    print(f'{len(d)} von {len(a)} Bloecken anders (Zufallspaare, je Block 65536)'); sys.exit()
def lo(bk): return float(np.uint32(bk<<16).view(np.float32))
def hi(bk): return float(np.uint32((bk<<16)|0xFFFF).view(np.float32))
pos=[int(x) for x in d if x<0x8000]; neg=[int(x) for x in d if x>=0x8000]
mags=sorted(set([x&0x7FFF for x in d]))
print(f'{len(d)} von 65536 Bloecken anders', end='')
if not len(d): print(); sys.exit()
fin=[m for m in mags if m<0x7F80]
print(f'; davon endliche Betraege: {len(fin)} Bloecke' + (f', kleinster Betrag ab {abs(lo(fin[0])):g}' if fin else ''), '; NaN/Inf-Bloecke:', len(mags)-len(fin))
