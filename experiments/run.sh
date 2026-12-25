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
mkdir -p "$DIR"

run_one() {
  local name="$1-$2"
  echo "== $name: sifirlaniyor"
  kubectl delete -f app/k8s.yaml --ignore-not-found >/dev/null
  kubectl wait --for=delete pod -l app=web --timeout=120s >/dev/null 2>&1 || true
  kubectl apply -f app/k8s.yaml >/dev/null
  kubectl rollout status deploy/web --timeout=300s >/dev/null
  sleep 30

  local first
  first=$(python3 -c "import json; print(json.load(open('$STAGES'))[0]['target'])")
  echo "== $name: isinma 8 dk ($first istek/sn)"
  k6 run --quiet --no-usage-report -e RATE="$first" loadgen/warmup.js > "$DIR/$name-isinma.log" 2>&1

  echo "== $name: basliyor ($(date +%H:%M))"
  python3 controller/controller.py "$1" "$DIR/$name.csv" &
  local ctl=$!
  k6 run --quiet --no-usage-report -e CONFIG="$CONFIG" -e OUT="$DIR/$name.json" loadgen/replay.js
  kill -INT "$ctl"
  wait "$ctl" || true
  echo "== $name: bitti"
}

if [ $# -eq 2 ]; then
  run_one "$1" "$2"
else
  for rep in 1 2 3 4 5; do
    run_one Y1 "$rep"
    run_one Y2 "$rep"
    run_one Y3 "$rep"
  done
fi
