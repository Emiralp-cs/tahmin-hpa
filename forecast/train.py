"""Holt-Winters parametrelerini 1-12 Temmuz verisinden ogrenir ve STS-70 penceresinde
Holt-Winters ile "son deger" yontemini karsilastirir.

Kullanim: python3 forecast/train.py
Cikti:    forecast/hw_params.json
"""

import csv
import json
import sys

sys.path.insert(0, "forecast")
from hw import SEASON, HoltWinters, fit  # noqa: E402

cfg = json.load(open("config.json"))
h = cfg["horizon"]

minutes, values = [], []
for row in csv.DictReader(open("data/nasa_minutely.csv")):
    minutes.append(row["minute"])
    values.append(float(row["requests"]))

train = values[: minutes.index(cfg["train_end"]) + 1]
err, alpha, beta, gamma = fit(train, h)
print(f"egitim (1-12 Temmuz): alpha={alpha} beta={beta} gamma={gamma}  hata={err:.1f} istek/dk")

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
    model.update(values[t])

print(f"STS-70 penceresi, {h} dk sonrasi, ortalama mutlak hata (istek/dk):")
print(f"  Holt-Winters: {sum(hw_err) / len(hw_err):.1f}")
print(f"  son deger:    {sum(last_err) / len(last_err):.1f}")

json.dump({"alpha": alpha, "beta": beta, "gamma": gamma}, open("forecast/hw_params.json", "w"), indent=2)
print("yazildi: forecast/hw_params.json")
