"""TEST ONLY (Pruefluecke Texture-Mapper, frueher mapper-zwang-test.patch, Kollege B15): Mit ZH_TEST_MAPPER0=<Nummer hex>
bekommt jedes Vertex-Material, dessen Stufe 0 UV-Abbildung hat, diesen Mapper; Argumente mit ZH_TEST_MAPPER0_ARGS
(Zeilen mit | getrennt, Namen wie in mapper.cpp). Nummern: 3 Screen, 8 Rotate, 9 Sine, A Step, B ZigZag, 10 Random,
12 BumpEnv. Ohne die Variable aendert sich nichts. Nie einchecken.   python mapper-zwang-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
P = E + '/Core/Libraries/Source/WWVegas/WW3D2/vertmaterial.cpp'
EDITS = [
('''#include "vertmaterial.h"
''', '''#include <stdlib.h> // ZH-TEST mapper
#include <string.h> // ZH-TEST mapper
#include "vertmaterial.h"
'''),
('''void VertexMaterialClass::Parse_Mapping_Args(const W3dVertexMaterialStruct & vmat,char * mapping0_arg_buffer,char * mapping1_arg_buffer)
{
''', '''void VertexMaterialClass::Parse_Mapping_Args(const W3dVertexMaterialStruct & vmat,char * mapping0_arg_buffer,char * mapping1_arg_buffer)
{
	// ZH-TEST mapper begin: Mapper der Stufe 0 erzwingen
	W3dVertexMaterialStruct zhTestVmat = vmat;
	static char zhTestArgs[512];
	{
		const char *forced = getenv("ZH_TEST_MAPPER0");
		if (forced != nullptr && (vmat.Attributes & W3DVERTMAT_STAGE0_MAPPING_MASK) == W3DVERTMAT_STAGE0_MAPPING_UV)
		{
			zhTestVmat.Attributes = (zhTestVmat.Attributes & ~W3DVERTMAT_STAGE0_MAPPING_MASK)
				| ((strtoul(forced, nullptr, 16) << 16) & W3DVERTMAT_STAGE0_MAPPING_MASK);
			const char *args = getenv("ZH_TEST_MAPPER0_ARGS");
			if (args != nullptr && mapping0_arg_buffer == nullptr)
			{
				strncpy(zhTestArgs, args, sizeof(zhTestArgs) - 1);
				for (char *c = zhTestArgs; *c; ++c) if (*c == '|') *c = '\\n';
				mapping0_arg_buffer = zhTestArgs;
			}
		}
	}
#define vmat zhTestVmat
	// ZH-TEST mapper end
'''),
('''

WW3DErrorType VertexMaterialClass::Save_W3D(ChunkSaveClass & csave)
''', '''

#undef vmat // ZH-TEST mapper
WW3DErrorType VertexMaterialClass::Save_W3D(ChunkSaveClass & csave)
'''),
]
raw = open(P, 'rb').read().decode('utf-8')
crlf = '\r\n' in raw
s = raw.replace('\r\n', '\n')
for old, new in EDITS:
    if sys.argv[2] == 'apply':
        assert s.count(old) == 1, old[:60]
        s = s.replace(old, new)
    else:
        assert s.count(new) == 1, new[:60]
        s = s.replace(new, old)
assert (sys.argv[2] == 'apply') == ('ZH-TEST' in s)
if crlf:
    s = s.replace('\n', '\r\n')
open(P, 'wb').write(s.encode('utf-8'))
print(sys.argv[2], 'ok')
