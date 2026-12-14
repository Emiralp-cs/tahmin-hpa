"""Deney sonuclarini ozetler: her kosu icin SLO ihlali, p95 ve pod-dakika;
her yontem icin ortalama. Ayrica Y1-1 ve Y2-1 icin pod sayisi grafigi cizer.

Kullanim: python3 analysis/analyze.py
Cikti:    analysis/results.md, analysis/pods.png (matplotlib kuruluysa)
"""

import csv
import glob
import json
import os
import statistics

STEP = json.load(open("config.json"))["step_seconds"]
runs = {}
for path in sorted(glob.glob("experiments/results/*.json")):
    name = os.path.basename(path)[:-5]  # ornek: Y2-1
    m = json.load(open(path))["metrics"]
    pods = [int(r["pods"]) for r in csv.DictReader(open(path[:-5] + ".csv"))]
    runs[name] = {
        "slo": m["slo_violation"]["values"]["rate"] * 100,
        "p95": m["http_req_duration"]["values"]["p(95)"],
        "pod_min": sum(pods) * STEP / 60,
        "pods": pods,
    }

lines = ["| Kosu | SLO ihlali (%) | p95 (ms) | Pod-dakika |", "| --- | --- | --- | --- |"]
for name, r in runs.items():
    lines.append(f"| {name} | {r['slo']:.2f} | {r['p95']:.1f} | {r['pod_min']:.1f} |")
for method in ("Y1", "Y2", "Y3"):
    rs = [r for n, r in runs.items() if n.startswith(method)]
    if len(rs) >= 2:
        def mean_sd(key):
            vals = [r[key] for r in rs]
            return f"{statistics.mean(vals):.2f} ± {statistics.stdev(vals):.2f}"
        lines.append(f"| **{method} ortalama** | {mean_sd('slo')} | {mean_sd('p95')} | {mean_sd('pod_min')} |")

open("analysis/results.md", "w").write("\n".join(lines) + "\n")
print("\n".join(lines))

try:
    import matplotlib.pyplot as plt
except ImportError:
    print("matplotlib yok, grafik atlandi")
else:
    stages = json.load(open("loadgen/stages.json"))
    fig, ax = plt.subplots(figsize=(9, 4))
    for name in ("Y1-1", "Y2-1", "Y3-1"):
        if name in runs:
            p = runs[name]["pods"]
            ax.step([i * STEP / 60 for i in range(len(p))], p, where="post", label=f"{name} pod sayisi")
    ax2 = ax.twinx()
    ax2.plot([i * STEP / 60 for i in range(len(stages))], [s["target"] for s in stages], color="gray", alpha=0.5, label="yuk (istek/sn)")
    ax.set_xlabel("dakika")
    ax.set_ylabel("hazir pod")
    ax2.set_ylabel("istek/sn")
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig("analysis/pods.png", dpi=150)
    print("yazildi: analysis/pods.png")
