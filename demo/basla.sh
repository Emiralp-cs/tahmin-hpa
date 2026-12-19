#!/bin/bash
# Canli demo: isinmayi durdurur, kontrol betigini ve kayit penceresini baslatir,
# her 15 saniyede bir satir yazar. Once demo/hazirla.sh calismis olmali.
# Kullanim: demo/basla.sh       (Y2: HPA + Holt-Winters kontrol katmani)
#           demo/basla.sh Y1    (karsilastirma icin: yalniz HPA, betik sadece izler)
set -uo pipefail
cd "$(dirname "$0")/calisma" || { echo "once demo/hazirla.sh calistir"; exit 1; }
MOD=${1:-Y2}
[ -f isinma.pid ] || { echo "isinma bulunamadi: once demo/hazirla.sh calistir"; exit 1; }
kill "$(cat isinma.pid)" 2>/dev/null; rm -f isinma.pid
# hazirlikta konan alt siniri kaldir: Y1'de HPA tek basina, Y2'de alt siniri kontrol betigi koyar
kubectl patch hpa web --type=merge -p '{"spec":{"minReplicas":1}}' >/dev/null 2>&1

python3 controller/controller.py "$MOD" demo.csv > kontrol.log 2>&1 &
CTL=$!
k6 run --quiet --no-usage-report -e OUT=demo.json loadgen/replay.js > k6.log 2>&1 &
K6=$!
bitir() {
  kill "$K6" 2>/dev/null
  kill -INT "$CTL" 2>/dev/null; wait "$CTL" 2>/dev/null
  echo "== demo bitti; $(tail -n 1 kontrol.log)"
  exit 0
}
trap bitir INT TERM
echo "== demo basladi ($MOD, $(date +%H:%M)); durdurmak icin Control + C"
python3 ../izle.py demo.csv "$K6" "$MOD"
bitir
