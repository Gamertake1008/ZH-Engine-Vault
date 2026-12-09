"""A3: compares two playlog runs call by call in order (handle numbers differ between devices).
Per replay: frames equal per call?, answers equal?, first differing frame, 'plays' counts,
and the largest number of calls answered 'plays' within one frame (a rough channel fill).
   python playlog-reihe.py D:\\ZH-Messung\\playlog\\miles-1 D:\\ZH-Messung\\playlog\\openal-1"""
import os, sys
from collections import Counter


def load(p):
    out = []
    with open(p) as f:
        for line in f:
            s = line.split()
            if len(s) == 3:
                out.append((int(s[0]), int(s[2])))
    return out


a_dir, b_dir = sys.argv[1], sys.argv[2]
for name in sorted(n for n in os.listdir(a_dir) if n.endswith('.txt') and '.out.' not in n and '.err.' not in n):
    a, b = load(os.path.join(a_dir, name)), load(os.path.join(b_dir, name))
    n = min(len(a), len(b))
    frame_diff = sum(1 for i in range(n) if a[i][0] != b[i][0])
    ans_diff = [i for i in range(n) if a[i][1] != b[i][1]]
    a1b0 = sum(1 for i in ans_diff if a[i][1] == 1)
    first = a[ans_diff[0]][0] if ans_diff else None
    pa = Counter(f for f, r in a if r); pb = Counter(f for f, r in b if r)
    print(f'{name[:-4]}: Aufrufe {len(a)}/{len(b)}, Frame anders {frame_diff}; Antwort anders {len(ans_diff)} '
          f'({100.0 * len(ans_diff) / max(n, 1):.2f} %; A spielt/B nicht {a1b0}, A nicht/B spielt {len(ans_diff) - a1b0}), '
          f'erster Frame {first}; "spielt" je Frame max A {max(pa.values(), default=0)} B {max(pb.values(), default=0)}')
