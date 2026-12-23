# TEST-ONLY: Gebaeude JGKuppelTest mit DomeSpecialPower, TakeoverSpecialPower und System-Scan fuer kuppel-szene-apply.py (Art
# ausloeser) und virus-szene-apply.py, dazu die Einheit JGGhostTest fuer deren Art ghost. Gemacht aus dem Versorgungsabwurf im eigenen Spielordner. Nie committen, nie verteilen.
#   py -3.14 kuppel-testgebaeude.py <INIZH.big> <mod-Ordner>
import re, struct, sys

def lies(p):
    d = open(p, 'rb').read(); n = struct.unpack('>I', d[8:12])[0]; i = 16; r = {}
    for _ in range(n):
        a, l = struct.unpack('>II', d[i:i + 8]); e = d.index(b'\0', i + 8); r[d[i + 8:e].decode('latin-1')] = d[a:a + l]; i = e + 1
    return r

def objekt(alt, neu):
    for daten in ini:
        t = daten.decode('latin-1').replace('\r\n', '\n'); i = t.find(f'\nObject {alt}\n')
        if i >= 0:
            t = t[i + 1:]
            return t[:t.index('\nEnd\n') + 5].replace(f'Object {alt}', f'Object {neu}', 1)
    raise SystemExit(alt + ' fehlt')

ini = list(lies(sys.argv[1]).values())
# JGGhostTest: die Schwarze Lotus, ihre Fahrzeug-Lähmung durch die Turm-Übernahme ersetzt (SPECIAL_TAKEOVER_TURRET)
ghost = objekt('ChinaInfantryBlackLotus', 'JGGhostTest').replace('SpecialAbilityBlackLotusDisableVehicleHack', 'SpecialAbilityJudgementGhost')
ghost = re.sub(r'(?m)^(\s*EffectDuration\s*=\s*)\S+', r'\g<1>10000', ghost)
assert ghost.count('SpecialAbilityJudgementGhost') == 2
ghost = re.sub(r'(?m)^\s*(StealthForbiddenConditions|HintDetectableConditions)\s*=\s*USING_ABILITY\n', '', ghost)  # hackt getarnt
i = ghost.index('SpecialPowerTemplate    = SpecialAbilityJudgementGhost'); j = ghost.index('  End', i); teil = ghost[i:j]
for feld, wert in (('UnpackTime', 300), ('PackTime', 300), ('PreparationTime', 700)):     # Tuerme entdecken ihn: er muss schnell sein
    teil, n = re.subn(rf'(?m)^(\s*{feld}\s*=\s*)\S+', rf'\g<1>{wert}', teil); assert n == 1, feld
ghost = ghost[:i] + teil.replace('BinaryDataStream', 'JudgementGhostStrahl', 1) + ghost[j:]
o = objekt('AmericaSupplyDropZone', 'JGKuppelTest')
o = re.sub(r'(?ms)^  Behavior\s*=\s*OCLUpdate.*?^  End\n', '', o); o = re.sub(r'(?m)^(\s*EnergyProduction\s*=\s*)\S+', r'\g<1>0', o)
o = o[:o.rindex('\nEnd\n')] + """
  Behavior = DomeSpecialPower ModuleTag_JGKuppel
    SpecialPowerTemplate = JudgementAegisDome
    DomeRadius = 150
    DomeDuration = 45000
    EnemyCommandCenterGap = 100
  End
  Behavior = TakeoverSpecialPower ModuleTag_JGVirus
    SpecialPowerTemplate = JudgementOverlordVirus
    FieldRadius = 100
    WarningTime = 3000
    TakeoverTime = 15000
    MaxTargets = 3
  End
  Behavior = OCLSpecialPower ModuleTag_JGScan
    SpecialPowerTemplate = JudgementSystemScan
    OCL = OCL_JudgementSystemScan
    CreateLocation = CREATE_AT_LOCATION
  End
  Behavior = SpecialPowerCreate ModuleTag_JGKuppel2
  End
End
"""
name = b'Data\\INI\\Object\\JudgementKuppelTest.ini\0'; inhalt = (o + '\n' + ghost).replace('\n', '\r\n').encode('latin-1'); kopf = 16 + 8 + len(name)
open(sys.argv[2] + '/ZZKuppelTest.big', 'wb').write(b'BIGF' + struct.pack('<I', kopf + len(inhalt)) + struct.pack('>II', 1, kopf) + struct.pack('>II', kopf, len(inhalt)) + name + inhalt)
print('JGKuppelTest und JGGhostTest', len(inhalt), 'Byte')
