"""Fairness-Rechner: Was haelt eine Einheit je Dollar aus, was teilt sie je Dollar aus?

  py -3.14 fairness.py <JudgementDaten.big> <INIZH.big> [Einheit ...]        ohne Einheiten: alle von Mercer und ihre Gegenstuecke

Liest nur die Spieldaten (Original und unsere), schreibt nichts. Es sind Papierwerte im Stand: ohne Flaechenschaden auf mehrere Ziele,
Daneben-Schuesse, Ausbauten und Veteranen. Damit findet man Ausreisser; ob es sich gut spielt, zeigt nur das Spiel.

S/s = Schaden je Sekunde nach Panzerung, gegen Fussvolk, Panzer, Gebaeude, Flugzeug.   Leben mit gekauftem Schild (100 $ zum Preis gerechnet).
Duell = Kampfwert je Geld gegen Panzer, Battlemaster = 1,0 (Lanchester: Schaden x Leben / Preis^2). 2,0 heisst: fuer dasselbe Geld doppelt so stark.
"""
import re
import struct
import sys

ZIELE = {'Fuss': 'HumanArmor', 'Panzer': 'TankArmor', 'Haus': 'StructureArmor', 'Flug': 'AirplaneArmor'}
PAARE = (('AmericaInfantryRanger', 'JudgementMercerCyborg'), ('AmericaInfantryMissileDefender', 'JudgementMercerTitan'), ('AmericaTankCrusader', 'JudgementMercerVanguard'), ('AmericaTankPaladin', 'JudgementMercerPhantom'),
         ('AmericaTankAvenger', 'JudgementMercerLaserfahrzeug'), ('AmericaVehicleTomahawk', 'JudgementMercerArtillerie'), ('ChinaTankOverlord', 'JudgementMercerAtlas'), ('ChinaTankGattling', 'JudgementMercerZenit'),
         ('ChinaTankBattleMaster', 'JudgementMercerGoliath'), ('ChinaVehicleNukeLauncher', 'JudgementMercerSonne'), ('ChinaVehicleInfernoCannon', 'JudgementMercerHagel'), ('AmericaVehicleComanche', 'JudgementMercerHornisse'), ('AmericaJetRaptor', 'JudgementMercerRaptor'),
         ('ChinaJetMIG', 'JudgementMercerAbfangjaeger'), ('AmericaJetAurora', 'JudgementMercerBomber'), ('GLATankScorpion', 'JudgementMercerSuperMech'))


def big(p):
    b = open(p, 'rb').read()
    o, aus = 16, {}
    for _ in range(struct.unpack('>I', b[8:12])[0]):
        a, l = struct.unpack('>II', b[o:o + 8])
        e = b.index(b'\0', o + 8)
        aus[b[o + 8:e].decode('latin1').lower()] = b[a:a + l]
        o = e + 1
    return aus


def sammle(*pakete):
    """Alle Definitionen: (Art, Name) -> Text; spaetere Pakete ueberschreiben."""
    aus = {}
    for p in pakete:
        for name, b in p.items():
            if name.endswith('.ini'):
                t = re.sub(r'[;][^\n]*|//[^\n]*', '', b.decode('latin1').replace('\r', ''))
                for m in re.finditer(r'^(Object|Weapon|Armor|Locomotor)[ \t]+(\S+)[^\n]*\n.*?^End\b', t, re.S | re.M):
                    aus[m.group(1), m.group(2).lower()] = m.group(0)
    return aus


def feld(t, name, sonst=None):
    m = re.search(rf'^\s*{name}\s*=\s*([^\n]*)', t, re.M | re.I)
    return m.group(1).strip() if m else sonst


def zahl(t, name, sonst=0.0):
    w = feld(t, name)
    z = [float(q) for q in re.findall(r'-?\d+\.?\d*', w or '')]
    return sum(z) / len(z) if z else sonst


class Daten:
    def __init__(self, unsere, original):
        self.d = sammle(big(original), big(unsere))

    def faktor(self, panzerung, art):
        t = self.d.get(('Armor', panzerung.lower()))
        if not t:
            return 1.0
        w = dict((a.upper(), float(p) / 100) for a, p in re.findall(r'Armor\s*=\s*(\w+)\s+([\d.]+)%', t))
        return w.get(art.upper(), w.get('DEFAULT', 1.0))

    def waffe(self, name):
        t = self.d[('Weapon', name.lower())]
        schuss, salve, laden = zahl(t, 'DelayBetweenShots'), int(zahl(t, 'ClipSize')), zahl(t, 'ClipReloadTime')
        zeit = (schuss * (salve - 1) + laden) / salve if salve else schuss
        ja = lambda n, s: (feld(t, n, s) or s).lower().startswith('y')          # noqa: E731
        return dict(name=name, schaden=zahl(t, 'PrimaryDamage'), art=feld(t, 'DamageType', 'EXPLOSION'), zeit=max(zeit, 33) / 1000, weit=zahl(t, 'AttackRange'), radius=zahl(t, 'PrimaryDamageRadius'),
                    boden=ja('AntiGround', 'Yes'), luft=ja('AntiAirborneVehicle', 'No'), salve=salve, laden=laden)

    def einheit(self, name):
        t = self.d[('Object', name.lower())]
        waffen, ruestung = [], None
        for art, was in (('WeaponSet', r'Weapon\s*=\s*(\w+)\s+(\S+)'), ('ArmorSet', r'Armor\s*=\s*(\S+)')):
            m = re.search(rf'^\s*{art}\b.*?^\s*End', t, re.S | re.M)
            if m and art == 'WeaponSet':
                waffen = [self.waffe(w) for _, w in re.findall(was, m.group(0)) if w.lower() != 'none' and ('Weapon', w.lower()) in self.d]
            elif m:
                ruestung = re.search(was, m.group(0)).group(1)
        lok = feld(t, 'Locomotor', 'SET_NORMAL none').split()
        schild = zahl(t, 'ShieldPercent') / 100 if re.search('ShieldPercent', t) else 0
        leben = zahl(t, 'MaxHealth')
        aus = dict(name=name, preis=zahl(t, 'BuildCost') + (100 if schild else 0), zeit=zahl(t, 'BuildTime'), leben=leben * (1 + schild), ruestung=ruestung or '-', waffen=waffen,
                   tempo=zahl(self.d.get(('Locomotor', lok[1].lower()), ''), 'Speed') if len(lok) > 1 else 0)
        for z, p in ZIELE.items():
            passend = [w['schaden'] * self.faktor(p, w['art']) / w['zeit'] for w in waffen if (w['luft'] if z == 'Flug' else w['boden'])]
            aus[z] = max(passend, default=0.0)
        aus['weit'] = max((w['weit'] for w in waffen), default=0)
        # Leben gegen die Kanone des Battlemasters gerechnet
        f = self.faktor(aus['ruestung'], 'ARMOR_PIERCING') or 1
        aus['zaeh'] = aus['leben'] / f
        aus['wert'] = aus['Panzer'] * aus['zaeh'] / max(aus['preis'], 1) ** 2
        return aus


def zeile(e, bezug):
    n = e['name'].replace('JudgementMercer', 'M:').replace('America', 'A:').replace('China', 'C:').replace('GLA', 'G:')
    return f"{n:28}{e['preis']:7.0f}{e['zeit']:5.0f}{e['leben']:7.0f}{e['zaeh']:7.0f}{e['tempo']:6.0f}{e['weit']:6.0f}{e['Fuss']:8.1f}{e['Panzer']:8.1f}{e['Haus']:8.1f}{e['Flug']:8.1f}{e['wert'] / bezug:8.2f}"


if __name__ == '__main__':
    D = Daten(sys.argv[1], sys.argv[2])
    bezug = D.einheit('ChinaTankBattleMaster')['wert']
    print(f"{'Einheit':28}{'Preis':>7}{'Bau':>5}{'Leben':>7}{'zaeh':>7}{'Tempo':>6}{'weit':>6}{'Fuss/s':>8}{'Panz/s':>8}{'Haus/s':>8}{'Flug/s':>8}{'Duell':>8}")
    for n in sys.argv[3:] or [n for p in PAARE for n in p]:
        try:
            print(zeile(D.einheit(n), bezug))
        except KeyError as f:
            print(n, 'fehlt:', f)
