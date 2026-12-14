#!/bin/bash
# Bir pod'un istek basina harcadigi CPU'yu olcer (config.json -> cpu_per_request).
# Kullanim: experiments/capacity.sh 100
set -euo pipefail
RATE=${1:-100}

kubectl patch hpa web --type=merge -p '{"spec":{"minReplicas":1,"maxReplicas":1}}' >/dev/null
k6 run --quiet --no-usage-report -e RATE="$RATE" loadgen/constant.js &
sleep 150
CPU=$(kubectl top pod -l app=web --no-headers | awk '{sub("m","",$2); s+=$2} END {print s}')
wait
kubectl patch hpa web --type=merge -p '{"spec":{"minReplicas":1,"maxReplicas":10}}' >/dev/null

echo "yuk: $RATE istek/sn, pod CPU: ${CPU}m"
echo "cpu_per_request: $(echo "scale=5; $CPU / 1000 / $RATE" | bc)"
