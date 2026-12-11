"""TEST ONLY (Pruefluecke Abziehbilder, frueher decal-zwang-test.patch, Kollege B15): Mit ZH_TEST_DECAL=<textur> bekommt
jedes Render-Objekt beim ersten Zeichnen ein Abziehbild (eigenes DecalSystemClass, senkrecht von oben, so gross wie die
Huellkugel, Alpha-Shader, PRELIT_DIFFUSE); ZH_TEST_DECAL_MAXR begrenzt die halbe Breite. Je Render-Objekt genau einmal,
nicht je Drawable. So zeichnet der Abziehbild-Weg (DecalMeshClass, Tiefenverschiebung 8), den das Spiel selbst nie nimmt.
Ohne die Variable aendert sich nichts. Nie einchecken.   python decal-zwang-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
P = E + '/Core/GameEngineDevice/Source/W3DDevice/GameClient/Drawable/Draw/W3DModelDraw.cpp'
EDITS = [
('''//-------------------------------------------------------------------------------------------------
void W3DModelDraw::doDrawModule(const Matrix3D* transformMtx)
''', '''// ZH-TEST decal begin
#include "WW3D2/decalsys.h"
#include "WW3D2/matpass.h"
#include "WW3D2/assetmgr.h"
#include "WW3D2/shader.h"
#include "WW3D2/vertmaterial.h"
#include "WW3D2/texture.h"
#include <set>
#include <stdlib.h>
static void ZhTestForceDecal(RenderObjClass *robj)
{
	static int s_on = -1;
	static TextureClass *s_tex = nullptr;
	static DecalSystemClass *s_system = nullptr;
	static std::set<RenderObjClass *> s_done;
	if (s_on < 0)
	{
		const char *name = getenv("ZH_TEST_DECAL");
		s_on = name != nullptr ? 1 : 0;
		if (s_on)
		{
			s_tex = WW3DAssetManager::Get_Instance()->Get_Texture(name);
			s_system = new DecalSystemClass();
		}
	}
	if (!s_on || robj == nullptr || s_tex == nullptr)
		return;
	if (s_done.count(robj) != 0)
		return;
	s_done.insert(robj);
	const SphereClass &sphere = robj->Get_Bounding_Sphere();
	const char *maxr = getenv("ZH_TEST_DECAL_MAXR");
	const float rmax = maxr != nullptr ? (float)atof(maxr) : 1.0e9f;
	const float r0 = sphere.Radius > 1.0f ? sphere.Radius : 1.0f;
	const float r = r0 < rmax ? r0 : rmax;
	Matrix3D tm(true);
	tm.Set_Translation(sphere.Center + Vector3(0.0f, 0.0f, 2.0f * r0));
	DecalGeneratorClass *gen = s_system->Lock_Decal_Generator();
	gen->Set_Transform(tm);
	gen->Set_Ortho_Projection(-r, r, -r, r, 0.1f, 4.0f * r0);
	MaterialPassClass *mat = gen->Get_Material();
	mat->Set_Texture(s_tex);
	mat->Set_Shader(ShaderClass::_PresetAlphaShader);
	VertexMaterialClass *vmat = VertexMaterialClass::Get_Preset(VertexMaterialClass::PRELIT_DIFFUSE);
	mat->Set_Material(vmat);
	vmat->Release_Ref();
	mat->Release_Ref();
	robj->Create_Decal(gen);
	s_system->Unlock_Decal_Generator(gen);
}
// ZH-TEST decal end
//-------------------------------------------------------------------------------------------------
void W3DModelDraw::doDrawModule(const Matrix3D* transformMtx)
'''),
('''		Matrix3D mtx = *transformMtx;
		adjustTransformMtx(mtx);
		m_renderObject->Set_Transform(mtx);
''', '''		Matrix3D mtx = *transformMtx;
		adjustTransformMtx(mtx);
		m_renderObject->Set_Transform(mtx);
		ZhTestForceDecal(m_renderObject); // ZH-TEST decal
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
