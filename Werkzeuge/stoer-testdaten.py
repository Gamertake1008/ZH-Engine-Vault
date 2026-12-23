# TEST-ONLY: Waffen und Einheiten fuer stoer-szene-apply.py (Ionen-Raptor JamTime, EMP-Zecke LatchObject) und
# naniten-szene-apply.py (Naniten-Drohne, ShieldCharge) und fahrt-szene-apply.py (Cyborg, Phantom-Schwebepanzer) und
# tarnschild-szene-apply.py (Schild des Ghost). Aus dem
# eigenen Spielordner abgeleitet, nie committen, nie verteilen.
#   py -3.14 stoer-testdaten.py <INIZH.big> <mod-Ordner>
import re, struct, sys

def lies(p):
    d = open(p, 'rb').read(); n = struct.unpack('>I', d[8:12])[0]; i = 16; r = {}
    for _ in range(n):
        a, l = struct.unpack('>II', d[i:i + 8]); e = d.index(b'\0', i + 8); r[d[i + 8:e].decode('latin-1')] = d[a:a + l].decode('latin-1').replace('\r\n', '\n'); i = e + 1
    return r

ini = lies(sys.argv[1])
def objekt(alt, neu):
    for t in ini.values():
        m = re.search(rf'(?m)^Object {alt}\b[^\n]*\n', t)
        if m:
            t = t[m.end():]; return f'Object {neu}\n' + t[:re.search(r'(?m)^End[ \t]*$', t).end()] + '\n'
    raise SystemExit(alt + ' fehlt')

klebt = [m for t in ini.values() for m in re.findall(r'(?ms)^Object (\w+)[^\n]*\n(?:(?!^End).)*?StickyBombUpdate', t)]
print('Haftladungen im Original:', klebt)
zecke = objekt('GLAInfantryTerrorist', 'JGZeckeTest').replace('TerroristSuicideWeapon', 'JGTestZecke')
for modul in ('FireWeaponWhenDeadBehavior', 'ConvertToCarBombCrateCollide'):
    zecke, n = re.subn(rf'(?ms)^  Behavior\s*=\s*{modul}.*?^  End\n', '', zecke); assert n == 1, modul
haftet = objekt('TNTStickyBomb', 'JGZeckeHaftet').replace('TNTDetonationWeapon', 'JGTestZeckeKnall'); assert 'JGTestZeckeKnall' in haftet
drohne = objekt('AmericaVehicleMedic', 'JGNanitenTest')
drohne, n = re.subn(r'(?m)^(    SkipSelfForHealing = Yes)$', r'\1\n    ShieldCharge = 10%', drohne); assert n == 1
cyborg = objekt('AmericaInfantryRanger', 'JGCyborgTest')
cyborg, n = re.subn(r'(?m)^(  Behavior\s*=\s*SquishCollide[^\n]*)$', r'\1\n    OnlyTracksCrush = Yes', cyborg); assert n == 1
tarn = objekt('AmericaInfantryColonelBurton', 'JGTarnTest')
tarn, n = re.subn(r'(?m)^(  Body\s*=\s*ActiveBody[^\n]*)$', r'\1\n    ShieldPercent = 50%\n    ShieldRechargeDelay = 5000\n    ShieldRechargeTime = 4000\n    ShieldOffWhileStealthed = Yes', tarn); assert n == 1
schwebe = ''
for name, zusatz in (('JGSchwebeTest', '  ImmuneToMines = Yes\n'), ('JGSchwebeOhne', '')):
    o, n = re.subn(r'(?m)^  Locomotor\s*=.*$', '  Locomotor = SET_NORMAL BasicAmphibiousLocomotor', objekt('AmericaTankCrusader', name)); assert n == 1
    schwebe += o.replace('\n', '\n' + zusatz, 1) + '\n'
waffen = """Weapon JGTestStoer
  PrimaryDamage = 40
  PrimaryDamageRadius = 0
  AttackRange = 900
  DamageType = EXPLOSION
  DeathType = EXPLODED
  WeaponSpeed = 99999
  DelayBetweenShots = 1000
  ClipSize = 0
  RadiusDamageAffects = ENEMIES
  JamTime = 8000
  JamMinRange = 290
End

Weapon JGTestZecke
  PrimaryDamage = 1
  PrimaryDamageRadius = 0
  AttackRange = 2
  DamageType = EXPLOSION
  DeathType = EXPLODED
  WeaponSpeed = 99999
  DelayBetweenShots = 0
  ClipSize = 0
  RadiusDamageAffects = ENEMIES
  LatchObject = JGZeckeHaftet
  LatchTime = 8000
End

Weapon JGTestZeckeKnall
  PrimaryDamage = 150
  PrimaryDamageRadius = 10
  SecondaryDamage = 40
  SecondaryDamageRadius = 35
  AttackRange = 5
  DamageType = EXPLOSION
  DeathType = EXPLODED
  WeaponSpeed = 99999
  RadiusDamageAffects = SELF ALLIES ENEMIES NEUTRALS
  DelayBetweenShots = 0
  ClipSize = 1
  ClipReloadTime = 0
  AutoReloadsClip = No
  FireSound = BombTruckDefaultBombDetonation
End
"""
dateien = {'Data\\INI\\Object\\JudgementStoerTest.ini': zecke + '\n' + haftet + '\n' + drohne + '\n' + cyborg + '\n' + schwebe + tarn, 'Data\\INI\\Weapon\\JudgementStoerTest.ini': waffen}
kopf = 16 + sum(8 + len(n) + 1 for n in dateien); tab = b''; inhalt = b''
for n, t in dateien.items():
    b = t.replace('\n', '\r\n').encode('latin-1'); tab += struct.pack('>II', kopf + len(inhalt), len(b)) + n.encode() + b'\0'; inhalt += b
open(sys.argv[2] + '/ZZStoerTest.big', 'wb').write(b'BIGF' + struct.pack('<I', kopf + len(inhalt)) + struct.pack('>II', len(dateien), kopf) + tab + inhalt)
