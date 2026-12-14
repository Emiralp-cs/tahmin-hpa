#!/bin/bash
# Deney: her kosu 1 pod ile baslar, 5 dakikalik isinmadan sonra
# kontrol betigi ve k6 ayni anda calisir. Isinma olcume girmez.
# Kullanim: experiments/run.sh Y2 1   (tek kosu)
#           experiments/run.sh        (9 kosunun hepsi, yaklasik 9 saat)
set -euo pipefail
DIR=experiments/results
mkdir -p "$DIR"

run_one() {
  local name="$1-$2"
  echo "== $name: sifirlaniyor"
  kubectl delete -f app/k8s.yaml --ignore-not-found >/dev/null
  kubectl wait --for=delete pod -l app=web --timeout=120s >/dev/null 2>&1 || true
  kubectl apply -f app/k8s.yaml >/dev/null
  kubectl rollout status deploy/web --timeout=120s >/dev/null
  sleep 30

  local first
  first=$(python3 -c "import json; print(json.load(open('loadgen/stages.json'))[0]['target'])")
  echo "== $name: isinma 5 dk ($first istek/sn)"
  k6 run --quiet --no-usage-report -e RATE="$first" loadgen/warmup.js > "$DIR/$name-isinma.log" 2>&1

  echo "== $name: basliyor ($(date +%H:%M))"
  python3 controller/controller.py "$1" "$DIR/$name.csv" &
  local ctl=$!
  k6 run --quiet --no-usage-report -e OUT="$DIR/$name.json" loadgen/replay.js
  kill -INT "$ctl"
  wait "$ctl" || true
  echo "== $name: bitti"
}

if [ $# -eq 2 ]; then
  run_one "$1" "$2"
else
  for rep in 1 2 3; do
    run_one Y1 "$rep"
    run_one Y2 "$rep"
    run_one Y3 "$rep"
  done
fi
