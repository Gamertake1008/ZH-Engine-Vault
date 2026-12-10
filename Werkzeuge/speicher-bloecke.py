"""Belegter privater Speicher eines laufenden Prozesses nach Blockgroesse (VirtualQueryEx).
Zeigt, ob der Speicher in wenigen grossen Bloecken (Puffer, Treiber) oder vielen kleinen (Heap) liegt.
  python speicher-bloecke.py <pid>"""
import ctypes, ctypes.wintypes as W, sys, collections
k = ctypes.WinDLL('kernel32', use_last_error=True)
class MBI(ctypes.Structure):
    _fields_ = [('BaseAddress', ctypes.c_void_p), ('AllocationBase', ctypes.c_void_p), ('AllocationProtect', W.DWORD),
                ('RegionSize', ctypes.c_size_t), ('State', W.DWORD), ('Protect', W.DWORD), ('Type', W.DWORD)]
k.VirtualQueryEx.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
h = k.OpenProcess(0x0400 | 0x0010, False, int(sys.argv[1]))
addr = 0; m = MBI(); allocs = collections.defaultdict(int); prot = collections.defaultdict(int); kinds = collections.defaultdict(int)
while addr < 0x100000000 and k.VirtualQueryEx(h, addr, ctypes.byref(m), ctypes.sizeof(m)):
    if m.State == 0x1000:  # MEM_COMMIT
        kinds[{0x20000: 'privat', 0x40000: 'abgebildet', 0x1000000: 'Bild'}.get(m.Type, hex(m.Type))] += m.RegionSize
        if m.Type == 0x20000: allocs[m.AllocationBase or 0] += m.RegionSize; prot[m.AllocationBase or 0] |= m.Protect
    addr = (m.BaseAddress or 0) + m.RegionSize
print('belegt nach Art (MB):', {a: b >> 20 for a, b in kinds.items()})
buckets = collections.Counter(); sizes = collections.Counter()
for base, size in allocs.items():
    b = '<1MB' if size < 1 << 20 else '1-4MB' if size < 4 << 20 else '4-16MB' if size < 16 << 20 else '16-64MB' if size < 64 << 20 else '>=64MB'
    buckets[b] += size; sizes[b] += 1
for b in ['<1MB', '1-4MB', '4-16MB', '16-64MB', '>=64MB']: print(f'{b:8s} {sizes[b]:6d} Bloecke {buckets[b] >> 20:6d} MB')
print('groesste (Schutz: 0x4 RW, 0x404 RW+Write-Combine, 0x204 RW+nocache):', [f'{hex(a)} {s >> 20} MB {hex(prot[a])}' for a, s in sorted(allocs.items(), key=lambda x: -x[1])[:12]])
