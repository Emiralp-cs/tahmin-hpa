"""Kontrol betiginin CSV kaydini canli ve okunur gosterir (demo icin).

Her satir 15 saniyeyi, yani kayittaki 1 dakikayi gosterir:
saat, yuk, tahmin, minReplicas (kontrol katmaninin koydugu alt sinir) ve hazir pod sayisi.
Kullanim: python3 izle.py demo.csv <k6 pid> [Y1|Y2]   (k6 bitince durur)
Y1 modunda betik alt siniri degistirmedigi icin "min" sutunu bos kalir.
"""

import csv
import json
import os
import signal
import sys
import time
from datetime import datetime, timedelta

signal.signal(signal.SIGINT, signal.default_int_handler)  # Control + C her durumda calissin
path, k6_pid = sys.argv[1], int(sys.argv[2])
mode = sys.argv[3] if len(sys.argv) > 3 else "Y2"
cfg = json.load(open("config.json"))
t0 = datetime.strptime(cfg["window_start"], "%Y-%m-%d %H:%M")
scale = cfg["scale"]


def alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False


print(f"{'saat':>5} {'yuk':>6} {'tahmin':>7} {'min':>4} {'hazir':>6}   pod (#: hazir, +: alt sinir)")
print(f"{'':>5} {'ist/sn':>6} {'ist/sn':>7} {'':>4} {'pod':>6}")
seen = 0
try:
    while True:
        rows = list(csv.DictReader(open(path))) if os.path.exists(path) else []
        for r in rows[seen:]:
            step = int(r["second"]) // cfg["step_seconds"]
            clock = (t0 + timedelta(minutes=step)).strftime("%H:%M")
            load, fc = float(r["load"]) * scale, float(r["forecast"]) * scale
            mn, ready = int(r["min_pods"]), int(r["pods"])
            if mode == "Y1":  # Y1'de betik alt siniri degistirmez
                print(f"{clock:>5} {load:6.0f} {fc:7.0f} {'-':>4} {ready:6d}   {'#' * ready}", flush=True)
            else:
                bar = "#" * ready + "+" * max(0, mn - ready)
                print(f"{clock:>5} {load:6.0f} {fc:7.0f} {mn:4d} {ready:6d}   {bar}", flush=True)
        seen = len(rows)
        if not alive(k6_pid):
            break
        time.sleep(1)
except KeyboardInterrupt:
    pass  # Control + C: temizligi basla.sh yapar
