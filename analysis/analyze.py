"""Deney sonuclarini ozetler ve yontemleri karsilastirir.

Her kosu icin: SLO ihlali, p95, p99, pod-dakika (ve varsa sabah/firlatma fazlari).
Duyarlilik olcutu slo_d: k6'nin gonderemedigi (dusen) istekler de ihlal sayilir.
Her yontem icin: ortalama, medyan, standart sapma.
Her yontem cifti icin: iki yonlu exact permutasyon testi (5'e 5'te 252 olasi bolunme).
SLO ihlalinde uc cift icin Holm duzeltmesi uygulanir.

Kullanim:
  python3 analysis/analyze.py experiments/results2
  python3 analysis/analyze.py experiments/results experiments/anomali
    (ikinci klasor verilirse ana analizde oradaki kosular ilk calistirma olarak kullanilir,
     ayrica tekrar kosulariyla bir duyarlilik analizi yapilir; deney 1 icin)
Cikti: <sonuc klasoru>/ozet.md ve matplotlib kuruluysa <sonuc klasoru>/pods.png
"""

import csv
import glob
import itertools
import json
import os
import statistics
import sys

METHODS = ("Y1", "Y2", "Y3")
STEP = json.load(open("config.json"))["step_seconds"]


def load_run(base):
    """Bir kosunun JSON (k6) ve CSV (kontrol betigi) dosyalarini okur."""
    m = json.load(open(base + ".json"))["metrics"]
    rows = list(csv.DictReader(open(base + ".csv")))
    pods = [int(r["pods"]) for r in rows]
    slo = m["slo_violation"]["values"]
    dusen = m.get("dropped_iterations", {}).get("values", {}).get("count", 0)
    run = {
        "slo": slo["rate"] * 100,
        "slo_d": (slo["passes"] + dusen) / (slo["passes"] + slo["fails"] + dusen) * 100,
        "dusen": dusen,
        "p95": m["http_req_duration"]["values"]["p(95)"],
        "p99": m["http_req_duration"]["values"]["p(99)"],
        "pod_dk": sum(pods) * STEP / 60,
        "pods": pods,
    }
    for faz in ("sabah", "firlatma"):
        if f"slo_{faz}" in m:
            run[faz] = m[f"slo_{faz}"]["values"]["rate"] * 100
    return run


def perm_p(a, b):
    """Iki yonlu exact permutasyon testi: ortalama farki en az bu kadar olan bolunmelerin orani."""
    pooled, n = a + b, len(a)
    observed = abs(statistics.mean(a) - statistics.mean(b))
    hits = total = 0
    for idx in itertools.combinations(range(len(pooled)), n):
        x = [pooled[i] for i in idx]
        y = [pooled[i] for i in range(len(pooled)) if i not in idx]
        total += 1
        hits += abs(statistics.mean(x) - statistics.mean(y)) >= observed - 1e-12
    return hits / total


def holm(pvals):
    """Holm duzeltmesi: kucukten buyuge sirala, (m - sira) ile carp, artan tut."""
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adjusted, running = [0.0] * len(pvals), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, pvals[i] * (len(pvals) - rank)))
        adjusted[i] = running
    return adjusted


def report(title, runs):
    keys = ["slo", "p95", "p99", "pod_dk"] + [f for f in ("sabah", "firlatma") if all(f in r for r in runs.values())]
    keys.append("slo_d")
    cols = keys + ["dusen"]
    lines = [f"## {title}", "", "| Kosu | " + " | ".join(cols) + " |", "|" + " --- |" * (len(cols) + 1)]
    for name in sorted(runs):
        lines.append(f"| {name} | " + " | ".join(f"{runs[name][k]:.2f}" for k in keys) + f" | {runs[name]['dusen']} |")
    lines += ["", "| Yontem | Olcut | Ortalama | Medyan | Std |", "| --- | --- | --- | --- | --- |"]
    groups = {mt: [r for n, r in sorted(runs.items()) if n.startswith(mt + "-")] for mt in METHODS}
    for mt in METHODS:
        for k in keys:
            v = [r[k] for r in groups[mt]]
            if len(v) >= 2:
                lines.append(f"| {mt} | {k} | {statistics.mean(v):.2f} | {statistics.median(v):.2f} | {statistics.stdev(v):.2f} |")
    pairs = [("Y1", "Y2"), ("Y1", "Y3"), ("Y2", "Y3")]
    lines += ["", "| Olcut | Cift | p (permutasyon) | p (Holm, sadece SLO) |", "| --- | --- | --- | --- |"]
    for k in keys:
        ps = [perm_p([r[k] for r in groups[a]], [r[k] for r in groups[b]]) for a, b in pairs]
        adj = holm(ps) if k == "slo" else [None] * 3
        for (a, b), p, q in zip(pairs, ps, adj):
            lines.append(f"| {k} | {a}-{b} | {p:.3f} | {'' if q is None else f'{q:.3f}'} |")
    return lines, groups


def main():
    results_dir = sys.argv[1] if len(sys.argv) > 1 else "experiments/results"
    first_dir = sys.argv[2] if len(sys.argv) > 2 else None
    runs = {os.path.basename(p)[:-5]: load_run(p[:-5]) for p in sorted(glob.glob(f"{results_dir}/Y*-*.json"))}
    out = [f"# Ozet: {results_dir}", ""]
    if first_dir:
        first = {os.path.basename(p)[:-5]: load_run(p[:-5]) for p in sorted(glob.glob(f"{first_dir}/Y*-*.json"))}
        lines, groups = report("Ana analiz (planlanan ilk kosular)", {**runs, **first})
        out += lines + [""]
        lines, _ = report("Duyarlilik analizi (tekrar kosulariyla)", runs)
        out += lines
    else:
        lines, groups = report("Analiz", runs)
        out += lines
    text = "\n".join(out) + "\n"
    open(f"{results_dir}/ozet.md", "w").write(text)
    print(text)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib yok, grafik atlandi")
        return
    stages = json.load(open("loadgen/stages.json"))
    fig, ax = plt.subplots(figsize=(9, 4))
    for mt in METHODS:
        series = [r["pods"] for r in groups[mt]]
        if series:
            n = min(len(s) for s in series)
            mean = [statistics.mean(s[i] for s in series) for i in range(n)]
            ax.step([i * STEP / 60 for i in range(n)], mean, where="post", label=f"{mt} ortalama pod")
    ax2 = ax.twinx()
    ax2.plot([i * STEP / 60 for i in range(len(stages))], [s["target"] for s in stages], color="gray", alpha=0.4, label="yuk")
    ax.set_xlabel("dakika")
    ax.set_ylabel("hazir pod (kosularin ortalamasi)")
    ax2.set_ylabel("istek/sn")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(f"{results_dir}/pods.png", dpi=150)
    print(f"yazildi: {results_dir}/pods.png")


if __name__ == "__main__":
    main()
