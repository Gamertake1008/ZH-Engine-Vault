"""Eintrittskarten fuer das Relay ausstellen: karte.py <relay.secret> [Stunden] -> je Platz eine Zeile (neuer Raum).
Im Spiel: generalszh.exe -relay <ip>:8090 <Karte>"""
import hashlib, hmac, os, struct, sys, time


def karte(key, room, slot, stunden=12):
    b = struct.pack(">I8sB", int(time.time() + stunden * 3600), room, slot)
    return b + hmac.new(key, b"JR1\x01" + b, hashlib.sha256).digest()[:16]


if __name__ == "__main__":
    key, room = bytes.fromhex(open(sys.argv[1]).read().strip()), os.urandom(8)
    for i in range(8):
        print(i, karte(key, room, i, float(sys.argv[2]) if len(sys.argv) > 2 else 12).hex())
