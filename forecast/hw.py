"""Holt-Winters (toplamsal) tahmin modeli.

Model uc seyi takip eder:
  seviye (level): yukun su anki ortalama degeri
  egilim (trend): yukun dakika basina artis ya da azalisi
  mevsim (season): gunun her dakikasi icin ortalamadan sapma (1440 deger)
Her yeni olcumle bu uc deger guncellenir; tahmin = seviye + h * egilim + mevsim.
"""

SEASON = 1440  # bir gun = 1440 dakika
GAP_MIN = 30   # en az 30 dakika ust uste 0 istek = sunucu kaydi yok (eksik veri)
MAX_MISSING_PER_DAY = 60  # kaydi bundan fazla eksik olan gun veriden cikarilir


def missing_mask(values, min_run=GAP_MIN):
    """Kayit olmayan dakikalari isaretler: en az min_run dakika ust uste 0 istek.
    NASA kaydinda 28-31 Temmuz ve 1-3 Agustos arasi boyle bosluklar var (deney 3).
    Temmuz'un ilk 13 gununde bosluk yok; deney 1 ve 2 bu degisiklikten etkilenmez."""
    mask = [False] * len(values)
    i = 0
    while i < len(values):
        if values[i] == 0:
            j = i
            while j < len(values) and values[j] == 0:
                j += 1
            if j - i >= min_run:
                mask[i:j] = [True] * (j - i)
            i = j
        else:
            i += 1
    return mask


def complete_days(minutes, values):
    """Kaydi 60 dakikadan fazla eksik olan gunleri veriden tamamen cikarir (deney 3).
    NASA kaydinda bunlar 28 Temmuz - 3 Agustos arasindaki 7 gundur; geriye 55 tam gun kalir.
    Butun gunler cikarildigi icin gunun dakikasi (mevsim sirasi) kaymaz. Kalan kisa bosluklar
    (13 Agustos'ta 32 dk) maskede kalir: model o dakikalarda ogrenmez.
    Deney 1 ve 2'nin kullandigi 1-13 Temmuz'da eksik gun yok; onlarin sonuclari degismez."""
    mask = missing_mask(values)
    km, kv, kmask, dropped = [], [], [], []
    for d in range(0, len(values), SEASON):
        if sum(mask[d:d + SEASON]) > MAX_MISSING_PER_DAY:
            dropped.append(minutes[d][:10])
            continue
        km += minutes[d:d + SEASON]
        kv += values[d:d + SEASON]
        kmask += mask[d:d + SEASON]
    return km, kv, kmask, dropped


class HoltWinters:
    def __init__(self, alpha, beta, gamma, first_day):
        self.alpha, self.beta, self.gamma = alpha, beta, gamma
        self.level = sum(first_day) / SEASON
        self.trend = 0.0
        self.season = [x - self.level for x in first_day]
        self.t = SEASON  # su ana kadar gorulen olcum sayisi

    def update(self, x, missing=False):
        i = self.t % SEASON
        if missing:  # kayit yok: model sadece zamani ilerletir, ogrenmez
            self.level += self.trend
            self.t += 1
            return
        old_level = self.level
        self.level = self.alpha * (x - self.season[i]) + (1 - self.alpha) * (self.level + self.trend)
        self.trend = self.beta * (self.level - old_level) + (1 - self.beta) * self.trend
        self.season[i] = self.gamma * (x - self.level) + (1 - self.gamma) * self.season[i]
        self.t += 1

    def forecast(self, h):
        """h adim sonrasinin tahmini (eksi cikarsa 0)."""
        i = (self.t + h - 1) % SEASON
        return max(0.0, self.level + h * self.trend + self.season[i])


def mae(series, alpha, beta, gamma, h, start, mask=None):
    """series[start:] uzerinde h adim sonrasi tahminlerin ortalama mutlak hatasi.
    mask verilirse kayit olmayan dakikalar hataya girmez ve modeli guncellemez."""
    mask = mask or [False] * len(series)
    model = HoltWinters(alpha, beta, gamma, series[:SEASON])
    errors = []
    for t in range(SEASON, len(series)):
        if t >= start and t + h - 1 < len(series) and not mask[t + h - 1]:
            errors.append(abs(model.forecast(h) - series[t + h - 1]))
        model.update(series[t], mask[t])
    return sum(errors) / len(errors)


def fit(series, h, mask=None):
    """Kucuk bir izgarada en dusuk hatayi veren alpha, beta, gamma degerlerini bulur."""
    best = None
    for alpha in (0.1, 0.3, 0.5, 0.7, 0.9):
        for beta in (0.0, 0.01, 0.05, 0.1):
            for gamma in (0.05, 0.1, 0.3):
                err = mae(series, alpha, beta, gamma, h, start=2 * SEASON, mask=mask)
                if best is None or err < best[0]:
                    best = (err, alpha, beta, gamma)
    return best
