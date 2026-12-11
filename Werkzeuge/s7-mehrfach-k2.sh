# Aufgabe 38 (Kollege): dieselbe Kampagnenkarte n-mal gleichzeitig aufnehmen, je Bild Pruefsummen zaehlen.
#   bash s7-mehrfach-k.sh <exe> <kennung> <n> [karte=gla08] [frames=60]   Bilder: D:\ZH-Messung\a38\<kennung>-<i>
C=${C---campaign}; exe=$1; tag=$2; n=$3; k=${4:-gla08}; P='D:\ZH-Messung\a38'
cd /d/ZH-Engine-Test
for i in $(seq 1 $n); do python /d/ZH-Messung/wt-dx11/scripts/renderer/all-maps.py capture $C --game-dir 'D:\ZH-Engine-Test' --exe $exe --out "$P\\$tag-$i" --maps $k --timeout 900 > /dev/null 2>&1 & sleep 1; done; wait
python - "$tag" "$n" "$k" "${5:-60}" <<'PY'
import sys, hashlib, collections, os
tag,n,k=sys.argv[1],int(sys.argv[2]),sys.argv[3]
for fr in [int(x) for x in sys.argv[4].split(",")]:
    f='frame_%06d.bmp'%fr; c=collections.Counter()
    for i in range(1,n+1):
        p=f'D:/ZH-Messung/a38/{tag}-{i}/{k}/'+f
        c[hashlib.md5(open(p,'rb').read()).hexdigest()[:8] if os.path.isfile(p) else 'fehlt']+=1
    print(tag,k,fr,dict(c))
PY
