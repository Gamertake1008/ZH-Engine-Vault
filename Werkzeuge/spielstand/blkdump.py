import sys, struct
exec(open(r'C:/Users/tanki/AppData/Local/Temp/claude/s/454636219623/scratchpad/savediff.py').read().split('a = blocks')[0])
name=sys.argv[3]; off=int(sys.argv[4]); n=int(sys.argv[5])
for p in sys.argv[1:3]:
    v=dict(blocks(p))[name]; seg=v[off:off+n]
    print(p[-14:], seg.hex(' '))
    print('   ', ''.join(chr(c) if 32<=c<127 else '.' for c in seg))
