"""NASA erisim kayitlarini dakikalik istek sayisina cevirir.

Kullanim: python3 data/prepare_nasa.py
Girdi:    data/raw/NASA_access_log_Jul95.gz, data/raw/NASA_access_log_Aug95.gz
Cikti:    data/nasa_minutely.csv  (minute,requests), istek olmayan dakikalar 0
"""

import csv
import gzip
import re
from collections import Counter
from datetime import datetime, timedelta

FILES = ["data/raw/NASA_access_log_Jul95.gz", "data/raw/NASA_access_log_Aug95.gz"]
OUT = "data/nasa_minutely.csv"
STAMP = re.compile(r"\[(\d{2}/\w{3}/\d{4}:\d{2}:\d{2})")  # ornek: [01/Jul/1995:00:00:01

counts = Counter()
for path in FILES:
    with gzip.open(path, "rt", encoding="latin-1") as f:
        for line in f:
            m = STAMP.search(line)
            if m:
                counts[datetime.strptime(m.group(1), "%d/%b/%Y:%H:%M")] += 1

t, end = min(counts), max(counts)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["minute", "requests"])
    while t <= end:
        w.writerow([t.strftime("%Y-%m-%d %H:%M"), counts[t]])
        t += timedelta(minutes=1)

print("toplam istek:", sum(counts.values()))
print("yazildi:", OUT)
