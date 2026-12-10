import sys, struct, collections
# Liest die Befehle eines Replays (Format wie RecorderClass::readReplayHeader/appendNextCommand).
#   repcmds.py datei.rep            -> Befehlstypen mit Anzahl und Spielern
#   repcmds.py datei.rep TYP,TYP    -> Frames der Befehle, die nicht in der Liste stehen
ARG = {0: 4, 1: 4, 2: 1, 3: 4, 4: 4, 5: 4, 6: 12, 7: 8, 8: 16, 9: 4, 10: 2}
def read(path):
    d = open(path, 'rb').read(); i = 6
    i += 4 + 4 + 4 + 1 + 1 + 8          # start, end, frameCount, desync, quitEarly, discons[8]
    def wstr(i):
        while d[i:i+2] != b'\0\0': i += 2
        return i + 2
    def astr(i):
        j = d.index(b'\0', i); return d[i:j].decode('latin1'), j + 1
    i = wstr(i); i += 16; i = wstr(i); i = wstr(i); i += 12
    opts, i = astr(i); local, i = astr(i)
    i += 16                             # difficulty, original game mode, rank points, max FPS
    cmds = []
    while i + 12 <= len(d):
        frame, typ, player = struct.unpack_from('<IiI', d, i); i += 12
        n = d[i]; i += 1; size = 0
        for _ in range(n):
            t, c = d[i], d[i+1]; i += 2; size += ARG[t] * c
        i += size
        cmds.append((frame, typ, player))
    return opts, local, cmds
if __name__ == '__main__':
    opts, local, cmds = read(sys.argv[1])
    print('lokal', local, '| Befehle', len(cmds), '| letzter Frame', cmds[-1][0] if cmds else None)
    if len(sys.argv) < 3:
        c = collections.Counter((t for f, t, p in cmds))
        for t, k in c.most_common():
            print(t, k, sorted(set(p for f, tt, p in cmds if tt == t)))
    else:
        skip = set(int(x) for x in sys.argv[2].split(','))
        print(sorted(set(f for f, t, p in cmds if t not in skip)))
