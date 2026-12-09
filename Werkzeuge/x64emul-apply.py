"""A5 local test patch (never check in): wwmath.h takes the x64 (non-asm) branches in 32 bit,
but Inv_Sqrt_Legacy is a float copy of the x87 steps and Float_To_Long rounds like fistp.
    python x64emul-apply.py            (run in C:/Users/leonh/ZH-Engine)
Variants via argument: 'emul' (default), 'nursqrt' (only Inv_Sqrt_Legacy -> 1/sqrt, rest x87),
'nurlong' (only Float_To_Long -> (long)f truncation, rest x87)."""
import sys

PATH = 'Core/Libraries/Source/WWVegas/WWMath/wwmath.h'
variant = sys.argv[1] if len(sys.argv) > 1 else 'emul'
raw = open(PATH, 'rb').read().decode('utf-8')
assert '\r\n' in raw
t = raw.replace('\r\n', '\n')

ASM = '#elif defined(_MSC_VER) && defined(_M_IX86)\n'
OFF = '#elif 0 // ZH_TEST_X64EMUL: wie x64, ohne x87-Assembler\n'


def patch_func(sig, asm_off, repl=None):
    """sig: unique text of the function head. asm_off: switch its _M_IX86 branch off.
    repl: (old, new) inside the function's #else branch."""
    global t
    s = t.index(sig)
    e = t.index('\n}\n', s)
    f = t[s:e]
    if asm_off:
        assert f.count(ASM) == 1, sig
        f = f.replace(ASM, OFF)
    if repl:
        old, new = repl
        assert f.count(old) == 1, (sig, old)
        f = f.replace(old, new)
    t = t[:s] + f + t[e:]


EMUL = '''{
		// ZH_TEST_X64EMUL: the x87 steps above in float (bit equal for 1e-30..1e30 at 24 bit precision)
		const unsigned int ab = std::bit_cast<unsigned int>(a);
		const float r = std::bit_cast<float>((0xBE6EB508u - ab) >> 1);
		const float y0 = std::bit_cast<float>(ab - 0x800000u);
		float y = (r * r) * y0;
		float x = r;
		float k = 1.5f - y;
		y = (y * k) * k;
		x = x * k;
		k = 1.5f - y;
		y = (y * k) * k;
		x = x * k;
		k = 1.5f - y;
		return x * k;
	}'''

if variant == 'emul':
    patch_func('WWINLINE float WWMath::Inv_Sqrt_Legacy(float a)', True,
               ('return 1.0f / (float)sqrt((double)a);', EMUL))
    patch_func('WWINLINE float WWMath::Cosf_Legacy(float val)', True)
    patch_func('WWINLINE float WWMath::Sinf_Legacy(float val)', True)
    patch_func('WWINLINE float WWMath::Fabsf_Legacy(float val)', True)
    patch_func('WWINLINE long WWMath::Float_To_Long(float f)', True,
               ('return (long)f;', 'return lrintf(f); // ZH_TEST_X64EMUL: rounds like fistp'))
    patch_func('WWINLINE long WWMath::Float_To_Long(double f)', True,
               ('return (long)f;', 'return lrint(f); // ZH_TEST_X64EMUL: rounds like fistp'))
elif variant == 'nursqrt':
    patch_func('WWINLINE float WWMath::Inv_Sqrt_Legacy(float a)', True)
elif variant == 'nurlong':
    patch_func('WWINLINE long WWMath::Float_To_Long(float f)', True)
    patch_func('WWINLINE long WWMath::Float_To_Long(double f)', True)
else:
    sys.exit('unknown variant ' + variant)

open(PATH, 'wb').write(t.replace('\n', '\r\n').encode('utf-8'))
print('patched', PATH, variant)
