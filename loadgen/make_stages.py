"""STS-70 penceresini k6 asamalarina cevirir.

Kayittaki her dakika deneyde step_seconds (15 sn) surer.
Hedef istek/sn = kayittaki istek/dk * scale.

Kullanim: python3 loadgen/make_stages.py                          (deney 1 ve 2)
          CONFIG=config_deney3.json python3 loadgen/make_stages.py  (deney 3)
Cikti:    config'teki stages_file (varsayilan loadgen/stages.json)
"""

import csv
import json
import os

cfg = json.load(open(os.environ.get("CONFIG", "config.json")))
stages_file = cfg.get("stages_file", "loadgen/stages.json")
rows = list(csv.DictReader(open("data/nasa_minutely.csv")))
minutes = [r["minute"] for r in rows]
start = minutes.index(cfg["window_start"])
end = minutes.index(cfg["window_end"])

stages = []
for r in rows[start : end + 1]:
    rate = round(int(r["requests"]) * cfg["scale"])
    stages.append({"duration": f"{cfg['step_seconds']}s", "target": rate})

json.dump(stages, open(stages_file, "w"))
peak = max(s["target"] for s in stages)
total = sum(s["target"] for s in stages) * cfg["step_seconds"]
print(f"{len(stages)} asama, toplam {len(stages) * cfg['step_seconds'] / 60:.1f} dk, en yuksek {peak} istek/sn, "
      f"planlanan istek {total}")
print(f"yazildi: {stages_file}")
