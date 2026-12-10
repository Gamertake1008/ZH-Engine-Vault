import sys
# local test patch, never committed: build with RETAIL_COMPATIBLE_XFER_SAVE = 0
p = 'Core/GameEngine/Include/Common/GameDefines.h'
a = '#define RETAIL_COMPATIBLE_XFER_SAVE (1)'; b = '#define RETAIL_COMPATIBLE_XFER_SAVE (0) // TEST'
s = open(p, newline='').read()
x, y = (a, b) if sys.argv[1] == 'apply' else (b, a)
assert s.count(x) == 1; open(p, 'w', newline='').write(s.replace(x, y)); print(sys.argv[1], 'ok')
