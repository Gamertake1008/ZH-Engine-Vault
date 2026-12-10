import sys, os, glob, hashlib
a, b = sys.argv[1], sys.argv[2]
same = diff = miss = 0
for f in sorted(glob.glob(os.path.join(a, '*', '*', 'frame_*.bmp'))):
    rel = os.path.relpath(f, a); g = os.path.join(b, rel)
    if not os.path.exists(g): miss += 1; print('fehlt', rel); continue
    if open(f,'rb').read() == open(g,'rb').read(): same += 1
    else: diff += 1; print('anders', rel)
print('gleich', same, 'anders', diff, 'fehlt', miss)
