# PROBE-MOD zum Ausprobieren von General Mercer, bevor es seine Einheiten, Gebaeude und Knoepfe gibt: Die normale USA bekommt
# alles davon mit Modellen der vorhandenen Einheiten. Nie committen (die .big), nie verteilen, nicht online spielen.
#   py -3.14 mercer-probe.py <INIZH.big> <JudgementDaten.big> <Ausgabe ZZMercerProbe.big>
# Start: generalszh.exe -setCwd <Spielordner> -mod <Ordner mit allen .big>; im Gefecht USA waehlen, Gegner China oder GLA (der
# Computer kann mit den geaenderten Knopfleisten der USA nicht alles bauen).
# Abweichungen vom Plan, nur zum Probieren: kurze Aufladezeiten (AUFLADEN) und Bauzeiten, alle Raenge und 8 Generalspunkte ab Beginn.
import os, re, struct, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ZH-Mercer', 'GameData', 'Judgement'))
import csf

AUFLADEN = {'JudgementAegisDome': 60000, 'JudgementOverlordVirus': 45000, 'JudgementSystemScan': 30000}

def lies(p):
    d = open(p, 'rb').read(); n = struct.unpack('>I', d[8:12])[0]; i = 16; r = {}
    for _ in range(n):
        a, l = struct.unpack('>II', d[i:i + 8]); e = d.index(b'\0', i + 8); r[d[i + 8:e].decode('latin-1')] = d[a:a + l]; i = e + 1
    return r

roh = lies(sys.argv[1]); roh.update(lies(sys.argv[2]))
ini = {k: v.decode('latin-1').replace('\r\n', '\n') for k, v in roh.items() if k.lower().endswith('.ini')}
neu, texte = {}, {}

def wo(art, name):
    treffer = [(k, m) for k, t in ini.items() for m in re.finditer(rf'(?ms)^{art}[ \t]+{name}\b[^\n]*\n.*?^E(?:nd|ND)\b[^\n]*\n?', t)]
    assert len(treffer) == 1, (art, name, len(treffer))
    return treffer[0]

def hol(art, alt, name):
    return re.sub(rf'^{art}[ \t]+{alt}\b', f'{art} {name}', wo(art, alt)[1][0]).rstrip('\n') + '\n'

def aendere(art, name, wie):
    datei, m = wo(art, name); t = ini[datei]
    ini[datei] = neu[datei] = t[:m.start()] + wie(m[0]) + t[m.end():]

def setze(t, feld, wert, anzahl=1):
    t, n = re.subn(rf'(?m)^(\s*{feld}[ \t]*=)[^\n]*$', lambda m: f'{m[1]} {wert}', t); assert n == anzahl, (feld, n); return t

def rein(t, modul, zeilen):                         # Zeilen hinter die Kopfzeile eines Moduls
    t, n = re.subn(rf'(?m)^(  (?:Behavior|Body)\s*=\s*{modul}\b[^\n]*)$', lambda m: m[1] + ''.join(f'\n    {z}' for z in zeilen), t); assert n, modul; return t

def dran(t, text):                                  # Module oder Felder ans Ende des Objekts
    i = t.rindex('\nEnd'); return t[:i] + '\n' + text.strip('\n') + t[i:]

def text(kuerzel, name, erklaerung):
    texte[f'OBJECT:{kuerzel}'] = name; texte[f'CONTROLBAR:{kuerzel}'] = name; texte[f'CONTROLBAR:ToolTip{kuerzel}'] = erklaerung

SCHILD = ['ShieldPercent = 50%', 'ShieldRechargeDelay = 5000', 'ShieldRechargeTime = 4000', 'ShieldNeedsUpgrade = Yes']
def einheit(alt, kuerzel, name, erklaerung, preis, extra=(), knoepfe=()):
    t = hol('Object', alt, kuerzel)
    t, n = re.subn(r'(?ms)^  Prerequisites.*?^  End\n', '', t); assert n == 1
    t = setze(setze(setze(t, 'BuildCost', preis), 'BuildTime', '3.0'), 'DisplayName', f'OBJECT:{kuerzel}')
    t = re.sub(r'(?m)^  Side\s*=.*$', '  Side = America', t); t = setze(t, 'CommandSet', f'{kuerzel}Set')
    t = rein(t, 'ActiveBody', SCHILD + list(extra))
    t = dran(t, '  Behavior = ShieldUpgrade ModuleTag_JGSchild\n    TriggeredBy = Upgrade_JudgementMercerSchild\n  End')
    if not re.search(r'(?m)^  Behavior\s*=\s*ProductionUpdate', t):   # ohne kann die Einheit keinen Schild kaufen
        t = dran(t, '  Behavior = ProductionUpdate ModuleTag_JGKauf\n    MaxQueueEntries = 1\n  End')
    text(kuerzel, name, erklaerung)
    belegt = {1: 'Command_JudgementMercerSchild', **dict(knoepfe), 11: 'Command_AttackMove', 13: 'Command_Guard', 14: 'Command_Stop'}
    saetze.append(f'CommandSet {kuerzel}Set\n' + ''.join(f'  {k} = {b}\n' for k, b in sorted(belegt.items())) + 'End\n')
    bild = re.search(r'(?m)^\s*ButtonImage\s*=\s*(\S+)', t)[1]
    knopf(f'Command_{kuerzel}', 'UNIT_BUILD', f'Object = {kuerzel}', kuerzel, bild, 'BUILD')
    return t

def knopf(name, befehl, wert, kuerzel, bild, rand, zusatz=''):
    k = f'CommandButton {name}\n  Command = {befehl}\n  {wert}\n'
    if kuerzel: k += f'  TextLabel = CONTROLBAR:{kuerzel}\n  DescriptLabel = CONTROLBAR:ToolTip{kuerzel}\n'
    knoepfe.append(k + f'  ButtonImage = {bild}\n  ButtonBorderType = {rand}\n{zusatz}End\n')

saetze, knoepfe, objekte, waffen = [], [], [], []

# --- Kaserne
t = einheit('AmericaInfantryRanger', 'JGPCyborg', 'Cyborg-Trooper (Probe)', 'Fahrzeuge auf Rädern können ihn nicht überrollen, Panzer schon. Gift und Strahlung schaden ihm nicht, er heilt sich langsam selbst.', 400)
t = rein(t, 'SquishCollide', ['OnlyTracksCrush = Yes'])
t, n = re.subn(r'(?m)^(    Armor\s*=\s*)\w+', r'\1JGPCyborgArmor', t); assert n == 2
t = dran(t, '  Behavior = AutoHealBehavior ModuleTag_JGHeilt\n    HealingAmount = 2\n    HealingDelay = 1000\n    StartHealingDelay = 10000\n    StartsActive = Yes\n  End')
objekte.append(t)
ruestung = hol('Armor', 'HumanArmor', 'JGPCyborgArmor').replace('\nEnd', '\n  Armor = POISON 0%\n  Armor = RADIATION 0%\nEnd'); assert 'RADIATION 0%' in ruestung

ghost = einheit('AmericaInfantryPathfinder', 'JGPGhost', 'Ghost (Probe)', 'Held, getarnt. Übernimmt einen gegnerischen Turm für 10 Sekunden. Sein Schild schützt nur, solange er nicht getarnt ist: Beim Schießen wird er sichtbar.', 1500,
    ['ShieldOffWhileStealthed = Yes'], [(3, 'Command_JGPGhostTurm')])
ghost = ghost.replace('USAPathfinderSniperRifle', 'JGPGhostGewehr')
ghost = setze(setze(ghost, 'StealthForbiddenConditions', 'ATTACKING'), 'StealthDelay', '2500')
ghost = setze(ghost, 'AutoAcquireEnemiesWhenIdle', 'Yes')            # getarnt schiesst er nicht von selbst
ghost = dran(ghost, '''  MaxSimultaneousOfType = 1
  Behavior = SpecialAbility ModuleTag_JGTurm1
    SpecialPowerTemplate = SpecialAbilityJudgementGhost
    UpdateModuleStartsAttack = Yes
  End
  Behavior = SpecialAbilityUpdate ModuleTag_JGTurm2
    SpecialPowerTemplate = SpecialAbilityJudgementGhost
    StartAbilityRange = 150.0
    UnpackTime = 300
    PackTime = 300
    PreparationTime = 700
    EffectDuration = 10000
    DisableFXParticleSystem = DisabledEffectBinaryShower0
    SpecialObject = JudgementGhostStrahl
    PrepSoundLoop = BlackLotusPrepLoop
    TriggerSound = BlackLotusTrigger
  End''')
objekte.append(ghost)
g = hol('Weapon', 'USAPathfinderSniperRifle', 'JGPGhostGewehr'); g = re.sub(r'(?m)^\s*FireSound\s*=.*\n', '', g); waffen.append(g)
text('JGPGhostTurm', 'Turm übernehmen', 'Der gegnerische Turm gehört dir 10 Sekunden lang.')
knopf('Command_JGPGhostTurm', 'SPECIAL_POWER', 'SpecialPower = SpecialAbilityJudgementGhost', 'JGPGhostTurm', 'SSVehicleHack', 'ACTION',
    '  Options = OK_FOR_MULTI_SELECT NEED_TARGET_ENEMY_OBJECT\n  CursorName = Hack\n  InvalidCursorName = GenericInvalid\n')

z = einheit('GLAInfantryTerrorist', 'JGPZecke', 'EMP-Zecke (Probe)', 'Getarnt. Schicke sie auf ein gegnerisches Fahrzeug: Sie lähmt es 8 Sekunden und explodiert dann.', 400)
z = z.replace('TerroristSuicideWeapon', 'JGPZeckeWaffe')
for modul in ('FireWeaponWhenDeadBehavior', 'ConvertToCarBombCrateCollide'):
    z, n = re.subn(rf'(?ms)^  Behavior\s*=\s*{modul}.*?^  End\n', '', z); assert n == 1, modul
z = dran(z, '''  Behavior = StealthUpdate ModuleTag_JGTarn
    StealthDelay = 1000
    StealthForbiddenConditions = NONE
    FriendlyOpacityMin = 30.0%
    FriendlyOpacityMax = 80.0%
    PulseFrequency = 500
    InnateStealth = Yes
  End''')
haftet = hol('Object', 'TNTStickyBomb', 'JGPZeckeHaftet').replace('TNTDetonationWeapon', 'JGPZeckeKnall'); assert 'JGPZeckeKnall' in haftet
objekte += [z, haftet]
grund = '  PrimaryDamageRadius = {}\n  AttackRange = {}\n  DamageType = EXPLOSION\n  DeathType = EXPLODED\n  WeaponSpeed = 99999\n  DelayBetweenShots = 0\n'
waffen.append('Weapon JGPZeckeWaffe\n  PrimaryDamage = 1\n' + grund.format(0, 2) + '  ClipSize = 0\n  RadiusDamageAffects = ENEMIES\n  LatchObject = JGPZeckeHaftet\n  LatchTime = 8000\nEnd\n')
waffen.append('Weapon JGPZeckeKnall\n  PrimaryDamage = 150\n' + grund.format(10, 5) + '  SecondaryDamage = 40\n  SecondaryDamageRadius = 35\n  RadiusDamageAffects = SELF ALLIES ENEMIES NEUTRALS\n'
    '  ClipSize = 1\n  ClipReloadTime = 0\n  AutoReloadsClip = No\n  FireSound = BombTruckDefaultBombDetonation\nEnd\n')

# --- Waffenfabrik
objekte.append(einheit('AmericaTankCrusader', 'JGPVanguard', 'Vanguard-Cyberpanzer (Probe)', 'Kampfpanzer. Mit gekauftem Schild hält er 50 % mehr aus.', 1250))
t = einheit('AmericaTankPaladin', 'JGPRailgun', 'Railgun-Panzer (Probe)', 'Der Schuss durchschlägt bis zu 4 Feinde in einer Linie. Eigene Einheiten trifft er nicht.', 1600)
t, n = re.subn(r'(Weapon\s*=\s*PRIMARY)\s+PaladinTankGun', r'\1 JGPRailgunWaffe', t); assert n; objekte.append(t)
waffen.append('''Weapon JGPRailgunWaffe
  PrimaryDamage = 100.0
  PrimaryDamageRadius = 0.0
  AttackRange = 250.0
  MinTargetPitch = -30
  MaxTargetPitch = 80
  DamageType = ARMOR_PIERCING
  DeathType = NORMAL
  WeaponSpeed = 999999
  WeaponRecoil = 7
  FireSound = JGRailgunShot
  RadiusDamageAffects = ALLIES ENEMIES NEUTRALS
  DelayBetweenShots = 3000
  ClipSize = 0
  ClipReloadTime = 0
  PierceTargets = 4
  PierceDamage = 60%
  PierceDistance = 150.0
  PierceWidth = 4.0
  RailBeamWidth = 1.2
End
''')
t = einheit('ChinaTankBattleMaster', 'JGPPhantom', 'Phantom-Schwebepanzer (Probe)', 'Fährt auch übers Wasser und löst keine Minen aus.', 1100)
t = re.sub(r'(?m)^  Locomotor\s*=\s*SET_NORMAL_UPGRADED.*\n', '', t)
t, n = re.subn(r'(?m)^  Locomotor\s*=.*$', '  Locomotor = SET_NORMAL BasicAmphibiousLocomotor', t); assert n == 1
objekte.append(dran(t, '  ImmuneToMines = Yes'))
t = einheit('AmericaVehicleMedic', 'JGPNaniten', 'Naniten-Drohne (Probe)', 'Repariert Fahrzeuge in der Nähe und lädt ihre Schilde, auch bei Verbündeten und unter Beschuss.', 800)
t, n = re.subn(r'(?m)^(    SkipSelfForHealing = Yes)$', r'\1\n    ShieldCharge = 10%', t); assert n == 1; objekte.append(t)

# --- Flugplatz
t = einheit('AmericaJetRaptor', 'JGPRaptor', 'Ionen-Raptor (Probe)', 'Nur gegen Bodenziele. Getroffene Artillerie (zum Beispiel ein SCUD-Werfer) kann 8 Sekunden lang nicht schießen.', 1600)
assert 'RaptorJetMissileWeapon' in t; objekte.append(t.replace('RaptorJetMissileWeapon', 'JGPRaptorWaffe'))
g = setze(setze(hol('Weapon', 'RaptorJetMissileWeapon', 'JGPRaptorWaffe'), 'AntiAirborneVehicle', 'No'), 'PrimaryDamage', '25.0')    # sonst ist die Artillerie tot statt gestoert
waffen.append(dran(g, '  JamTime = 8000\n  JamMinRange = 290'))

# --- Bulldozer: Serverfarm
f = hol('Object', 'AmericaSupplyDropZone', 'JGPFarm')
f = re.sub(r'(?ms)^  Prerequisites.*?^  End\n', '', f); f, n = re.subn(r'(?ms)^  Behavior\s*=\s*OCLUpdate.*?^  End\n', '', f); assert n == 1
f = setze(setze(setze(f, 'EnergyProduction', 0), 'BuildTime', '8.0'), 'DisplayName', 'OBJECT:JGPFarm')
objekte.append(dran(f, '  Behavior = PowerIncomeUpdate ModuleTag_JGFarm\n    PayInterval = 1000\n    MaxPower = 10\n    MoneyPerPower = 0.8\n  End'))
text('JGPFarm', 'Serverfarm (Probe)', 'Macht aus Strom, den du übrig hast, Geld. Baue dazu Kraftwerke.')
knopf('Command_JGPFarm', 'DOZER_CONSTRUCT', 'Object = JGPFarm', 'JGPFarm', 'SADropZone', 'BUILD')

# --- Kommandozentrale: Kuppel, Virus, Scan
aendere('Object', 'AmericaCommandCenter', lambda t: dran(t, '''  Behavior = DomeSpecialPower ModuleTag_JGKuppel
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
  End'''))
for name, zeit in AUFLADEN.items(): aendere('SpecialPower', name, lambda t: setze(t, 'ReloadTime', zeit))
text('JGPKuppel', 'Aegis-Kuppel', 'Stellt 45 Sekunden lang eine Kuppel auf. Gegnerische Schüsse prallen ab, du und Verbündete schießen hindurch. Geht nur auf aufgedecktem Gebiet.')
FAEHIG = '  Options = {}NEED_TARGET_POS CONTEXTMODE_COMMAND\n  RadiusCursorType = {}\n  InvalidCursorName = GenericInvalid\n'
for kurz, kraft, label, bild, kreis, science in (('Kuppel', 'JudgementAegisDome', 'JGPKuppel', 'JGMercerSchild', 'FRIENDLY_SPECIALPOWER', ''),
        ('Virus', 'JudgementOverlordVirus', 'JGPVirus', 'SSVehicleHack', 'OFFENSIVE_SPECIALPOWER', 'NEED_SPECIAL_POWER_SCIENCE '),
        ('Scan', 'JudgementSystemScan', 'JGPScan', 'SSSpySat', 'SPYSATELLITE', 'NEED_SPECIAL_POWER_SCIENCE ')):
    knopf(f'Command_JGP{kurz}', 'SPECIAL_POWER', f'SpecialPower = {kraft}', label, bild, 'ACTION', FAEHIG.format(science, kreis))
    knopf(f'Command_JGP{kurz}Leiste', 'SPECIAL_POWER_FROM_SHORTCUT', f'SpecialPower = {kraft}', label, bild, 'ACTION', FAEHIG.format(science, kreis))
text('JGPVirus', 'Overlord-Virus', 'Übernimmt nach 3 Sekunden bis zu 3 gegnerische Fahrzeuge für 15 Sekunden.')
text('JGPScan', 'System-Scan', 'Deckt 20 Sekunden lang ein Gebiet auf, auch Getarntes. Gegnerische Gebäude zeigen, was sie gerade bauen.')

# --- Generalspunkte
for kurz, science, bild in (('Kondensatoren', 'SchildKondensatoren', 'JGMercerSchild'), ('SystemScan', 'SystemScan', 'SSSpySat'), ('Verstaerkung', 'Schildverstaerkung', 'JGMercerSchild'), ('Virus', 'OverlordVirus', 'SSVehicleHack')):
    knopf(f'Command_JGPKauf{kurz}', 'PURCHASE_SCIENCE', f'Science = SCIENCE_Judgement{science}', '', bild, 'UPGRADE')
aendere('PlayerTemplate', 'FactionAmerica', lambda t: dran(setze(t, 'IntrinsicSciences', 'SCIENCE_AMERICA SCIENCE_Rank3 SCIENCE_Rank5'), '  IntrinsicSciencePurchasePoints = 8'))

# --- Knopfleisten der normalen USA
def leiste(name, plaetze):
    def wie(t):
        for platz, was in plaetze.items():
            t = re.sub(rf'(?m)^\s*{platz}\s*=.*\n', '', t)
            if was: t = re.sub(r'\n(E(?:nd|ND)\b)', rf'\n  {platz} = {was}\n\1', t, count=1)
        return t
    aendere('CommandSet', name, wie)
# Oben Mercer, unten Normales; was mit demselben Bild zweimal da waere, faellt weg.
leiste('AmericaCommandCenterCommandSet', {2: None, 3: 'Command_JGPKuppel', 5: 'Command_JGPVirus', 7: 'Command_JGPScan', 10: None})
leiste('AmericaBarracksCommandSet', {1: 'Command_JGPCyborg', 2: 'Command_ConstructAmericaInfantryMissileDefender', 3: 'Command_JGPGhost', 4: 'Command_ConstructAmericaInfantryColonelBurton', 5: 'Command_JGPZecke', 6: None, 7: None, 8: None})
leiste('AmericaWarFactoryCommandSet', {1: 'Command_JGPVanguard', 2: 'Command_ConstructAmericaVehicleTomahawk', 3: 'Command_JGPRailgun', 4: 'Command_ConstructAmericaVehicleHumvee', 5: 'Command_JGPPhantom', 6: 'Command_ConstructAmericaVehicleAvenger', 7: 'Command_JGPNaniten', 8: 'Command_ConstructAmericaVehicleMicrowave', 9: None, 11: None})
leiste('AmericaAirfieldCommandSet', {1: 'Command_JGPRaptor'})
leiste('AmericaDozerCommandSet', {4: 'Command_JGPFarm'})
leiste('SCIENCE_AMERICA_CommandSetRank1', {1: 'Command_JGPKaufKondensatoren', 2: 'Command_JGPKaufSystemScan'})
leiste('SCIENCE_AMERICA_CommandSetRank8', {1: 'Command_JGPKaufVerstaerkung', 2: 'Command_JGPKaufVirus'})
leiste('SpecialPowerShortcutUSA', {1: 'Command_JGPKuppelLeiste', 3: 'Command_JGPVirusLeiste', 10: 'Command_JGPScanLeiste'})

neu['Data\\INI\\Object\\JudgementMercerProbe.ini'] = '\n'.join(objekte)
neu['Data\\INI\\Weapon\\JudgementMercerProbe.ini'] = '\n'.join(waffen)
neu['Data\\INI\\Armor\\JudgementMercerProbe.ini'] = ruestung
neu['Data\\INI\\CommandButton\\JudgementMercerProbe.ini'] = '\n'.join(knoepfe)
neu['Data\\INI\\CommandSet\\JudgementMercerProbe.ini'] = '\n'.join(saetze)
# Das Spiel uebergeht unbekannte Namen stumm: alles mit JGP muss irgendwo definiert sein
alles = '\n'.join(neu.values()); da = set(re.findall(r'(?m)^(?:Object|Weapon|Armor|CommandButton|CommandSet)[ \t]+(\w*JGP\w*)', alles))
fehlt = {w for w in re.findall(r'(?m)^[^;\n]*=.*?\b(\w*JGP\w*)', alles) if w not in da and not w.startswith(('JGPKuppel', 'JGPVirus', 'JGPScan', 'ToolTip')) and f'OBJECT:{w}' not in texte}
assert not fehlt, fehlt
dateien = {k: v.replace('\n', '\r\n').encode('latin-1') for k, v in neu.items()}
for k in [k for k in roh if k.lower().endswith('generals.csf')]:
    kopf_csf, labels = csf.lies(roh[k]); da = {n.lower() for n, _ in labels}
    assert not any(n.lower() in da for n in texte); dateien[k] = csf.schreibe(kopf_csf, labels + [(n, [(t, None)]) for n, t in texte.items()])
kopf = 16 + sum(8 + len(n) + 1 for n in dateien); tab = b''; inhalt = b''
for n, b in sorted(dateien.items()):
    tab += struct.pack('>II', kopf + len(inhalt), len(b)) + n.encode() + b'\0'; inhalt += b
open(sys.argv[3], 'wb').write(b'BIGF' + struct.pack('<I', kopf + len(inhalt)) + struct.pack('>II', len(dateien), kopf) + tab + inhalt)
print('ok', {k: len(v) for k, v in dateien.items()})
