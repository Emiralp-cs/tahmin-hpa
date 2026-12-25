#!/bin/bash
# Deney: her kosu 1 pod ile baslar, 8 dakikalik isinmadan sonra
# kontrol betigi ve k6 ayni anda calisir. Isinma olcume girmez.
# Kullanim: experiments/run.sh Y2 1   (tek kosu)
#           experiments/run.sh        (15 kosunun hepsi, yaklasik 16,5 saat)
# Deney 3:  CONFIG=config_deney3.json DIR=experiments/results3 experiments/run.sh
set -euo pipefail
DIR=${DIR:-experiments/results}  # deney 2: DIR=experiments/results2
CONFIG=${CONFIG:-config.json}
export CONFIG  # kontrol betigi ayni ayar dosyasini okur
STAGES=$(python3 -c "import json; print(json.load(open('$CONFIG')).get('stages_file', 'loadgen/stages.json'))")
# Deney 3 (25 Aralik degisikligi): "prescale" aciksa isinmadan once, pencerenin ilk dakikasindaki
# yukun HPA kuralina gore istedigi pod sayisi acilir. Butun yontemler icin aynidir.
PODS=$(python3 -c "
import json, math
c, r = json.load(open('$CONFIG')), json.load(open('$STAGES'))[0]['target']
print(math.ceil(r * c['cpu_per_request'] / (c['pod_cpu'] * c['target_util'])) if c.get('prescale') else 0)")
REPS=$(python3 -c "import json; print(json.load(open('$CONFIG')).get('reps', 5))")  # yontem basina tekrar
mkdir -p "$DIR"

set_min() { kubectl patch hpa web --type=merge -p "{\"spec\":{\"minReplicas\":$1}}" >/dev/null; }
ready() { kubectl get deploy web -o jsonpath='{.status.readyReplicas}'; }

run_one() {
  local name="$1-$2"
  echo "== $name: sifirlaniyor"
  kubectl delete -f app/k8s.yaml --ignore-not-found >/dev/null
  kubectl wait --for=delete pod -l app=web --timeout=120s >/dev/null 2>&1 || true
  kubectl apply -f app/k8s.yaml >/dev/null
  if [ "$PODS" -gt 0 ]; then
    set_min "$PODS"
    echo "== $name: $PODS pod aciliyor (yaklasik 2,5 dk)"
    local i
    for i in $(seq 1 120); do
      [ "$(ready)" = "$PODS" ] && break
      sleep 5
    done
    if [ "$(ready)" != "$PODS" ]; then echo "HATA: $PODS pod hazir olmadi"; exit 1; fi
  fi
  kubectl rollout status deploy/web --timeout=300s >/dev/null
  sleep 30

  local first
  first=$(python3 -c "import json; print(json.load(open('$STAGES'))[0]['target'])")
  echo "== $name: isinma 8 dk ($first istek/sn)"
  k6 run --quiet --no-usage-report -e RATE="$first" loadgen/warmup.js > "$DIR/$name-isinma.log" 2>&1

  if [ "$PODS" -gt 0 ]; then set_min 1; fi  # olcumde HPA serbest: alt sinir yine 1
  echo "== $name: basliyor ($(date +%H:%M)), hazir pod: $(ready)"
  python3 controller/controller.py "$1" "$DIR/$name.csv" &
  local ctl=$!
  trap "kill -INT $ctl 2>/dev/null || true" EXIT  # kosu yarida kalirsa kontrol betigi acik kalmasin
  k6 run --quiet --no-usage-report -e CONFIG="$CONFIG" -e OUT="$DIR/$name.json" loadgen/replay.js 2> "$DIR/$name-k6.log"
  kill -INT "$ctl" 2>/dev/null || true
  wait "$ctl" || true
  trap - EXIT
  local satir
  satir=$(wc -l < "$DIR/$name.csv" | tr -d ' ')
  if [ "$satir" -lt 201 ]; then  # baslik + en az 200 olcum
    mv "$DIR/$name.json" "$DIR/$name.json.ariza"
    echo "HATA: $name kontrol kaydi eksik ($satir satir)"; exit 1
  fi
  echo "== $name: bitti ($(date +%H:%M)), kayit: $satir satir, cevapsiz istek: $(grep -c 'Request Failed' "$DIR/$name-k6.log" || true)"
}

if [ $# -eq 2 ]; then
  run_one "$1" "$2"
else
  # Bir kosu arizalanirsa kalanlar surer. Yarida kesilirse ayni komut yeniden calistirilir:
  # biten kosular atlanir, yalnizca eksikler yapilir.
  for rep in $(seq 1 "$REPS"); do
    for m in Y1 Y2 Y3; do
      if [ -s "$DIR/$m-$rep.json" ] && [ -s "$DIR/$m-$rep.csv" ]; then
        echo "== $m-$rep: zaten bitmis, atlandi"; continue
      fi
      "$0" "$m" "$rep" || echo "== $m-$rep: TEKNIK ARIZA, sonra tekrarlanacak"
    done
  done
  echo "== HEPSI BITTI: $(ls "$DIR"/Y?-?.json 2>/dev/null | wc -l | tr -d ' ') / $((3 * REPS)) kosu tamam"
fi
