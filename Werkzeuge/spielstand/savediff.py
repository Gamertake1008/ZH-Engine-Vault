import sys, struct
# Save files: blocks of [len byte][name chars][Int size][data]; ends with "SG_EOF".
def blocks(p):
    d = open(p, 'rb').read(); i = 0; out = []
    while i < len(d):
        n = d[i]; name = d[i+1:i+1+n].decode('latin1'); i += 1 + n
        if name == 'SG_EOF':
            break
        size = struct.unpack_from('<i', d, i)[0]; i += 4
        out.append((name, d[i:i+size])); i += size
    return out
if __name__ == "__main__":
    a = blocks(sys.argv[1]); b = blocks(sys.argv[2])
    print(len(a), len(b))
    bd = dict(); [bd.setdefault(n, v) for n, v in b]
    for n, v in a:
        w = bd.get(n)
        if w is None:
            print('only in A', n, len(v)); continue
        if v != w:
            first = next((k for k in range(min(len(v), len(w))) if v[k] != w[k]), min(len(v), len(w)))
            ndiff = sum(1 for k in range(min(len(v), len(w))) if v[k] != w[k])
            print('DIFF %-28s A %8d B %8d first@%d bytes-diff %d' % (n, len(v), len(w), first, ndiff))
    for n, v in b:
        if n not in dict(a):
            print('only in B', n, len(v))
