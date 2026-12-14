"""Kontrol betigi: her 15 saniyede yuku olcer, Holt-Winters ile tahmin eder,
Y2 modunda HPA'nin minReplicas degerini tahmine gore yukseltir.
Y3 modunda ayni kurali tahminsiz, sadece su anki yukle uygular.
Y1 modunda hicbir sey degistirmez, sadece kayit tutar.

Kullanim: python3 controller/controller.py Y2 experiments/results/Y2-1.csv
Durdurma: Ctrl+C (minReplicas 1'e geri alinir)
"""

import csv
import json
import math
import signal
import subprocess
import sys
import time

sys.path.insert(0, "forecast")
from hw import SEASON, HoltWinters  # noqa: E402

mode, out_path = sys.argv[1], sys.argv[2]
cfg = json.load(open("config.json"))
params = json.load(open("forecast/hw_params.json"))


def kubectl(*args):
    return subprocess.run(["kubectl", *args], capture_output=True, text=True, check=True).stdout


def cpu_cores(q):
    """Kubernetes CPU degerini cekirdege cevirir: '250m' -> 0.25, '120000000n' -> 0.12"""
    units = {"n": 1e-9, "u": 1e-6, "m": 1e-3}
    return float(q[:-1]) * units[q[-1]] if q[-1] in units else float(q)


def total_cpu():
    """web pod'larinin toplam CPU kullanimi (metrics-server'dan)."""
    raw = kubectl("get", "--raw", "/apis/metrics.k8s.io/v1beta1/namespaces/default/pods?labelSelector=app%3Dweb")
    pods = json.loads(raw)["items"]
    return sum(cpu_cores(c["usage"]["cpu"]) for p in pods for c in p["containers"])


def ready_pods():
    return int(kubectl("get", "deploy", "web", "-o", "jsonpath={.status.readyReplicas}") or 0)


def set_min_replicas(n):
    kubectl("patch", "hpa", "web", "--type=merge", "-p", json.dumps({"spec": {"minReplicas": n}}))


def stop(*_):
    if mode in ("Y2", "Y3"):
        set_min_replicas(1)
    print("durdu, minReplicas = 1")
    sys.exit(0)


signal.signal(signal.SIGINT, stop)
signal.signal(signal.SIGTERM, stop)

# Modeli kayittaki gecmisle isit: pencere baslayana kadarki tum dakikalar
rows = list(csv.DictReader(open("data/nasa_minutely.csv")))
history = [float(r["requests"]) for r in rows]
start = [r["minute"] for r in rows].index(cfg["window_start"])
model = HoltWinters(params["alpha"], params["beta"], params["gamma"], history[:SEASON])
for x in history[SEASON:start]:
    model.update(x)

out = open(out_path, "w", newline="")
log = csv.writer(out)
log.writerow(["second", "cpu", "pods", "load", "forecast", "min_pods"])
step_s, scale, per_req = cfg["step_seconds"], cfg["scale"], cfg["cpu_per_request"]
current_min = 1
t0 = time.time()
step = 0

while True:
    cpu = total_cpu()
    load = cpu / per_req / scale  # olculen yuk, kayit birimiyle (istek/dk)
    model.update(load)
    forecast = model.forecast(cfg["horizon"])
    if mode == "Y3":
        forecast = load  # Y3: ayni kural, ama tahmin yok, sadece su anki yuk

    # Tahmin su anki yukten dusukse su anki yuku kullan (ani sicramada geride kalmamak icin)
    needed_cpu = max(forecast, load) * scale * per_req
    min_pods = math.ceil(needed_cpu / (cfg["pod_cpu"] * cfg["target_util"]))
    min_pods = max(1, min(cfg["max_pods"], min_pods))

    if mode in ("Y2", "Y3") and min_pods != current_min:
        set_min_replicas(min_pods)
        current_min = min_pods

    log.writerow([round(time.time() - t0), round(cpu, 3), ready_pods(), round(load, 1), round(forecast, 1), min_pods])
    out.flush()
    step += 1
    time.sleep(max(0.0, t0 + step * step_s - time.time()))
