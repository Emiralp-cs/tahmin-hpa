"""Alti tahmin yontemini NASA kaydi uzerinde karsilastirir (Kubernetes kullanmaz).

Her yontem, o ana kadarki kayitla 10 adim (deneyde 150 sn) sonrasini tahmin eder.
Eksik 7 gun cikarilir; kalan 55 tam gunun ilk 44'u egitim, son 11'i testtir.
Hata deney 2'nin olcegiyle istek/sn olarak yazilir (kayittaki istek/dk x 4).

Kullanim: pip install numpy pandas scikit-learn statsmodels
          python3 analysis/model_karsilastirma.py
Cikti:    experiments/model_karsilastirma.csv, experiments/model_karsilastirma_gunluk.csv
"""

import json
import sys
import warnings

import numpy as np
import pandas as pd
from numpy.linalg import matrix_power
from sklearn.ensemble import HistGradientBoostingRegressor
from statsmodels.tsa.statespace.sarimax import SARIMAX

sys.path.insert(0, "forecast")
from hw import MAX_MISSING_PER_DAY, SEASON as S, HoltWinters, missing_mask  # noqa: E402

warnings.filterwarnings("ignore")
H = 10     # kac adim sonrasi
K = 4.0    # kayittaki istek/dk -> deney 2 olceginde istek/sn

d = pd.read_csv("data/nasa_minutely.csv", parse_dates=["minute"])
y = d.requests.to_numpy(float)
N = len(y)
miss = np.array(missing_mask(y.tolist()))
dropday = miss.reshape(-1, S).sum(1) > MAX_MISSING_PER_DAY
masked = miss | np.repeat(dropday, S)
kept = np.where(~dropday)[0]
n_train = round(0.8 * len(kept))
TEST0 = kept[n_train] * S
print(f"egitim {n_train} gun, test {len(kept) - n_train} gun, test basi {d.minute[TEST0]}")

# Tahminin yapildigi anlar: t anina kadarki kayitla (t-1 dahil) t+H-1 dakikasi tahmin edilir
t_test = np.arange(TEST0, N - H + 1)
t_test = t_test[~masked[t_test + H - 1]]
target = y[t_test + H - 1]
P = {
    "Son değer": y[t_test - 1],
    "Dünün aynı dakikası": y[t_test + H - 1 - S],
    "Hareketli ortalama (10 dk)": np.array([y[t - 10:t].mean() for t in t_test]),
}

# Holt-Winters: deney 3'un egitim kisminda ogrenilen katsayilar (forecast/train.py)
p = json.load(open("forecast/hw_params_deney3.json"))
idx = np.concatenate([np.arange(g * S, g * S + S) for g in kept])
model = HoltWinters(p["alpha"], p["beta"], p["gamma"], y[idx[:S]].tolist())
hw = np.full(N, np.nan)
for i in idx[S:]:
    hw[i] = model.forecast(H)
    model.update(y[i], miss[i])
P["Holt-Winters"] = hw[t_test]

# ARIMA: testten onceki 14 gunle kurulur, sirasi AIC ile secilir
A = TEST0 - 14 * S
yy = pd.Series(y[A:].copy())
yy[miss[A:]] = np.nan
yy = yy.interpolate().to_numpy()
fits = [SARIMAX(yy[:TEST0 - A], order=o, trend="n").fit(disp=False)
        for o in ((1, 1, 1), (2, 1, 1), (2, 1, 2), (3, 1, 1))]
best = min(fits, key=lambda r: r.aic)
fr = best.apply(yy).filter_results
M = fr.design[:, :, 0] @ matrix_power(fr.transition[:, :, 0], H - 1)
P["ARIMA"] = np.maximum(0, (M @ fr.predicted_state[:, t_test - A]).ravel())
print("ARIMA sirasi:", best.model.order)


# Gradient boosting: son 30 dakika, 1 saat oncesi, onceki gunlerin ayni dakikasi, gunun saati, haftanin gunu
def features(t):
    g = t + H - 1
    lags = np.stack([y[t - k] for k in range(1, 31)], 1)
    extra = np.stack([y[t - 60], y[g - S], y[g - 2 * S], y[g - 7 * S], np.sin(2 * np.pi * (g % S) / S),
                      np.cos(2 * np.pi * (g % S) / S), (g // S + 5) % 7], 1)
    return np.hstack([lags, extra])


t_train = np.arange(7 * S + 60, TEST0 - H + 1)
g = t_train + H - 1
bad = masked[g].copy()
for k in [*range(1, 31), 60]:
    bad |= masked[t_train - k]
for k in (S, 2 * S, 7 * S):
    bad |= masked[g - k]
t_train = t_train[~bad]
gb = HistGradientBoostingRegressor(loss="absolute_error", max_iter=600, learning_rate=0.05,
                                   max_leaf_nodes=31, random_state=0)
gb.fit(features(t_train), y[t_train + H - 1])
P["Gradient boosting"] = np.maximum(0, gb.predict(features(t_test)))

base = np.abs(P["Son değer"] - target).mean()
rows = [{"model": k, "MAE": np.abs(v - target).mean() * K, "RMSE": np.sqrt(((v - target) ** 2).mean()) * K,
         "son_degere_gore_iyilesme_yuzde": (1 - np.abs(v - target).mean() / base) * 100} for k, v in P.items()]
tab = pd.DataFrame(rows).sort_values("MAE").round(2)
day = (t_test + H - 1) // S
per = pd.DataFrame({k: [np.abs(v[day == g] - target[day == g]).mean() * K for g in np.unique(day)] for k, v in P.items()},
                   index=[str(d.minute[g * S].date()) for g in np.unique(day)]).round(2)
print(f"{len(t_test)} tahmin")
print(tab.to_string(index=False))
for k in P:
    print(f"{k}: Holt-Winters'tan iyi oldugu gun {(per[k] < per['Holt-Winters']).sum()}/{len(per)}")
tab.to_csv("experiments/model_karsilastirma.csv", index=False)
per.to_csv("experiments/model_karsilastirma_gunluk.csv", index_label="gun")
