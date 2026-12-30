r"""Zwei bis acht Spiele spielen auf diesem PC ueber ein Relay gegeneinander (Testfassung aus netztest-apply.py).
   python netztest.py <exe> <Spielordner> <Mod-Ordner> <relay.secret> <ip:port|lokal[:Verlust]|lan|online|ws://...> <Logikbilder> [--spieler n] [--alt] [--direkt] [--rueck] [--heim] [--aus <ordner>]
Die Spiele laufen stumm auf einem eigenen, unsichtbaren Desktop und nehmen dem Nutzer nicht den Vordergrund.
lokal:3 = eigenes Relay auf diesem PC, das 3 % der Pakete wegwirft; lokal:raum20 = 20 %, aber nur im Spielraum;
lokal:warte80 = jedes Paket braucht 80 bis 120 ms und kann andere ueberholen, dazu 2 % Verlust;
lokal:typ11 = nur das erste Paket mit dieser Raum-Nachricht (LANMessage::messageType: 3 Beitritt, 4 Zusage, 11 Spielstart, 15 Nachfrage). --direkt = Beitritt mit -joinLAN statt ueber die Lobby.
online = ueber den Online-Knopf und die Online-Lobby, mit ws://127.0.0.1:8787/v1/lobby an einem Lobby-Server auf diesem PC (Launcher-Ordner lobby/).
lokal:leitung1000 = jeder Spieler kann nur 1000 KB/s hochladen (20 ms Weg, Router puffert 200 ms, danach Verlust); lokal:doppelt30 = 30 % der Pakete kommen zweimal;
lokal:aus10 = 15 s nach Beginn der Partie ist das Relay 10 s weg und hat danach alle Spieler vergessen.
--toete 2:300 = Spieler 2 stuerzt nach Bild 300 ab, --toete 2:laden = waehrend er die Karte laedt (nur lokal); die anderen muessen zu Ende spielen.
--weg "2:300:20;0:600:0" = Spieler 2 hat ab Bild 300 fuer 20 s keine Verbindung, Spieler 0 ab Bild 600 fuer immer (0). Geht auch im lokalen Netz. Dazu --knopf "1=AI:3,Idle:2;3=Wait:1" =
Spieler 1 drueckt beim ersten Ausfall nach 3 s „KI uebernimmt“, beim zweiten nach 2 s „Ohne ihn weiter“. Beides braucht eine exe mit ausfall-apply.py; ausfall<n>.txt im Ausgabeordner zeigt das Fenster jedes Spielers.
--karte <Ordner> = der Gastgeber spielt diese eigene Karte, die Mitspieler haben sie nicht und bekommen sie geschickt.
--karte "twilight flame" = mitgelieferte Karte (8 Plaetze).
--rueck = der Mitspieler verlaesst den Raum einmal und tritt noch einmal bei. --heim = nach der Partie zurueck in die Lobby und eine zweite spielen. Verteilbare Fassungen brauchen game.secret neben relay.secret."""
import shutil, argparse, ctypes as C, ctypes.wintypes as W, hashlib, hmac, os, random, re, subprocess, sys, tempfile, threading, time
from karte import karte
A = argparse.ArgumentParser(); [A.add_argument(x) for x in 'exe spiel mod secret relay'.split()]; A.add_argument('bilder', type=int)
A.add_argument('--spieler', type=int, default=2); A.add_argument('--alt', action='store_true'); A.add_argument('--direkt', action='store_true'); A.add_argument('--rueck', action='store_true'); A.add_argument('--heim', action='store_true'); A.add_argument('--foto', type=int, default=0, help='alle n Sekunden ein Bild jedes Fensters'); A.add_argument('--toete', default=''); A.add_argument('--weg', default=''); A.add_argument('--knopf', default=''); A.add_argument('--karte', default=''); A.add_argument('--zeit', type=int, default=0); A.add_argument('--aus', default=tempfile.mkdtemp())
a = A.parse_args(); os.makedirs(a.aus, exist_ok=True); key = bytes.fromhex(open(a.secret).read().strip())
ziel = a.relay; online = ziel.startswith(('online', 'ws')); spielkey = os.path.join(os.path.dirname(a.secret), 'game.secret')
if a.relay.startswith('lokal'):
    import asyncio, relay
    m = re.fullmatch(r'lokal:?(raum|typ|warte|leitung|doppelt|aus)?([\d.]*)', a.relay); art, wert = m[1], float(m[2] or 0); ziel = '127.0.0.1:8098'; weg_typ = []
    def nachricht(d):  # Transport.cpp verschluesselt wortweise; vor der LANMessage stehen 6 Byte Kopf
        b = d[5:5 + 12]; klar = b''.join(((int.from_bytes(b[i:i + 4], 'big')) ^ (0xFADE + 0x321 * (i // 4))).to_bytes(4, 'little') for i in range(0, 12, 4)) if len(b) == 12 else b''
        return int.from_bytes(klar[6:10], 'little') if klar else -1
    def faellt_weg(self, d, addr):
        s = self.clients.get(addr); raum = s is not None and s.room[-1] == 8086 & 0xff
        if art == 'typ':
            if raum and not weg_typ and nachricht(d) == wert: weg_typ.append(1); print('  weggeworfen: Raum-Nachricht', int(wert), flush=True); return True
            return False
        if art in ('leitung', 'doppelt', 'aus'): return False
        return (raum or art != 'raum') and random.random() < (2 if art == 'warte' else wert) / 100
    frei, partie, sperre = {}, {}, [0]  # Leitung: bis wann sie belegt ist; Platz -> Beginn des Ladens
    class R(relay.Relay):
        def datagram_received(self, d, addr):
            jetzt = time.monotonic()
            if d[3:4] == b'\x01' and d[-1] == 8088 & 0xff: partie.setdefault(d[16], jetzt)
            if art == 'aus' and partie and not sperre[0] and all(os.path.exists(l) for l in logs): sperre[0] = jetzt + 15
            if art == 'aus' and sperre[0] and sperre[0] < jetzt < sperre[0] + wert:
                self.rooms.clear(); self.clients.clear(); self.weg = getattr(self, 'weg', 0) + 1; return
            if art == 'leitung':
                ab = max(jetzt, frei.get(addr, 0))
                if ab - jetzt > .2: self.weg = getattr(self, 'weg', 0) + 1; return
                frei[addr] = ab + (len(d) + 28) / (wert * 1024)
                asyncio.get_running_loop().call_at(asyncio.get_running_loop().time() + frei[addr] - jetzt + .02, super().datagram_received, d, addr); return
            if art == 'doppelt' and random.random() < wert / 100: asyncio.get_running_loop().call_later(random.uniform(0, .05), super().datagram_received, d, addr)
            if d[3:4] == b'\x03' and faellt_weg(self, d, addr): self.weg = getattr(self, 'weg', 0) + 1; return
            if art == 'warte': asyncio.get_running_loop().call_later(wert / 1000 * random.uniform(1, 1.5), super().datagram_received, d, addr); return
            super().datagram_received(d, addr)
    async def lauf():
        global server
        _, server = await asyncio.get_running_loop().create_datagram_endpoint(lambda: R(key), local_addr=('127.0.0.1', 8098)); await server.sweep()
    threading.Thread(target=lambda: asyncio.SelectorEventLoop().run_until_complete(lauf()), daemon=True).start(); time.sleep(1)
u = C.WinDLL('user32', use_last_error=True); k = C.WinDLL('kernel32', use_last_error=True)
u.CreateDesktopW.restype = W.HANDLE; u.CreateDesktopW.argtypes = [W.LPCWSTR, W.LPCWSTR, C.c_void_p, W.DWORD, W.DWORD, C.c_void_p]
class SI(C.Structure): _fields_ = [('cb', W.DWORD), ('r', W.LPWSTR), ('desk', W.LPWSTR), ('title', W.LPWSTR)] + [(n, W.DWORD) for n in 'x y xs ys xc yc fill flags'.split()] + [('show', W.WORD), ('cb2', W.WORD), ('r2', C.c_void_p), ('i', W.HANDLE), ('o', W.HANDLE), ('e', W.HANDLE)]
class PI(C.Structure): _fields_ = [('p', W.HANDLE), ('t', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]
k.CreateProcessW.argtypes = [W.LPCWSTR, W.LPWSTR, C.c_void_p, C.c_void_p, W.BOOL, W.DWORD, C.c_void_p, W.LPCWSTR, C.POINTER(SI), C.POINTER(PI)]
k.WaitForSingleObject.argtypes = [W.HANDLE, W.DWORD]; k.TerminateProcess.argtypes = [W.HANDLE, W.UINT]
# Die Spiele schreiben in die Einstellungen und das letzte Replay des Nutzers: vorher merken, nachher wiederherstellen.
import ctypes.wintypes, glob
_b = C.create_unicode_buffer(260); C.windll.shell32.SHGetFolderPathW(None, 5, None, 0, _b); DOK = os.path.join(_b.value, 'Command and Conquer Generals Zero Hour Data')
dateien = lambda: [f for m in ('Network*.ini', 'Options_Instance*.ini', 'Replays/00000000*.rep') for f in glob.glob(DOK + '/' + m)]  # nur was der Test selbst anfasst
vorher = {f: (open(f, 'rb').read(), os.stat(f)) for f in dateien()}
def aufraeumen():
    for f in dateien():
        if f not in vorher and '_Instance' in f: os.remove(f)
    for f, (inhalt, st) in vorher.items():
        if not os.path.exists(f) or open(f, 'rb').read() != inhalt: open(f, 'wb').write(inhalt); os.utime(f, ns=(st.st_atime_ns, st.st_mtime_ns))
desk = u.CreateDesktopW('zhnetztest', None, None, 0, 0x10000000, None); assert desk, C.get_last_error()
def fotos(n):
    import struct
    g = C.WinDLL('gdi32'); u.SetThreadDesktop.argtypes = [W.HANDLE]; u.SetThreadDesktop(desk)
    for f in (g.CreateCompatibleDC, g.CreateCompatibleBitmap, g.SelectObject, u.GetDC): f.restype = W.HANDLE
    g.CreateCompatibleDC.argtypes = [W.HANDLE]; g.CreateCompatibleBitmap.argtypes = [W.HANDLE, C.c_int, C.c_int]; g.SelectObject.argtypes = [W.HANDLE, W.HANDLE]
    g.GetDIBits.argtypes = [W.HANDLE, W.HANDLE, W.UINT, W.UINT, C.c_void_p, C.c_void_p, W.UINT]; g.DeleteObject.argtypes = g.DeleteDC.argtypes = [W.HANDLE]
    u.PrintWindow.argtypes = [W.HWND, W.HANDLE, W.UINT]; u.GetDC.argtypes = [W.HWND]; u.ReleaseDC.argtypes = [W.HWND, W.HANDLE]
    CB = C.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM); u.EnumDesktopWindows.argtypes = [W.HANDLE, CB, W.LPARAM]
    def je(h, _):
        if not u.IsWindowVisible(h): return True
        t, c, pid, rc = C.create_unicode_buffer(200), C.create_unicode_buffer(100), W.DWORD(), W.RECT()
        u.GetWindowTextW(h, t, 200); u.GetClassNameW(h, c, 100); u.GetWindowThreadProcessId(h, C.byref(pid)); u.GetClientRect(h, C.byref(rc)); b, hh = rc.right, rc.bottom
        nr = [p.pid for p in P].index(pid.value) if pid.value in [p.pid for p in P] else -1
        if nr >= 0 and b > 99: print(f'  Foto {n}: Spieler {nr} Fenster "{t.value}" ({c.value}) {b}x{hh}', flush=True)
        if b < 100 or hh < 100: return True
        dc = u.GetDC(h); m = g.CreateCompatibleDC(dc); bm = g.CreateCompatibleBitmap(dc, b, hh); g.SelectObject(m, bm); u.PrintWindow(h, m, 3)
        kopf = struct.pack('<IiiHHIIiiII', 40, b, -hh, 1, 32, 0, b * hh * 4, 0, 0, 0, 0); bi = C.create_string_buffer(kopf, 64); px = C.create_string_buffer(b * hh * 4)
        g.GetDIBits(m, bm, 0, hh, px, bi, 0); g.DeleteDC(m); g.DeleteObject(bm); u.ReleaseDC(h, dc)
        import zlib
        q = bytearray(px.raw); r = bytearray(b * hh * 3); r[0::3], r[1::3], r[2::3] = q[2::4], q[1::4], q[0::4]
        ch = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
        roh = b''.join(b'\0' + r[y * b * 3:(y + 1) * b * 3] for y in range(hh))
        open(os.path.join(a.aus, f'foto{n}-spieler{nr}-{h}.png'), 'wb').write(b'\x89PNG\r\n\x1a\n' + ch(b'IHDR', struct.pack('>IIBBBBB', b, hh, 8, 2, 0, 0, 0)) + ch(b'IDAT', zlib.compress(roh, 3)) + ch(b'IEND', b''))
        return True
    u.EnumDesktopWindows(desk, CB(je), 0)
room, P, logs = os.urandom(8), [], []
wegdatei = lambda i: os.path.abspath(os.path.join(a.aus, f'weg{i}'))
ausfaelle = [[int(x) for x in w.split(':')] + [0] for w in a.weg.split(';') if w]  # Spieler, Bild, Sekunden, Beginn
knopf = {int(x.split('=')[0]): x.split('=')[1] for x in a.knopf.split(';') if x}
fuerimmer = {w[0] for w in ausfaelle if w[2] == 0}
def bild(i): return max([0] + [int(x) for x in re.findall(r'Bild (\d+) CRC', open(logs[i]).read())]) if os.path.exists(logs[i]) else 0
os.environ.update(ZH_NETZTEST_BILDER=str(a.bilder), ZH_NETZTEST_SPIELER=str(a.spieler)); [os.environ.pop(x, None) for x in ('ZH_NETZTEST_ALT', 'ZH_NETZTEST_DIREKT', 'ZH_NETZTEST_ONLINE', 'ZH_NETZTEST_RUECK', 'ZH_NETZTEST_HEIM')]
if online: os.environ['ZH_NETZTEST_ONLINE'] = '1'
if a.rueck: os.environ['ZH_NETZTEST_RUECK'] = '1'
if a.heim: os.environ['ZH_NETZTEST_HEIM'] = '1'
if a.direkt: os.environ['ZH_NETZTEST_DIREKT'] = '1'
if a.alt: os.environ['ZH_NETZTEST_ALT'] = '1'
try:
    for i in range(a.spieler):
        log = os.path.abspath(os.path.join(a.aus, f'spieler{i}.txt')); logs.append(log)
        if os.path.exists(log): os.remove(log)
        os.environ.update(ZH_NETZTEST='join' if i else 'host', ZH_NETZTEST_LOG=log)
        os.environ.pop('ZH_NETZTEST_IP', None); os.environ.pop('ZH_AUSFALL_KNOPF', None)
        os.environ.update(ZH_AUSFALL_DATEI=wegdatei(i), ZH_AUSFALL_PROTOKOLL=os.path.abspath(os.path.join(a.aus, f'ausfall{i}.txt')))
        if os.path.exists(wegdatei(i)): os.remove(wegdatei(i))
        if i in knopf: os.environ['ZH_AUSFALL_KNOPF'] = knopf[i]
        if ziel == 'lan': os.environ['ZH_NETZTEST_IP'] = f'127.0.0.{i + 1}'
        if a.karte:
            dok = os.path.abspath(os.path.join(a.aus, f'dok{i}')); shutil.rmtree(dok, ignore_errors=True); os.makedirs(dok + '/Maps'); os.environ['ZH_NETZTEST_DOK'] = dok + os.sep
            if i == 0:
                n = os.path.basename(os.path.normpath(a.karte)); weg = f'maps\\{n}\\{n}.map'  # mitgelieferte Karte: nur der Name
                if os.path.isdir(a.karte): shutil.copytree(a.karte, f'{dok}/Maps/{n}', copy_function=shutil.copyfile); weg = f'{dok}\\Maps\\{n}\\{n}.map'.lower()
                karte_ini = 'Map = ' + ''.join(c if c.isalnum() else f'_{ord(c):02X}' for c in weg) + '\n'
            # laengste Namen (12 Zeichen) aus Umlauten: die Raum-Nachricht wird damit so voll wie moeglich
            name = f'Äöüßäöüßäöü{i}'.encode('utf-16-le'); open(dok + '/Network.ini', 'w').write((karte_ini if i == 0 else '') + 'UserName = ' + ''.join(chr(c) if chr(c).isalnum() and c < 128 else f'_{c:02X}' for c in name) + '\n')
        cmd = f'"{a.exe}" -setCwd "{a.spiel}" -mod "{a.mod}" -win -xres 800 -yres 600 -mute -quickstart -fps 60'
        if ziel.startswith('ws'): cmd += f' -lobby {ziel}'
        if ziel != 'lan' and not online: cmd += f' -relay {ziel} {karte(key, room, i, 1).hex()}'
        if a.direkt and i: cmd += ' -joinLAN ' + ('127.0.0.1' if ziel == 'lan' else '100.64.77.1')
        if os.path.exists(spielkey):  # der Ausweis, den sonst der Launcher ausstellt
            jetzt = str(int(time.time())); os.environ['JUDGEMENT_TICKET'] = jetzt + '.' + hmac.new(bytes.fromhex(open(spielkey).read().strip()), f'{jetzt}\n{os.getpid()}'.encode(), hashlib.sha256).hexdigest()
        si, pi = SI(), PI(); si.cb = C.sizeof(SI); si.desk = 'zhnetztest'
        assert k.CreateProcessW(None, C.create_unicode_buffer(cmd), None, None, False, 0x4000, None, os.path.dirname(a.exe), C.byref(si), C.byref(pi)), C.get_last_error()
        P.append(pi); time.sleep(3)
    t0, ende, foto = time.time(), time.time() + (a.zeit or 150 + a.bilder / 20), 0
    opfer, wann = (a.toete.split(':') + [''])[:2] if a.toete else (-1, ''); opfer = int(opfer); tot = False
    while time.time() < ende and not all(i == opfer or i in fuerimmer or os.path.exists(l) and open(l).read().count('ENDE') > a.heim for i, l in enumerate(logs)):
        if any(k.WaitForSingleObject(p.p, 0) == 0 for i, p in enumerate(P) if not (tot and i == opfer)): print('Ein Spiel hat sich beendet'); break
        if a.toete and not tot:
            if wann == 'laden': tot = opfer in partie and time.monotonic() > partie[opfer] + 1
            else: tot = os.path.exists(logs[opfer]) and max([0] + [int(x) for x in re.findall(r'Bild (\d+) CRC', open(logs[opfer]).read())]) >= int(wann)
            if tot: k.TerminateProcess(P[opfer].p, 1); print('  Spieler', opfer, 'abgestuerzt', flush=True)
        for w in ausfaelle:
            if not w[3] and bild(w[0]) >= w[1]: w[3] = time.time(); open(wegdatei(w[0]), 'w').close(); print(f'  {time.time() - t0:.0f} s: Spieler {w[0]} ohne Verbindung', flush=True)
            elif w[3] > 1 and w[2] and time.time() - w[3] >= w[2]: w[3] = 1; os.remove(wegdatei(w[0])); print(f'  {time.time() - t0:.0f} s: Spieler {w[0]} wieder verbunden', flush=True)
        time.sleep(1)
        if a.foto and time.time() - t0 > (foto + 1) * a.foto: foto += 1; th = threading.Thread(target=fotos, args=(foto,)); th.start(); th.join()
finally:
    for p in P: k.TerminateProcess(p.p, 1); k.WaitForSingleObject(p.p, 10000)
    aufraeumen()
if a.toete: assert tot, 'Absturz kam nicht zustande'
logs = [l for i, l in enumerate(logs) if i != opfer and i not in fuerimmer]
T = [open(l).read() if os.path.exists(l) else '' for l in logs]
crc = [{(r, b): c for r, runde in enumerate(t.split('Spiel begonnen')) for b, c in re.findall(r'Bild (\d+) CRC (\w+)', runde)} for t in T]
gem = set.intersection(*[set(c) for c in crc]); gleich = sum(len({c[b] for c in crc}) == 1 for b in gem)
for i, t in enumerate(T): print(f'Spieler {i}:', (t.strip().splitlines() or ['kein Spiel zustande gekommen'])[-1])
print(f'Spielstand-Pruefsummen gleich: {gleich} von {len(gem)}', f'| Relay: {server.packets} Pakete, {server.bytes // 1024} KiB, absichtlich verworfen {getattr(server, "weg", 0)}' if a.relay.startswith('lokal') else '')
gut = gem and gleich == len(gem) and all(t.count('ENDE') > a.heim and 'Mismatch 0' in t.splitlines()[-1] for t in T); print('OK' if gut else 'FEHLER'); sys.exit(not gut)
