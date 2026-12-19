# Canli demo

Kontrol katmaninin (Y2) calisirken ne yaptigini yaklasik 4 dakikada gosterir: yuk artarken
HPA'nin alt sinirini (minReplicas) once yukseltir, yeni pod'lar 120 saniyede acilir.
Deney kodu ve sonuclari degismez; demo, gereken dosyalarin kopyalariyla `demo/calisma/` altinda calisir.

Bu tek bir kosudur, istatistiksel karsilastirma degildir. Sonuc icin: `experiments/deney2_sonuc.md`.

## Sure
- `demo/hazirla.sh`: yaklasik 4,5 dk. Kumeyi sifirlar, baslangic yukune yetecek pod'lari ayni anda
  acar, isinma yukunu arkada baslatir, sonra alt siniri kaldirip HPA'nin kendi pod sayisina
  inmesini bekler ve "hazir" yazar. Isinma 1 saat surer.
- `demo/basla.sh`: 4 dk 15 sn (17 adim; kayitta 13 Temmuz 1995, 08:18-08:34). Yuk 08:21-08:23
  civarinda artar; yeni pod 2 dk sonra hazir olur, pencere bunu gosterecek kadar uzundur.

Deneydeki 8 dakikalik isinma yerine burada baslangic pod'lari hazirlikta birlikte acilir;
demo yalnizca mekanizmayi gosterir, olcum icin degildir.

## Adimlar
1. Docker Desktop acik olsun, `kubectl get nodes` Ready gostersin.
2. Sunum baslamadan once: `demo/hazirla.sh`, "hazir" yazana kadar bekle.
3. Demo aninda iki sekme:
   - sol: `demo/basla.sh`
   - sag: `kubectl get hpa web -w` (MINPODS ve REPLICAS sutunlari)
4. Bitince: `demo/temizle.sh`

Durdurmak icin sol sekmede Control + C. Kontrol betigi minReplicas'i 1'e geri alir.

## Ekranda ne var
Her 15 saniyede bir satir (kayittaki 1 dakika):

    saat    yuk  tahmin  min  hazir   pod
    08:17    900    610    6      5   #####+

- yuk ve tahmin: istek/sn
- min: kontrol katmaninin koydugu alt sinir (minReplicas)
- `#`: hazir pod, `+`: istenmis ama henuz acilmamis pod (acilis 120 sn)

## Secenekler
- Karsilastirma icin yalniz HPA: `demo/basla.sh Y1` (betik sadece izler). Iki demo arasinda `demo/hazirla.sh` tekrar calistirilir.
- Baska bir pencere: `demo/hazirla.sh 09:30 09:46`

## Yedek
Provada ekran kaydi al (QuickTime Player, Dosya > Yeni Ekran Kaydi). Canli demo aksarsa kaydi goster.
