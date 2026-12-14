"""STS-70 penceresini k6 asamalarina cevirir.

Kayittaki her dakika deneyde step_seconds (15 sn) surer.
Hedef istek/sn = kayittaki istek/dk * scale.

Kullanim: python3 loadgen/make_stages.py
Cikti:    loadgen/stages.json
"""

import csv
import json

cfg = json.load(open("config.json"))
rows = list(csv.DictReader(open("data/nasa_minutely.csv")))
minutes = [r["minute"] for r in rows]
start = minutes.index(cfg["window_start"])
end = minutes.index(cfg["window_end"])

stages = []
for r in rows[start : end + 1]:
    rate = round(int(r["requests"]) * cfg["scale"])
    stages.append({"duration": f"{cfg['step_seconds']}s", "target": rate})

json.dump(stages, open("loadgen/stages.json", "w"))
peak = max(s["target"] for s in stages)
print(f"{len(stages)} asama, toplam {len(stages) * cfg['step_seconds'] / 60:.0f} dk, en yuksek {peak} istek/sn")
