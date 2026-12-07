# Writes the test INI for W3DTerrainParticles: ParticleSystem.ini from the .big files
# (PatchINI.big wins over INIZH.big, as in the game), every "IsGroundAligned = Yes"
# replaced by "Conforming". Usage: conforming_ini.py <game dir> <out file>
import re, struct, sys

game, out = sys.argv[1], sys.argv[2]


def find(big):
    d = open(big, 'rb').read()
    assert d[:4] == b'BIGF'
    n = struct.unpack('>I', d[8:12])[0]
    pos = 16
    for _ in range(n):
        off, size = struct.unpack('>II', d[pos:pos + 8]); pos += 8
        e = d.index(b'\0', pos); name = d[pos:e].decode('latin-1'); pos = e + 1
        if name.lower().replace(chr(92), '/') == 'data/ini/particlesystem.ini':
            return d[off:off + size]
    return None


data = None
for big in ('PatchINI.big', 'INIZH.big'):
    data = find(game + '/' + big)
    if data is not None:
        print('aus', big, len(data), 'Bytes')
        break
assert data is not None
text = data.decode('latin-1')
pat = re.compile(r'(IsGroundAligned\s*=\s*)Yes', re.IGNORECASE)
text, count = pat.subn(r'\1Conforming', text)
print('ersetzt:', count)
open(out, 'wb').write(text.encode('latin-1'))
