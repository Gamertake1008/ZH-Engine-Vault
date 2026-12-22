#!/usr/bin/env python3
"""Judgement-Relay: reicht UDP-Pakete zwischen den Spielern eines Raums weiter.

Alle Zahlen big-endian. Jedes Paket beginnt mit b"JR1" + Typ (1 Byte).
  1 JOIN  Spieler->Server: Karte, Kanal u8
          Karte = Ablauf u32, Raum 8 Byte, Platz u8 (0-7), MAC 16 Byte
          MAC = HMAC-SHA256(Geheimnis, b"JR1" + 1 + Ablauf + Raum + Platz)[:16]
          Die Karte stellt nur aus, wer das Geheimnis kennt (karte.py, spaeter die Lobby), hoechstens
          24 h gueltig. Jeder Kanal ist ein eigener Raum: das Spiel hat einen fuer die Lobby und einen
          fuer die Partie, weil es dafuer zwei Anschluesse oeffnet.
  2 OK    Server->Spieler: Platz u8, Bitmaske der belegten Plaetze u8
  3 DATA  Spieler->Server: Zielplatz u8 (255 = alle anderen), Nutzdaten
          Server->Spieler: Absenderplatz u8, Nutzdaten
  5 BUND  Server->Spieler: mehrere DATA in einem Paket, je Absenderplatz u8, Laenge u16, Nutzdaten
          (alles, was innerhalb von 3 ms fuer denselben Spieler ankommt; spart Pakete, Reihenfolge bleibt)
  4 PING  beide Richtungen: 8 Byte, kommen unveraendert zurueck
JOIN alle 5 s wiederholen: haelt Platz und Router-Freigabe offen.
Unbekannte, falsche oder fremde Pakete werden ohne Antwort verworfen.
"""
import asyncio, hashlib, hmac, os, socket, struct, sys, time

MAGIC = b"JR1"
JOIN, OK, DATA, PING, BUNDLE = 1, 2, 3, 4, 5
SLOTS, MAX_ROOMS, TIMEOUT, MAX_VALID = 8, 128, 45, 24 * 3600
MAX_PACKET = 1472
BUNDLE_WAIT, BUNDLE_MAX = 0.003, 1400
RATE, BURST = 1024 * 1024, 2048 * 1024   # Byte je Sekunde und Spieler (ausgehend gezaehlt)


class Client:
    __slots__ = ("addr", "room", "slot", "seen", "tokens", "filled", "queue", "size")

    def __init__(self, addr, room, slot, now):
        self.addr, self.room, self.slot = addr, room, slot
        self.seen = self.filled = now
        self.tokens = BURST
        self.queue, self.size = [], 4


class Relay(asyncio.DatagramProtocol):
    def __init__(self, secret):
        self.secret, self.rooms, self.clients, self.pending = secret, {}, {}, []
        self.packets = self.bytes = self.dropped = 0

    def connection_made(self, transport):
        self.transport = transport
        # Grosse Pakete zerlegen statt verwerfen (DSL-Anschluesse mit kleinerer Paketgroesse).
        # 10 = IP_MTU_DISCOVER, 0 = IP_PMTUDISC_DONT (Linux)
        if sys.platform == "linux":
            s = transport.get_extra_info("socket")
            s.setsockopt(socket.IPPROTO_IP, 10, 0)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 4 << 20)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 4 << 20)

    def error_received(self, exc):
        pass

    def datagram_received(self, data, addr):
        if len(data) < 5 or len(data) > MAX_PACKET or data[:3] != MAGIC:
            self.dropped += 1
            return
        kind = data[3]
        if kind == JOIN:
            self.join(data, addr)
            return
        c = self.clients.get(addr)
        if c is None:
            self.dropped += 1
        elif kind == DATA:
            self.data(c, data)
        elif kind == PING and len(data) == 12:
            c.seen = time.monotonic()
            self.transport.sendto(data, addr)
        else:
            self.dropped += 1

    def join(self, data, addr):
        if len(data) != 34:
            self.dropped += 1
            return
        expiry, room, slot = struct.unpack(">I8sB", data[4:17])
        mac = hmac.new(self.secret, data[:17], hashlib.sha256).digest()[:16]
        if slot >= SLOTS or not 0 < expiry - time.time() <= MAX_VALID or not hmac.compare_digest(mac, data[17:33]):
            self.dropped += 1
            return
        room += data[33:]
        now = time.monotonic()
        players = self.rooms.get(room)
        if players is None:
            if len(self.rooms) >= MAX_ROOMS:
                self.dropped += 1
                return
            players = self.rooms[room] = {}
        old = players.get(slot)
        if old is not None and old.addr == addr:
            old.seen = now
        else:
            # Neue Adresse fuer denselben Platz: Spiel neu gestartet oder Router hat gewechselt.
            if old is not None:
                self.remove(old)
            if addr in self.clients:
                self.remove(self.clients[addr])
            c = Client(addr, room, slot, now)
            players = self.rooms.setdefault(room, {})
            players[slot] = self.clients[addr] = c
        mask = sum(1 << s for s in players)
        self.transport.sendto(MAGIC + bytes((OK, slot, mask)), addr)

    def data(self, c, data):
        now = time.monotonic()
        c.seen = now
        players = self.rooms[c.room]
        dest = data[4]
        if dest == 255:
            targets = [p for p in players.values() if p is not c]
        else:
            p = players.get(dest)
            targets = [p] if p is not None and p is not c else []
        if not targets:
            return
        c.tokens = min(BURST, c.tokens + (now - c.filled) * RATE)
        c.filled = now
        cost = len(data) * len(targets)
        if cost > c.tokens:
            self.dropped += 1
            return
        c.tokens -= cost
        body, n = data[5:], len(data) - 5
        for p in targets:
            if p.queue and p.size + 3 + n > BUNDLE_MAX:
                self.flush(p)
            if not p.queue:
                self.pending.append(p)
                if len(self.pending) == 1:
                    asyncio.get_running_loop().call_later(BUNDLE_WAIT, self.flush_all)
            p.queue.append((c.slot, body))
            p.size += 3 + n
        self.packets += len(targets)
        self.bytes += cost

    def flush_all(self):
        pending, self.pending = self.pending, []
        for p in pending:
            self.flush(p)

    def flush(self, p):
        q, p.queue, p.size = p.queue, [], 4
        if len(q) == 1:
            self.transport.sendto(MAGIC + bytes((DATA, q[0][0])) + q[0][1], p.addr)
        elif q:
            self.transport.sendto(MAGIC + bytes((BUNDLE,)) +
                                  b"".join(struct.pack(">BH", s, len(b)) + b for s, b in q), p.addr)

    def remove(self, c):
        self.clients.pop(c.addr, None)
        players = self.rooms.get(c.room)
        if players is not None and players.get(c.slot) is c:
            del players[c.slot]
            if not players:
                del self.rooms[c.room]

    async def sweep(self):
        last, state = time.monotonic(), None
        while True:
            await asyncio.sleep(5)
            now = time.monotonic()
            for c in [c for c in self.clients.values() if now - c.seen > TIMEOUT]:
                self.remove(c)
            new = (len(self.rooms), len(self.clients))
            if new != state or (new[1] and now - last > 300):
                print(f"Raeume {new[0]}, Spieler {new[1]}, weitergeleitet {self.packets} Pakete / "
                      f"{self.bytes // 1024} KiB, verworfen {self.dropped}", flush=True)
                state, last = new, now


async def main():
    path = os.path.join(os.environ.get("CREDENTIALS_DIRECTORY", "."), "relay.secret")
    with open(path) as f:
        secret = bytes.fromhex(f.read().strip())
    if len(secret) < 32:
        sys.exit("Geheimnis zu kurz")
    port = int(os.environ.get("RELAY_PORT", "8090"))
    _, relay = await asyncio.get_running_loop().create_datagram_endpoint(
        lambda: Relay(secret), local_addr=("0.0.0.0", port))
    print(f"Relay laeuft auf UDP {port}", flush=True)
    await relay.sweep()


if __name__ == "__main__":
    asyncio.run(main())
