# Schritt 7: dieselbe Karte n-mal gleichzeitig aufnehmen und je Bild zaehlen, wie oft welcher Zustand (Pixel >8 gegen dx8 / Pruefsumme) kommt.
#   bash s7-mehrfach.sh <exe> <kennung> <n> [karte=gla08] [frames=60]   (Pfade fuer den Haupt-PC, anpassen)
# multi.sh <exe> <tag> <n> <karte> : n gleichzeitige Aufnahmen, dann Zustand von Bild 60 gegen DX8
exe=$1; tag=$2; n=$3; k=${4:-gla08}; P='C:/Users/tanki/ZH-Engine-Test/s7-probe'
cd /c/Users/tanki/ZH-Engine-Test
for i in $(seq 1 $n); do python /c/Users/tanki/Desktop/ZH-Engine/scripts/renderer/all-maps.py capture --campaign --game-dir 'C:\Users\tanki\ZH-Engine-Test' --exe $exe --out "$P/m-$tag-$i" --maps $k --timeout 900 > /dev/null 2>&1 & sleep 1; done; wait
python - "$tag" "$n" "$k" "${5:-60}" <<'PY'
import sys, numpy as np, hashlib
from PIL import Image
tag,n,k=sys.argv[1],int(sys.argv[2]),sys.argv[3]
L=lambda p: np.asarray(Image.open(p).convert('RGB')).astype(int)
for fr in [int(x) for x in sys.argv[4].split(",")]:
    f='frame_%06d.bmp'%fr; a=L(f's7-kampagne/dx8/{k}/'+f); res=[]
    for i in range(1,n+1):
        try: b=L(f's7-probe/m-{tag}-{i}/{k}/'+f)
        except Exception as e: res.append('fehlt'); continue
        d=np.abs(a-b).max(axis=2); res.append('%d/%s'%(int((d>8).sum()),hashlib.md5(b.tobytes()).hexdigest()[:6]))
    print(tag,fr,res)
PY
