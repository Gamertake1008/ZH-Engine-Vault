import sys, os
# Zeigt Bytes eines Blocks in zwei Spielstaenden: blkdump.py A.sav B.sav CHUNK_Name Offset Anzahl
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from savediff import blocks
name = sys.argv[3]; off = int(sys.argv[4], 0); n = int(sys.argv[5], 0)
for p in sys.argv[1:3]:
    v = dict(blocks(p))[name]; seg = v[off:off+n]
    print(os.path.basename(p), seg.hex(' '))
    print('   ', ''.join(chr(c) if 32 <= c < 127 else '.' for c in seg))
