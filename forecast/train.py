"""Holt-Winters parametrelerini 1-12 Temmuz verisinden ogrenir ve STS-70 penceresinde
Holt-Winters ile "son deger" yontemini karsilastirir.

Kullanim: python3 forecast/train.py                          (deney 1 ve 2: config.json)
          CONFIG=config_deney3.json python3 forecast/train.py  (deney 3)
Cikti:    config'teki params_file (varsayilan forecast/hw_params.json)
"""

import csv
import json
import os
import sys

sys.path.insert(0, "forecast")
from hw import SEASON, HoltWinters, complete_days, fit  # noqa: E402

cfg = json.load(open(os.environ.get("CONFIG", "config.json")))
params_file = cfg.get("params_file", "forecast/hw_params.json")
h = cfg["horizon"]

minutes, values = [], []
for row in csv.DictReader(open("data/nasa_minutely.csv")):
    minutes.append(row["minute"])
    values.append(float(row["requests"]))

minutes, values, mask, dropped = complete_days(minutes, values)
print(f"cikarilan eksik gunler ({len(dropped)}): {', '.join(dropped)}; kalan {len(values) // SEASON} tam gun")
n_train = minutes.index(cfg["train_end"]) + 1
train = values[:n_train]
print(f"egitim: {minutes[0]} - {cfg['train_end']}, {n_train // SEASON} gun, {n_train} dk; "
      f"kayit olmayan kisa bosluk {sum(mask[:n_train])} dk")
err, alpha, beta, gamma = fit(train, h, mask[:n_train])
print(f"egitim: alpha={alpha} beta={beta} gamma={gamma}  hata={err:.1f} istek/dk")

# STS-70 penceresinde h adim sonrasi tahmin hatasi
start = minutes.index(cfg["window_start"])
end = minutes.index(cfg["window_end"])
model = HoltWinters(alpha, beta, gamma, values[:SEASON])
hw_err, last_err = [], []
for t in range(SEASON, end + 1):
    if start <= t + h - 1 <= end:
        actual = values[t + h - 1]
        hw_err.append(abs(model.forecast(h) - actual))
        last_err.append(abs(values[t - 1] - actual))  # son deger: en son olculeni tekrarla
    model.update(values[t], mask[t])

print(f"pencere {cfg['window_start']} - {cfg['window_end']}, {h} dk sonrasi, ortalama mutlak hata (istek/dk):")
print(f"  Holt-Winters: {sum(hw_err) / len(hw_err):.1f}")
print(f"  son deger:    {sum(last_err) / len(last_err):.1f}")

json.dump({"alpha": alpha, "beta": beta, "gamma": gamma}, open(params_file, "w"), indent=2)
print(f"yazildi: {params_file}")
