"""bild-diff.py a.bmp b.bmp: Zahl der verschiedenen Pixel, Stufen, Vorzeichen (b-a) und Raster 8x5 (Anteil anders in %)."""
import struct, sys
def bmp(p):
    d = open(p, 'rb').read()
    off = struct.unpack_from('<I', d, 10)[0]; w, h = struct.unpack_from('<ii', d, 18); bp = struct.unpack_from('<H', d, 28)[0] // 8
    st = (w * bp + 3) & ~3
    return w, abs(h), bp, [d[off + (h - 1 - y if h > 0 else y) * st: off + (h - 1 - y if h > 0 else y) * st + w * bp] for y in range(abs(h))]
w, h, bp, A = bmp(sys.argv[1]); _, _, _, B = bmp(sys.argv[2])
hist = {}; plus = minus = 0; grid = [[0] * 8 for _ in range(5)]
for y in range(h):
    ra, rb = A[y], B[y]
    if ra == rb: continue
    for x in range(w):
        m = 0; sgn = 0
        for c in range(3):
            dd = rb[x * bp + c] - ra[x * bp + c]
            if abs(dd) > m: m = abs(dd); sgn = dd
        if m:
            hist[m] = hist.get(m, 0) + 1; grid[y * 5 // h][x * 8 // w] += 1
            if sgn > 0: plus += 1
            else: minus += 1
n = sum(hist.values())
print('anders %d (%.2f%%), max %d, b heller %d, b dunkler %d' % (n, 100.0 * n / (w * h), max(hist) if hist else 0, plus, minus))
print('Stufen:', ' '.join('%d:%d' % (k, hist[k]) for k in sorted(hist)[:12]), '...' if len(hist) > 12 else '')
cell = (w // 8) * (h // 5)
for r in grid: print(' '.join('%5.1f' % (100.0 * v / cell) for v in r))
