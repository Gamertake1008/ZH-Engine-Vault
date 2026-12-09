# Baut das 6g-Prüfpaar aus dem Arbeitsbaum D:\ZH-Messung\wt-dx11 (sauberer Stand, ohne Änderungen):
#   DX11 sauber -> D:\ZH-Engine-Test\generalszh-6g-dx11.exe
#   DX8 mit effekte_aus.py (behaelt alles, was DX11 schon kann) + nvhack -> generalszh-6g-dx8.exe
# Die Keep-Liste wird aus D3D11Backend.cpp abgeleitet: alle Effekte ausser denen mit Report_Missing("effect").
set -e
WT=/d/ZH-Messung/wt-dx11; V="/c/Users/leonh/OneDrive/Dokumente/GitHub/ZH-Engine-Vault/Werkzeuge"
cd $WT
test -z "$(git status --short)" || { echo "Arbeitsbaum nicht sauber"; exit 1; }
cmd //c "D:\ZH-Messung\werkzeuge\build-dx11.cmd" > /d/ZH-Messung/baue-6g-dx11.log 2>&1
cp build/win32/GeneralsMD/Release/generalszh-dx11.exe /d/ZH-Engine-Test/generalszh-6g-dx11.exe
cp build/win32/GeneralsMD/Release/generalszh.exe /d/ZH-Engine-Test/generalszh-6g-sauber-dx8.exe
KEEP=$(python - <<'PY'
import re
s=open('D:/ZH-Messung/wt-dx11/Core/Libraries/Source/WWVegas/WW3D2/Backend/D3D11Backend.cpp',encoding='utf-8').read()
v=open(r'C:/Users/leonh/OneDrive/Dokumente/GitHub/ZH-Engine-Vault/Werkzeuge/effekte_aus.py',encoding='utf-8').read()
effects=re.search(r"effects = '''(.*?)'''", v, re.S).group(1).split()
miss=set()
for m in re.finditer(r'\n[\w:<>\*\s]+?\s+Renderer::(\w+)\([^)]*\)[^{;]*\{(.*?)\n\}', s, re.S):
    if 'Report_Missing("effect")' in m.group(2): miss.add(m.group(1))
print(','.join([e for e in effects if e not in miss] + ['Draw_Points','Draw_User_Primitives']))
PY
)
echo "keep: $KEEP"
python "$V/effekte_aus.py" . --keep $KEEP
python /d/ZH-Messung/werkzeuge/nvhack-test-apply.py .
cmd //c "D:\ZH-Messung\werkzeuge\build-dx11.cmd" > /d/ZH-Messung/baue-6g-dx8.log 2>&1 || { git checkout -- .; exit 1; }
cp build/win32/GeneralsMD/Release/generalszh.exe /d/ZH-Engine-Test/generalszh-6g-dx8.exe
git checkout -- .
git status --short | wc -l
