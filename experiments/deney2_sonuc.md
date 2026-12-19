# Deney 2 sonuclari (19 Aralik 2026)

On kayit: experiments/deney2_plan.md. Ham veri: experiments/results2. Kosu tablosu: experiments/deney2_kosular.csv.
Grafik: experiments/deney2_sonuc.png. Ayni sayilar analysis/analyze.py ile de elde edildi.

## Gecerlilik (on kayittaki teknik kurallar)

- 15 kosunun hepsinde JSON ve CSV var; her CSV 211 satir (en az 200 isteniyordu).
- Her kosuda gonderilen + dusen istek = 2.281.019; en buyuk sapma %0.023 (Y1-4), sinir %0,1.
- Basarisiz istek (durum 200 degil): 0. Tekrar edilen kosu yok.

## Kosu sonuclari

| Kosu | SLO % | slo_d % | sabah % | firlatma % | p95 ms | p99 ms | pod-dk | dusen | baslangic pod | baslangic CPU/pod % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Y1-1 | 10.91 | 10.91 | 11.86 | 9.13 | 189.5 | 393.8 | 312.75 | 204 | 2 | 53.5 |
| Y2-1 | 3.65 | 3.66 | 3.00 | 4.86 | 79.5 | 208.9 | 317.50 | 246 | 2 | 55.5 |
| Y3-1 | 4.91 | 4.92 | 5.93 | 3.02 | 98.4 | 229.9 | 371.50 | 177 | 2 | 56.8 |
| Y1-2 | 5.24 | 5.25 | 5.50 | 4.76 | 105.6 | 284.6 | 301.25 | 302 | 2 | 52.2 |
| Y2-2 | 6.68 | 6.69 | 8.19 | 3.86 | 126.9 | 254.5 | 332.75 | 206 | 2 | 56.0 |
| Y3-2 | 0.93 | 0.93 | 1.15 | 0.51 | 11.7 | 94.4 | 324.50 | 152 | 2 | 56.0 |
| Y1-3 | 7.62 | 7.64 | 8.24 | 6.47 | 146.4 | 327.9 | 295.50 | 293 | 2 | 55.8 |
| Y2-3 | 2.47 | 2.48 | 3.40 | 0.74 | 49.8 | 153.5 | 321.75 | 238 | 2 | 50.0 |
| Y3-3 | 9.60 | 9.61 | 9.53 | 9.74 | 176.2 | 340.2 | 338.25 | 205 | 2 | 56.2 |
| Y1-4 | 12.08 | 12.10 | 10.80 | 14.49 | 274.2 | 665.7 | 307.75 | 524 | 2 | 56.5 |
| Y2-4 | 3.85 | 3.85 | 4.36 | 2.88 | 82.1 | 185.5 | 316.25 | 143 | 2 | 56.0 |
| Y3-4 | 5.26 | 5.27 | 6.15 | 3.61 | 104.7 | 231.3 | 340.75 | 184 | 2 | 55.2 |
| Y1-5 | 12.54 | 12.55 | 13.95 | 9.91 | 217.0 | 421.5 | 285.00 | 261 | 2 | 56.8 |
| Y2-5 | 1.64 | 1.65 | 1.67 | 1.60 | 53.7 | 127.4 | 314.75 | 174 | 4 | 27.6 |
| Y3-5 | 6.30 | 6.30 | 6.47 | 5.97 | 119.9 | 260.8 | 345.50 | 169 | 2 | 51.0 |

## Yontem ozeti (5 kosu, ortalama / medyan / std)

| Olcut | Y1 | Y2 | Y3 |
| --- | --- | --- | --- |
| slo | 9.68 / 10.91 / 3.14 | 3.66 / 3.65 / 1.91 | 5.40 / 5.26 / 3.11 |
| p95 | 186.57 / 189.53 / 64.75 | 78.41 / 79.54 / 30.79 | 102.18 / 104.66 / 59.17 |
| p99 | 418.70 / 393.82 / 148.21 | 185.96 / 185.53 / 49.28 | 231.33 / 231.32 / 88.73 |
| pod_dk | 300.45 / 301.25 / 10.82 | 320.60 / 317.50 / 7.27 | 344.10 / 340.75 / 17.19 |
| sabah | 10.07 / 10.80 / 3.28 | 4.12 / 3.40 / 2.47 | 5.85 / 6.15 / 3.01 |
| firlatma | 8.95 / 9.13 / 3.72 | 2.79 / 2.88 / 1.66 | 4.57 / 3.61 / 3.48 |
| slo_d | 9.69 / 10.91 / 3.14 | 3.67 / 3.66 / 1.91 | 5.41 / 5.27 / 3.11 |

## Testler (iki yonlu kesin permutasyon, 5'e 5, 252 bolunme; Holm yalniz SLO'da; MW = Mann-Whitney capraz kontrol)

| Olcut | Cift | Ortalama farki | p | p (Holm) | p (MW) |
| --- | --- | --- | --- | --- | --- |
| slo | Y1-Y2 | 6.02 | 0.0159 | 0.0476 | 0.0159 |
| slo | Y1-Y3 | 4.28 | 0.0635 | 0.1270 | 0.0952 |
| slo | Y2-Y3 | -1.74 | 0.3254 | 0.3254 | 0.4206 |
| p95 | Y1-Y2 | 108.16 | 0.0159 |  | 0.0159 |
| p95 | Y1-Y3 | 84.39 | 0.0635 |  | 0.0556 |
| p95 | Y2-Y3 | -23.77 | 0.4762 |  | 0.4206 |
| p99 | Y1-Y2 | 232.74 | 0.0079 |  | 0.0079 |
| p99 | Y1-Y3 | 187.38 | 0.0238 |  | 0.0317 |
| p99 | Y2-Y3 | -45.37 | 0.3651 |  | 0.3095 |
| pod_dk | Y1-Y2 | -20.15 | 0.0079 |  | 0.0079 |
| pod_dk | Y1-Y3 | -43.65 | 0.0079 |  | 0.0079 |
| pod_dk | Y2-Y3 | -23.50 | 0.0159 |  | 0.0159 |
| sabah | Y1-Y2 | 5.95 | 0.0159 |  | 0.0159 |
| sabah | Y1-Y3 | 4.22 | 0.0714 |  | 0.1508 |
| sabah | Y2-Y3 | -1.72 | 0.3492 |  | 0.4206 |
| firlatma | Y1-Y2 | 6.17 | 0.0159 |  | 0.0159 |
| firlatma | Y1-Y3 | 4.38 | 0.0873 |  | 0.0952 |
| firlatma | Y2-Y3 | -1.78 | 0.3651 |  | 0.5476 |
| slo_d | Y1-Y2 | 6.03 | 0.0159 |  | 0.0159 |
| slo_d | Y1-Y3 | 4.28 | 0.0635 |  | 0.0952 |
| slo_d | Y2-Y3 | -1.74 | 0.3254 |  | 0.4206 |

## Hipotezler

- H1 (ana) DESTEKLENDI: Y2'nin SLO ihlali Y1'den dusuk (3.66 % / 9.68 %, goreli %62.2 azalma); p = 0.0159, Holm sonrasi 0.0476 < 0,05. Esige yakin.
- H2 DESTEKLENMEDI: Y3 ile Y1 farki ayni yonde (5.40 % / 9.68 %) ama Holm sonrasi p = 0.1270.
- H3 DESTEKLENMEDI: Y2 ile Y3 arasinda fark gosterilemedi (p = 0.3254). Holt-Winters'in 'son deger'e gore ek katkisi bu deneyle gosterilemiyor.
- H4 DESTEKLENDI: pod-dakika Y1 300.45, Y2 320.60 (+%6.7), Y3 344.10 (+%14.5); Y1-Y2 ve Y1-Y3 p = 0.0079.
- H5 (kesif): Y2 < Y1 hem sabah (p = 0.0159) hem firlatma (p = 0.0159) bolumunde.
- Duyarlilik (slo_d, dusen istekler ihlal sayilinca): ayni sonuc, Y1-Y2 p = 0.0159.

## Uygulama notlari

- 18 Aralik: Mac yazilim guncellemesiyle yeniden basladi. Ilk ana baslatma, kume yeni acilmisken ve Mac yogunken (yuk ortalamasi 14,9) olcum baslamadan durduruldu; yarim klasor experiments/iptal_results2_18aralik.
- 12:45'te Spotlight dizinlemesi kapatildi (mdutil -a -i off); 15 kosunun hepsi bu durumda calisti. Kosular 18 Aralik 12:56'da basladi, son olcum 19 Aralik 03:42'de basladi.
- Y2-5 olcume 4 hazir pod ile basladi (pod basina CPU %27.6); diger 14 kosu 2 pod ile (%50.0-56.8). Bu, kontrol betigi baslamadan onceki isinmadan geliyor (yonteme bagli degil). On kayit geregi analize dahil.
- Kesif amacli kontrol (on kayitta yok): Y2-5 cikarilinca Y1-Y2 farki ayni yonde (Y2 ort. 4.16 %) ve duzeltmesiz p = 0.0317 (126 bolunme); uc cift icin duzeltilince esigi gecmez. H1 sonucu bu kosuya duyarli.

## Sinirlar

- Yontem basina 5 kosu; ana sonuc esige yakin (Holm sonrasi 0,048).
- Her tekrarda sira sabit (Y1, Y2, Y3); kume her kosuda sifirlaniyor ama saat ve arka plan etkisi tamamen dislanamaz.
- Tek makine (Mac uzerinde kind), zaman sikistirilmis iz (1 dakika = 15 sn), CPU'dan turetilen yuk.
- 120 sn acilis gecikmesi bilerek secildi (deney 1'de 30 sn ile fark gorulmemisti); sonuc yavas acilan uygulamalar icin gecerli.
