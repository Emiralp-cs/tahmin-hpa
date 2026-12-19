#!/bin/bash
# Demo hazirligi (yaklasik 6 dk): kumeyi sifirlar, baslangic yukune yetecek pod'lari
# hemen acar ve isinma yukunu arkada baslatir. "hazir" yazinca demo/basla.sh calistirilir;
# isinma 1 saat surer, yani sunum baslamadan once calistirmak yeterli.
# Deney dosyalarina dokunmaz: gereken dosyalarin kopyalari demo/calisma/ altinda calisir.
# Kullanim: demo/hazirla.sh            (varsayilan pencere 08:18-08:34, demo 4 dk 15 sn)
#           demo/hazirla.sh 09:30 09:46 (baska bir pencere)
set -euo pipefail
cd "$(dirname "$0")/.."
BAS=${1:-08:18}
BIT=${2:-08:34}
W=demo/calisma

demo/temizle.sh >/dev/null 2>&1 || true
rm -rf "$W"
mkdir -p "$W/controller" "$W/forecast" "$W/data" "$W/loadgen"
cp controller/controller.py "$W/controller/"
cp forecast/hw.py forecast/hw_params.json "$W/forecast/"
cp data/nasa_minutely.csv "$W/data/"
cp loadgen/replay.js loadgen/make_stages.py "$W/loadgen/"
cp demo/isinma_demo.js "$W/loadgen/"
python3 - "$BAS" "$BIT" <<'PY'
import json, sys
cfg = json.load(open("config.json"))
cfg["window_start"] = "1995-07-13 " + sys.argv[1]
cfg["window_end"] = "1995-07-13 " + sys.argv[2]
json.dump(cfg, open("demo/calisma/config.json", "w"), indent=2)
PY
(cd "$W" && python3 loadgen/make_stages.py)

RATE=$(python3 -c "import json; print(json.load(open('$W/loadgen/stages.json'))[0]['target'])")
N0=$(python3 -c "import json, math; c = json.load(open('$W/config.json')); print(max(1, min(c['max_pods'], math.ceil($RATE * c['cpu_per_request'] / (c['pod_cpu'] * c['target_util'])))))")

echo "== kume sifirlaniyor, $N0 pod birlikte aciliyor (yaklasik 2,5 dk)"
kubectl delete -f app/k8s.yaml --ignore-not-found >/dev/null
kubectl wait --for=delete pod -l app=web --timeout=120s >/dev/null 2>&1 || true
kubectl apply -f app/k8s.yaml >/dev/null
# Deneydeki 8 dakikalik isinma yerine: baslangic yukune yetecek pod'lar ayni anda acilir.
kubectl patch hpa web --type=merge -p "{\"spec\":{\"minReplicas\":$N0}}" >/dev/null
kubectl scale deploy web --replicas="$N0" >/dev/null
kubectl rollout status deploy/web --timeout=300s >/dev/null

nohup k6 run --quiet --no-usage-report -e RATE="$RATE" "$W/loadgen/isinma_demo.js" > "$W/isinma.log" 2>&1 &
echo $! > "$W/isinma.pid"
echo "== isinma yuku basladi ($RATE istek/sn), olcumler oturuyor (yaklasik 3 dk)"
# 1 dk yukselis + 90 sn tam yuk: HPA'nin CPU olcumu tam yuku gorsun
sleep 150
# Alt siniri kaldir: HPA pod sayisini kendi secimine indirsin (bu, demo basladiginda degil simdi olsun)
kubectl patch hpa web --type=merge -p '{"spec":{"minReplicas":1}}' >/dev/null
sleep 45
echo "== pod sayisi: $(kubectl get deploy web -o jsonpath='{.status.readyReplicas}') hazir"
echo "== hazir ($(date +%H:%M)): simdi demo/basla.sh calistirilabilir (isinma 1 saat surer)"
