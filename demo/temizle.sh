#!/bin/bash
# Demodan sonra: arkada kalan k6 ve kontrol betigini durdurur, minReplicas'i 1 yapar.
cd "$(dirname "$0")" || exit 1
[ -f calisma/isinma.pid ] && kill "$(cat calisma/isinma.pid)" 2>/dev/null && rm -f calisma/isinma.pid
pkill -INT -f "controller/controller.py" 2>/dev/null
pkill -f "isinma_demo.js" 2>/dev/null
pkill -f "OUT=demo.json" 2>/dev/null
sleep 2
kubectl patch hpa web --type=merge -p '{"spec":{"minReplicas":1}}' >/dev/null 2>&1
echo "temizlendi"
