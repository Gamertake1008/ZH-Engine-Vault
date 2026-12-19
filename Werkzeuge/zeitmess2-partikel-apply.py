"""TEST-ONLY, NIE einchecken (Kollege 2026-12-18). Nach zeitmess2-apply.py einspielen: feinere Partikel-Marken
(nur in <csv>.summe.txt). python zeitmess2-partikel-apply.py <repo>"""
import os, sys
repo = sys.argv[1]

def edit(rel, old, new):
    p = os.path.join(repo, *rel.split('/'))
    t = open(p, encoding='latin-1', newline='').read()
    nl = chr(13) + chr(10) if chr(13) + chr(10) in t else chr(10)
    o, n = old.replace(chr(10), nl), new.replace(chr(10), nl)
    assert t.count(o) == 1, f'{rel}: Stelle nicht eindeutig ({t.count(o)}x): {old[:60]!r}'
    open(p, 'w', encoding='latin-1', newline='').write(t.replace(o, n, 1))

PS = 'Core/GameEngine/Source/GameClient/System/ParticleSys.cpp'
edit(PS, '\tcompleteLogicFrameDrawUpdate();\n\n\tParticleSystemListIt it = m_allParticleSystemList.begin();\n',
         '\t{ PROFILER_SECTION_NAME("Part: Integrate"); completeLogicFrameDrawUpdate(); } // ZH-Test\n\n\tParticleSystemListIt it = m_allParticleSystemList.begin();\n')
edit(PS, '\t\tif (sys->update(m_localPlayerIndex) == false)\n',
         '\t\tBool zhOk; { PROFILER_SECTION_NAME("Part: SysUpdate"); zhOk = sys->update(m_localPlayerIndex); } // ZH-Test\n\t\tif (zhOk == false)\n')
edit(PS, '\tParticle *p = m_systemParticlesHead;\n\tParticle *oldParticle;\n\twhile (p)\n\t{\n\n\t\t// apply \'gravity\' force\n',
         '\tPROFILER_SECTION_NAME("Part: ParticleLoop"); // ZH-Test\n\tParticle *p = m_systemParticlesHead;\n\tParticle *oldParticle;\n\twhile (p)\n\t{\n\n\t\t// apply \'gravity\' force\n')
edit(PS, '\tVisibilityState visibilityState = updateVisibility(localPlayerIndex);\n',
         '\tVisibilityState visibilityState; { PROFILER_SECTION_NAME("Part: Visibility"); visibilityState = updateVisibility(localPlayerIndex); } // ZH-Test\n')

WP = 'Core/GameEngineDevice/Source/W3DDevice/GameClient/W3DParticleSys.cpp'
edit(WP, '\t\tUnsignedInt particleCount = 0;\n', '\t\tUnsignedInt particleCount = 0;\n\t\tZhProfScope* zhCull = new ZhProfScope("Part: Cull"); // ZH-Test\n')
edit(WP, '\t\tif (particleCount == 0)\n\t\t\tcontinue;\n', '\t\tdelete zhCull; // ZH-Test\n\t\tif (particleCount == 0)\n\t\t\tcontinue;\n')
edit(WP, '\t\tUnsignedInt startCount = pointCount;\n', '\t\tUnsignedInt startCount = pointCount;\n\t\tZhProfScope* zhFill = new ZhProfScope("Part: Fill"); // ZH-Test\n')
edit(WP, '\t\tif (pointCount == startCount)\n\t\t{\n', '\t\tdelete zhFill; // ZH-Test\n\t\tif (pointCount == startCount)\n\t\t{\n')
edit(WP, '\t\t\tm_streakLine->Render( rinfo );\n', '\t\t\t{ PROFILER_SECTION_NAME("Part: Streak"); m_streakLine->Render( rinfo ); } // ZH-Test\n')
edit(WP, '\t\t\tm_pointGroup->Render(rinfo);\n', '\t\t\t{ PROFILER_SECTION_NAME("Part: PointGroup"); m_pointGroup->Render(rinfo); } // ZH-Test\n')

PG = 'Core/Libraries/Source/WWVegas/WW3D2/pointgr.cpp'
edit(PG, '\t// Get the world and view matrices\n\tMatrix4x4 view;\n\tRenderer::Get_Transform(RenderTransform_View,view);\n',
         '\t// Get the world and view matrices\n\tMatrix4x4 view;\n\tRenderer::Get_Transform(RenderTransform_View,view);\n\tZhProfScope* zhArr = new ZhProfScope("PG: Arrays"); // ZH-Test\n')
edit(PG, '\tMatrix4x4 identity(true);\n\tRenderer::Set_Transform(RenderTransform_World,identity);\n\tRenderer::Set_Transform(RenderTransform_View,identity);\n\n\tRenderer::Set_Material(PointMaterial);',
         '\tdelete zhArr; // ZH-Test\n\tMatrix4x4 identity(true);\n\tRenderer::Set_Transform(RenderTransform_World,identity);\n\tRenderer::Set_Transform(RenderTransform_View,identity);\n\n\tRenderer::Set_Material(PointMaterial);')
edit(PG, '\n\tcurrent = 0;\n\twhile (current<vnum)\n', '\n\tPROFILER_SECTION_NAME("PG: VB"); // ZH-Test\n\tcurrent = 0;\n\twhile (current<vnum)\n')

SR = 'Core/Libraries/Source/WWVegas/WW3D2/sortingrenderer.cpp'
edit(SR, '\tFlush_Sorting_Pool();\n\tRenderer::Enable_Triangle_Draw(old_enable);\n',
         '\t{ PROFILER_SECTION_NAME("Sort: FlushPool"); Flush_Sorting_Pool(); } // ZH-Test\n\tRenderer::Enable_Triangle_Draw(old_enable);\n')
edit(SR, '\tconst SphereClass& bounding_sphere,\n\tunsigned short start_index,\n\tunsigned short polygon_count,\n\tunsigned short min_vertex_index,\n\tunsigned short vertex_count)\n{\n', '\tconst SphereClass& bounding_sphere,\n\tunsigned short start_index,\n\tunsigned short polygon_count,\n\tunsigned short min_vertex_index,\n\tunsigned short vertex_count)\n{\n\tPROFILER_SECTION_NAME("Sort: Insert"); // ZH-Test\n')
print('eingespielt')
