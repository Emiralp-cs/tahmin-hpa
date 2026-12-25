"""Kontrol betigi: her 15 saniyede yuku olcer, h adim sonrasini tahmin eder ve
Y2/Y3 modunda HPA'nin minReplicas degerini (alt sinir) buna gore ayarlar.

Y1: hicbir sey degistirmez, sadece kayit tutar (HPA tek basina).
Y2: Holt-Winters tahmini kullanir.
Y3: ayni kural, ama tahmin olarak "son deger" (su anki yuk) kullanilir.

Deney 2'de kurala uc guvenlik onlemi eklendi (Y2 ve Y3 icin ayni):
  1. Belirsizlik payi: tahmine, son 20 adimdaki ortalama tahmin hatasi eklenir.
  2. Guven kapisi (sadece Y2): Holt-Winters'in son 20 adimdaki hatasi "son deger"inkinden
     buyukse, o adimda "son deger" kullanilir.
  3. Bekleme: alt sinir = son 8 adimdaki (2 dk) en yuksek ihtiyac. Hemen yukselir, gec duser.

Kullanim: python3 controller/controller.py Y2 experiments/results2/Y2-1.csv
          deney 3: CONFIG=config_deney3.json ile (run.sh bunu kendisi gecirir)
Durdurma: Ctrl+C (minReplicas 1'e geri alinir)
"""

import csv
import json
import math
import os
import signal
import subprocess
import sys
import time
from collections import deque

sys.path.insert(0, "forecast")
from hw import SEASON, HoltWinters, complete_days  # noqa: E402


class Kural:
    """Olculen yukten alt siniri hesaplar. Kubernetes'e dokunmaz, boylece cevrimdisi test edilebilir."""

    def __init__(self, mode, cfg, model):
        self.mode, self.cfg, self.model = mode, cfg, model
        h, w = cfg["horizon"], cfg["error_window"]
        self.loads = deque(maxlen=h + 1)        # son h+1 olculen yuk
        self.hw_forecasts = deque(maxlen=h + 1)  # son h+1 Holt-Winters tahmini
        self.hw_errors = deque(maxlen=w)         # Holt-Winters'in son w hatasi
        self.naive_errors = deque(maxlen=w)      # "son deger"in son w hatasi
        self.needs = deque(maxlen=cfg["hold_steps"])  # son adimlardaki ihtiyac (pod)

    def step(self, load):
        cfg, h = self.cfg, self.cfg["horizon"]
        self.model.update(load)
        hw = self.model.forecast(h)

        # h adim once yapilan tahminleri bugunku olcumle karsilastir:
        # deque dolunca [0] elemani h adim onceki yuk ve o anda yapilan tahmindir
        self.loads.append(load)
        self.hw_forecasts.append(hw)
        if len(self.loads) == h + 1:
            self.hw_errors.append(abs(self.hw_forecasts[0] - load))
            self.naive_errors.append(abs(self.loads[0] - load))

        mae_hw = sum(self.hw_errors) / len(self.hw_errors) if self.hw_errors else 0.0
        mae_naive = sum(self.naive_errors) / len(self.naive_errors) if self.naive_errors else 0.0

        if self.mode == "Y3" or (self.hw_errors and mae_hw > mae_naive):
            used, forecast, pay = "son", load, mae_naive   # "son deger" yontemi
        else:
            used, forecast, pay = "hw", hw, mae_hw         # Holt-Winters

        needed_cpu = max(forecast + pay, load) * cfg["scale"] * cfg["cpu_per_request"]
        need = math.ceil(needed_cpu / (cfg["pod_cpu"] * cfg["target_util"]))
        need = max(1, min(cfg["max_pods"], need))
        self.needs.append(need)
        min_pods = max(self.needs)  # bekleme: son hold_steps adimin en yuksegi
        return {"hw": hw, "used": used, "pay": pay, "need": need, "min_pods": min_pods}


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


def warm_model(cfg, params):
    """Modeli kayittaki gecmisle isit: pencere baslayana kadarki tum dakikalar."""
    rows = list(csv.DictReader(open("data/nasa_minutely.csv")))
    minutes, history, mask, _ = complete_days([r["minute"] for r in rows],
                                              [float(r["requests"]) for r in rows])
    start = minutes.index(cfg["window_start"])
    model = HoltWinters(params["alpha"], params["beta"], params["gamma"], history[:SEASON])
    for t in range(SEASON, start):
        model.update(history[t], mask[t])
    return model


if __name__ == "__main__":
    mode, out_path = sys.argv[1], sys.argv[2]
    cfg = json.load(open(os.environ.get("CONFIG", "config.json")))
    params = json.load(open(cfg.get("params_file", "forecast/hw_params.json")))
    kural = Kural(mode, cfg, warm_model(cfg, params))

    def stop(*_):
        if mode in ("Y2", "Y3"):
            set_min_replicas(1)
            print("durdu, minReplicas = 1")
        else:
            print("durdu")
        sys.exit(0)

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    out = open(out_path, "w", newline="")
    log = csv.writer(out)
    log.writerow(["second", "cpu", "pods", "load", "forecast", "min_pods", "used", "pay", "need"])
    step_s, scale, per_req = cfg["step_seconds"], cfg["scale"], cfg["cpu_per_request"]
    current_min = 1
    t0 = time.time()
    step = 0

    while True:
        cpu = total_cpu()
        load = cpu / per_req / scale  # olculen yuk, kayit birimiyle (istek/dk)
        k = kural.step(load)

        if mode in ("Y2", "Y3") and k["min_pods"] != current_min:
            set_min_replicas(k["min_pods"])
            current_min = k["min_pods"]

        log.writerow([round(time.time() - t0), round(cpu, 3), ready_pods(), round(load, 1),
                      round(k["hw"], 1), k["min_pods"], k["used"], round(k["pay"], 1), k["need"]])
        out.flush()
        step += 1
        time.sleep(max(0.0, t0 + step * step_s - time.time()))
