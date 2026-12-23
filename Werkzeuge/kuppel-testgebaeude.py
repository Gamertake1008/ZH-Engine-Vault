# TEST-ONLY: Gebaeude JGKuppelTest mit DomeSpecialPower fuer kuppel-szene-apply.py (Art ausloeser), gemacht aus dem
# Versorgungsabwurf im eigenen Spielordner. Nie committen, nie verteilen.
#   py -3.14 kuppel-testgebaeude.py <INIZH.big> <mod-Ordner>
import re, struct, sys

def lies(p):
    d = open(p, 'rb').read(); n = struct.unpack('>I', d[8:12])[0]; i = 16; r = {}
    for _ in range(n):
        a, l = struct.unpack('>II', d[i:i + 8]); e = d.index(b'\0', i + 8); r[d[i + 8:e].decode('latin-1')] = d[a:a + l]; i = e + 1
    return r

for daten in lies(sys.argv[1]).values():
    t = daten.decode('latin-1').replace('\r\n', '\n'); i = t.find('\nObject AmericaSupplyDropZone\n')
    if i >= 0:
        break
o = t[i + 1:]; o = o[:o.index('\nEnd\n') + 5].replace('Object AmericaSupplyDropZone', 'Object JGKuppelTest', 1)
o = re.sub(r'(?ms)^  Behavior\s*=\s*OCLUpdate.*?^  End\n', '', o); o = re.sub(r'(?m)^(\s*EnergyProduction\s*=\s*)\S+', r'\g<1>0', o)
o = o[:o.rindex('\nEnd\n')] + """
  Behavior = DomeSpecialPower ModuleTag_JGKuppel
    SpecialPowerTemplate = JudgementAegisDome
    DomeRadius = 150
    DomeDuration = 45000
    EnemyCommandCenterGap = 100
  End
  Behavior = SpecialPowerCreate ModuleTag_JGKuppel2
  End
End
"""
name = b'Data\\INI\\Object\\JudgementKuppelTest.ini\0'; inhalt = o.replace('\n', '\r\n').encode('latin-1'); kopf = 16 + 8 + len(name)
open(sys.argv[2] + '/ZZKuppelTest.big', 'wb').write(b'BIGF' + struct.pack('<I', kopf + len(inhalt)) + struct.pack('>II', 1, kopf) + struct.pack('>II', kopf, len(inhalt)) + name + inhalt)
print('JGKuppelTest', len(inhalt), 'Byte')
