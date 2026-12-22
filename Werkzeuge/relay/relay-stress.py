"""Stresstest: relay-stress.py <ip> <relay.secret> <Sekunden je Stufe> <Raeume>x<Byte>x<Pakete/s> ...
Je Raum ein Prozess mit 8 Spielern, jedes Paket geht an alle 7 anderen. Zaehlt jedes einzelne Paket."""
import hashlib, hmac, multiprocessing as mp, os, selectors, socket, struct, sys, time
M = b"JR1"

def parts(d):
    """Nutzdaten aus DATA oder BUND"""
    if d[3] == 3: return [d[5:]]
    out, i = [], 4
    while d[3] == 5 and i < len(d):
        n = struct.unpack(">H", d[i + 1:i + 3])[0]; out.append(d[i + 3:i + 3 + n]); i += 3 + n
    return out

def room_proc(host, key, start, sec, size, pps, phase, q):
    room, S, sel = os.urandom(8), [], selectors.DefaultSelector()
    for i in range(8):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 8 << 20)
        s.bind(("0.0.0.0", 0)); s.settimeout(1)
        for _ in range(4):
            b = M + b"\x01" + struct.pack(">I8sB", int(time.time()), room, i)
            s.sendto(b + hmac.new(key, b, hashlib.sha256).digest()[:16], host)
            try: s.recv(2048); break
            except OSError: pass
        s.setblocking(False); sel.register(s, selectors.EVENT_READ); S.append(s)
    pad, got, lat, late, pc = bytes(max(0, size - 13)), 0, [], 0, time.perf_counter
    def drain(until):
        nonlocal got
        while True:
            for k, _ in sel.select(max(0, until - pc())):
                try:
                    while True:
                        d = k.fileobj.recv(2048)
                        for b in parts(d): got += 1; lat.append(pc() - struct.unpack(">d", b[:8])[0])
                except OSError: pass
            if pc() >= until: return
    drain(pc() + max(0, start - time.time()) + phase / pps)
    t0, n = pc(), int(sec * pps)
    for k in range(n):
        for s in S:
            try: s.sendto(M + b"\x03\xff" + struct.pack(">d", pc()) + pad, host)
            except OSError: late += 1
        drain(t0 + (k + 1) / pps)
    drain(pc() + 1.5)
    lat.sort(); L = lat or [9]
    q.put((n * 56, got, L[len(L) // 2], L[int(len(L) * .99)], L[-1], late))

if __name__ == "__main__":
    host, key, sec = (sys.argv[1], 8090), bytes.fromhex(open(sys.argv[2]).read().strip()), float(sys.argv[3])
    for st in sys.argv[4:]:
        rooms, size, pps = map(int, st.split("x"))
        q, start = mp.Queue(), time.time() + 2.5 + rooms * .1
        P = [mp.Process(target=room_proc, args=(host, key, start, sec, size, pps, i / rooms, q)) for i in range(rooms)]
        [p.start() for p in P]; R = [q.get() for _ in P]; [p.join() for p in P]
        want, got = sum(r[0] for r in R), sum(r[1] for r in R)
        print(f"{time.strftime('%H:%M:%S', time.gmtime(start))} {rooms:2} Raeume {size:4} B {pps:3}/s  aus {want/sec:6.0f} Pak/s "
              f"{want*(size+28)*8/sec/1e6:5.1f} Mbit/s  verloren {want-got:6} von {want} ({100*(want-got)/want:.3f} %)  "
              f"Median {1e3*sorted(r[2] for r in R)[rooms//2]:.0f} ms, 99 % {1e3*max(r[3] for r in R):.0f} ms, max {1e3*max(r[4] for r in R):.0f} ms", flush=True)
