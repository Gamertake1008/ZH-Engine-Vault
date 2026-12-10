# Wie baue-6g-paar.sh, aber mit Test-Einbauten: baue-test-paar.sh <name> '<befehle im Arbeitsbaum>'
#   -> D:\ZH-Engine-Test\generalszh-<name>-dx11.exe und generalszh-<name>-dx8.exe (Keep-Liste + nvhack)
set -e
N=$1; PRE=$2; CFG=${3:-win32}   # 3. Argument: win32-profile fuer den Profil-Build
BCMD=build-dx11.cmd; [ "$CFG" = win32-profile ] && BCMD=build-profile.cmd
BPATH='D:\ZH-Messung\werkzeuge\'$BCMD
WT=/d/ZH-Messung/wt-dx11; V="/c/Users/leonh/OneDrive/Dokumente/GitHub/ZH-Engine-Vault/Werkzeuge"
cd $WT
test -z "$(git status --short)" || { echo "Arbeitsbaum nicht sauber"; exit 1; }
eval "$PRE" || { git checkout -- .; exit 1; }
cmd //c "$BPATH" > /d/ZH-Messung/baue-$N-dx11.log 2>&1 || { git checkout -- .; echo "DX11-Bau fehlgeschlagen"; exit 1; }
cp build/$CFG/GeneralsMD/Release/generalszh-dx11.exe /d/ZH-Engine-Test/generalszh-$N-dx11.exe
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
python "$V/effekte_aus.py" . --keep $KEEP > /dev/null
python /d/ZH-Messung/werkzeuge/nvhack-test-apply.py . > /dev/null
cmd //c "$BPATH" > /d/ZH-Messung/baue-$N-dx8.log 2>&1 || { git checkout -- .; echo "DX8-Bau fehlgeschlagen"; exit 1; }
cp build/$CFG/GeneralsMD/Release/generalszh.exe /d/ZH-Engine-Test/generalszh-$N-dx8.exe
git checkout -- .
echo "gebaut: $N, Arbeitsbaum $(git status --short | wc -l) Aenderungen"
