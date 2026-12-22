"""Testet das Relay ueber das Internet: relay-test.py <ip> <relay.secret> [Sekunden]
8 Spieler schicken je 30 Pakete/s an alle, daneben Pakete, die abgelehnt werden muessen."""
import os, socket, struct, sys, threading, time
from karte import karte
HOST = (sys.argv[1], int(os.environ.get("RELAY_PORT", "8090")))
KEY = bytes.fromhex(open(sys.argv[2]).read().strip())
SEC = float(sys.argv[3]) if len(sys.argv) > 3 else 20
M = b"JR1"

def parts(d):
    """Nutzdaten aus DATA oder BUND"""
    if d[3] == 3: return [d[5:]]
    out, i = [], 4
    while d[3] == 5 and i < len(d):
        n = struct.unpack(">H", d[i + 1:i + 3])[0]; out.append(d[i + 3:i + 3 + n]); i += 3 + n
    return out

def join(room, slot, stunden=12, key=KEY, kanal=0):
    return M + b"\x01" + karte(key, room, slot, stunden) + bytes((kanal,))

def sock():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 1 << 20)
    s.bind(("0.0.0.0", 0)); s.settimeout(1.0); return s

def ask(s, p):
    s.sendto(p, HOST)
    try: return s.recvfrom(2048)[0]
    except TimeoutError: return None

fail = []
def check(name, ok):
    print(("ok     " if ok else "FEHLER ") + name)
    if not ok: fail.append(name)

def negative():
    r, r2 = os.urandom(8), os.urandom(8)
    a, b, c, x = sock(), sock(), sock(), sock()
    check("Beitritt klappt", ask(a, join(r, 0)) == M + bytes((2, 0, 1)))
    check("zweiter Spieler sieht beide", ask(b, join(r, 1)) == M + bytes((2, 1, 3)))
    check("anderer Raum getrennt", ask(c, join(r2, 1)) == M + bytes((2, 1, 2)))
    check("falscher Schluessel ohne Antwort", ask(x, join(r, 2, key=b"x" * 32)) is None)
    check("abgelaufene Karte ohne Antwort", ask(x, join(r, 2, -0.01)) is None)
    check("Karte ueber 24 h ohne Antwort", ask(x, join(r, 2, 25)) is None)
    f = bytearray(join(r, 2)); f[16] = 3
    check("Karte mit geaendertem Platz ohne Antwort", ask(x, bytes(f)) is None)
    check("zweiter Kanal ist ein eigener Raum", ask(sock(), join(r, 0, kanal=1)) == M + bytes((2, 0, 1)))
    check("Platz 8 ohne Antwort", ask(x, join(r, 8)) is None)
    check("Muell ohne Antwort", ask(x, b"\x00" * 40) is None)
    x.sendto(M + b"\x03\xfffremd", HOST)
    a.sendto(M + b"\x03\x01hallo", HOST)
    check("gezielt an Platz 1", b.recvfrom(2048)[0] == M + b"\x03\x00hallo")
    try: got = b.recvfrom(2048)[0]
    except TimeoutError: got = None
    check("Fremder kommt nicht durch", got is None)
    try: got = c.recvfrom(2048)[0]
    except TimeoutError: got = None
    check("nichts im anderen Raum", got is None)
    big = os.urandom(1200 - 5)
    a.sendto(M + b"\x03\xff" + big, HOST)
    try: got = b.recvfrom(2048)[0]
    except TimeoutError: got = None
    check("grosses Paket (1200, Spiel hoechstens 1105) heil", got == M + b"\x03\x00" + big)
    n = sock(); time.sleep(1.1)
    check("neue Adresse uebernimmt Platz 1", ask(n, join(r, 1)) == M + bytes((2, 1, 3)))
    a.sendto(M + b"\x03\x01neu", HOST)
    check("Daten gehen an neue Adresse", n.recvfrom(2048)[0] == M + b"\x03\x00neu")

def load():
    room = os.urandom(8); S = [sock() for _ in range(8)]
    for i, s in enumerate(S):
        if ask(s, join(room, i)) is None: check(f"Last: Beitritt {i}", False); return
    lat, stop = [[] for _ in S], threading.Event()
    def rx(i):
        while not stop.is_set():
            try: d = S[i].recvfrom(2048)[0]
            except TimeoutError: continue
            for b in parts(d): lat[i].append((time.perf_counter() - struct.unpack(">d", b[:8])[0]) * 1000)
    T = [threading.Thread(target=rx, args=(i,)) for i in range(8)]
    [t.start() for t in T]
    sent, t0, pad = 0, time.perf_counter(), b"z" * 140
    for k in range(int(SEC * 30)):
        for s in S: s.sendto(M + b"\x03\xff" + struct.pack(">d", time.perf_counter()) + pad, HOST); sent += 7
        d = t0 + (k + 1) / 30 - time.perf_counter()
        if d > 0: time.sleep(d)
    time.sleep(1); stop.set(); [t.join() for t in T]
    L = sorted(sum(lat, []))
    loss = 100 * (1 - len(L) / sent)
    print(f"Last: {sent} erwartet, {len(L)} da, Verlust {loss:.2f} %, Laufzeit Spieler->Server->Spieler "
          f"Median {L[len(L)//2]:.1f} ms, 99 % {L[int(len(L)*.99)]:.1f} ms, max {L[-1]:.1f} ms, ueber 100 ms: {sum(x > 100 for x in L)}")
    check("Verlust unter 1 %", loss < 1)

A = [threading.Thread(target=f) for f in (negative, load)]
[t.start() for t in A]; [t.join() for t in A]
print("ALLES OK" if not fail else f"{len(fail)} FEHLER"); sys.exit(bool(fail))
