"""Holt-Winters (toplamsal) tahmin modeli.

Model uc seyi takip eder:
  seviye (level): yukun su anki ortalama degeri
  egilim (trend): yukun dakika basina artis ya da azalisi
  mevsim (season): gunun her dakikasi icin ortalamadan sapma (1440 deger)
Her yeni olcumle bu uc deger guncellenir; tahmin = seviye + h * egilim + mevsim.
"""

SEASON = 1440  # bir gun = 1440 dakika


class HoltWinters:
    def __init__(self, alpha, beta, gamma, first_day):
        self.alpha, self.beta, self.gamma = alpha, beta, gamma
        self.level = sum(first_day) / SEASON
        self.trend = 0.0
        self.season = [x - self.level for x in first_day]
        self.t = SEASON  # su ana kadar gorulen olcum sayisi

    def update(self, x):
        i = self.t % SEASON
        old_level = self.level
        self.level = self.alpha * (x - self.season[i]) + (1 - self.alpha) * (self.level + self.trend)
        self.trend = self.beta * (self.level - old_level) + (1 - self.beta) * self.trend
        self.season[i] = self.gamma * (x - self.level) + (1 - self.gamma) * self.season[i]
        self.t += 1

    def forecast(self, h):
        """h adim sonrasinin tahmini (eksi cikarsa 0)."""
        i = (self.t + h - 1) % SEASON
        return max(0.0, self.level + h * self.trend + self.season[i])


def mae(series, alpha, beta, gamma, h, start):
    """series[start:] uzerinde h adim sonrasi tahminlerin ortalama mutlak hatasi."""
    model = HoltWinters(alpha, beta, gamma, series[:SEASON])
    errors = []
    for t in range(SEASON, len(series)):
        if t >= start and t + h - 1 < len(series):
            errors.append(abs(model.forecast(h) - series[t + h - 1]))
        model.update(series[t])
    return sum(errors) / len(errors)


def fit(series, h):
    """Kucuk bir izgarada en dusuk hatayi veren alpha, beta, gamma degerlerini bulur."""
    best = None
    for alpha in (0.1, 0.3, 0.5, 0.7, 0.9):
        for beta in (0.0, 0.01, 0.05, 0.1):
            for gamma in (0.05, 0.1, 0.3):
                err = mae(series, alpha, beta, gamma, h, start=2 * SEASON)
                if best is None or err < best[0]:
                    best = (err, alpha, beta, gamma)
    return best
