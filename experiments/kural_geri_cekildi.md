# Gecersiz kosu kurali geri cekildi (Y1-4 tekrarindan sonra yazildi)

- Kural, "receiving p95 otomatik olceklemeden bagimsizdir, sadece istemci veya ag sorununu gosterir"
  varsayimina dayaniyordu. Bu varsayim yanlis cikti:
  1. 17 kosuda receiving p95 ile SLO ihlali birlikte artiyor (Spearman rho = 0,71, p = 0,001);
     sunucudaki bekleme suresi (waiting p95) ile de (rho = 0,80, p < 0,001).
  2. Servis basliklari ve govdeyi iki ayri yazmada gonderiyor (end_headers ve wfile.write).
     Ayri bir yerel deneyde (200m CPU sinirli cgroup, ayni server.py) baslik ile govde yazimi
     arasindaki sure, CPU kisilmasi yokken p99 ~0,1 ms; kisilma basladiginda p99 85-100 ms oldu.
     Yani receiving suresi sunucu yukunden etkileniyor ve yonteme bagli olabilir.
- Kural uygulanmaya devam etseydi en cok zorlanan kosular atilip tekrarlanacakti
  (isaretlenen 3 kosunun 2'si Y1). Bu, sonuclari yanli hale getirebilirdi.
- Karar: Kural geri cekildi, baska tekrar yapilmayacak.
  Ana analiz: planlanan 15 kosunun ilk calistirmalari (Y3-1 ve Y1-4 orijinalleri experiments/anomali/ altinda).
  Duyarlilik analizi: tekrar kosulari ile (experiments/results/). Iki analiz de raporda verilecek.
