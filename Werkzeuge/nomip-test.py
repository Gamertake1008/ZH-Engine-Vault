"""TEST ONLY (Schritt 7): Mit ZH_TEST_NOMIP=1 nehmen beide Backends fuer alle Texturen, die ueber Apply_Texture_Filter
laufen (Material, Wasserflaechen), keine Mip-Stufen (MIPFILTER NONE). Zeigt, ob Abweichungen an Mip-Stufen-Grenzen
(Gleichstand bei MIPFILTER POINT) liegen. Gelaende und Strassen setzen ihre Filter selbst und bleiben. Nie einchecken.
  python nomip-test.py <engine> apply|revert"""
import sys
E = sys.argv[1]
edits = {
 E + '/Core/Libraries/Source/WWVegas/WW3D2/dx8wrapper.cpp': [
  ('	Set_DX8_Texture_Stage_State(stage,D3DTSS_MIPFILTER,MipMapFilters[stage][filter.Get_Mip_Mapping()]);\n',
   '	Set_DX8_Texture_Stage_State(stage,D3DTSS_MIPFILTER,getenv("ZH_TEST_NOMIP") ? D3DTEXF_NONE : MipMapFilters[stage][filter.Get_Mip_Mapping()]); // ZH-TEST nomip\n')],
 E + '/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp': [
  ('    s.mipFilter = MipMapFilters[stage][filter.Get_Mip_Mapping()];\n',
   '    s.mipFilter = getenv("ZH_TEST_NOMIP") ? TexFilter::None : MipMapFilters[stage][filter.Get_Mip_Mapping()]; // ZH-TEST nomip\n')],
}
for p, es in edits.items():
    raw = open(p, 'rb').read().decode('utf-8'); crlf = '\r\n' in raw; s = raw.replace('\r\n', '\n')
    for a, b in es:
        x, y = (a, b) if sys.argv[2] == 'apply' else (b, a)
        assert s.count(x) == 1, (p, x[:60]); s = s.replace(x, y)
    if crlf: s = s.replace('\n', '\r\n')
    open(p, 'wb').write(s.encode('utf-8'))
print('nomip', sys.argv[2])
