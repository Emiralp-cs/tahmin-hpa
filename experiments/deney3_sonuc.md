# Deney 3 sonuçları (25-26 Aralık 2026)

Ön kayıt: [deney3_plan.md](deney3_plan.md). Ham veri: [results3](results3). Koşu tablosu: [deney3_kosular.csv](deney3_kosular.csv).

![Deney 3 sonuçları](deney3_sonuc.png)

a ve b: her nokta bir koşu, yatay çizgi ortalama. p değerleri Holm düzeltmesinden sonra. c: hazır pod sayısının 8 koşu ortalaması, arkada oynatılan yük.

## Kısaca

Deney 2 başka bir günün trafiğiyle ve daha çok tekrarla yinelendi: 30 Ağustos 1995 05:45-09:14, yöntem başına 8 koşu. Model bu kez verinin ilk %80'inden (44 gün) öğrendi ve bu günü eğitimde görmedi.

- **Y2 (HPA + Holt-Winters), Y1'e (yalnız HPA) göre SLO ihlalini %48 azalttı:** %3,60 yerine %1,86, p = 0,014.
- **En düşük ihlali Y3 (HPA + son değer) yaptı:** %0,69. Y2 ile farkı anlamlı (p = 0,014).
- **Maliyet:** Y2 %7,6, Y3 %11,7 daha fazla pod-dakika kullandı.

## Geçerlilik

- 24 koşunun hepsi tamamlandı, hiçbiri tekrarlanmadı ya da atılmadı. Her CSV 211 satır (en az 200 isteniyordu).
- Gönderilemeyen istek en çok %0,18 (Y1-5). Bunlar `slo_d` ölçütünde ihlal sayıldı, sonuç değişmedi.
- Cevapsız kalan ya da hata dönen istek: 24 koşuda toplam 113.
- 22 koşu ölçüme 3 hazır pod'la, 2 koşu (Y3-3 ve Y1-6) 4 pod'la başladı.

## Koşular

| Koşu | SLO % | slo_d % | p95 ms | p99 ms | pod-dk | gönderilemeyen | başlangıç pod |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Y1-1 | 2,80 | 2,90 | 42,0 | 295,1 | 252,75 | 1938 | 3 |
| Y2-1 | 0,93 | 0,94 | 41,4 | 95,7 | 264,25 | 320 | 3 |
| Y3-1 | 1,49 | 1,49 | 42,4 | 121,2 | 285,50 | 142 | 3 |
| Y1-2 | 2,66 | 2,72 | 45,6 | 230,4 | 257,50 | 1109 | 3 |
| Y2-2 | 0,89 | 0,90 | 41,9 | 95,2 | 291,75 | 165 | 3 |
| Y3-2 | 0,28 | 0,28 | 2,4 | 54,4 | 281,50 | 137 | 3 |
| Y1-3 | 4,32 | 4,49 | 87,0 | 299,4 | 271,50 | 3453 | 3 |
| Y2-3 | 2,31 | 2,32 | 59,5 | 155,8 | 290,50 | 227 | 3 |
| Y3-3 | 0,48 | 0,49 | 41,4 | 81,1 | 322,50 | 113 | 4 |
| Y1-4 | 2,21 | 2,24 | 42,3 | 189,0 | 249,00 | 618 | 3 |
| Y2-4 | 2,37 | 2,39 | 60,3 | 165,8 | 287,75 | 335 | 3 |
| Y3-4 | 0,35 | 0,36 | 31,0 | 74,9 | 294,25 | 135 | 3 |
| Y1-5 | 3,61 | 3,79 | 71,5 | 327,6 | 266,25 | 3530 | 3 |
| Y2-5 | 0,74 | 0,74 | 41,8 | 90,1 | 287,25 | 131 | 3 |
| Y3-5 | 0,69 | 0,70 | 41,3 | 87,6 | 290,50 | 149 | 3 |
| Y1-6 | 2,89 | 2,90 | 70,9 | 173,7 | 290,00 | 195 | 4 |
| Y2-6 | 3,12 | 3,13 | 70,8 | 177,1 | 292,00 | 208 | 3 |
| Y3-6 | 0,39 | 0,40 | 30,4 | 72,3 | 280,75 | 139 | 3 |
| Y1-7 | 6,27 | 6,42 | 135,0 | 434,7 | 268,00 | 3151 | 3 |
| Y2-7 | 1,42 | 1,45 | 41,4 | 130,2 | 273,25 | 526 | 3 |
| Y3-7 | 0,67 | 0,68 | 41,5 | 86,6 | 289,50 | 144 | 3 |
| Y1-8 | 4,00 | 4,08 | 72,9 | 376,7 | 258,25 | 1587 | 3 |
| Y2-8 | 3,07 | 3,22 | 42,4 | 299,1 | 287,25 | 2829 | 3 |
| Y3-8 | 1,17 | 1,18 | 41,9 | 107,9 | 315,00 | 142 | 3 |

## Yöntem özeti (8 koşu, ortalama / medyan / std)

| Ölçüt | Y1 | Y2 | Y3 |
| --- | --- | --- | --- |
| SLO ihlali % | 3,60 / 3,25 / 1,30 | 1,86 / 1,86 / 0,98 | 0,69 / 0,58 / 0,43 |
| p95 ms | 70,91 / 71,20 / 30,86 | 49,92 / 42,17 / 11,74 | 34,03 / 41,33 / 13,72 |
| p99 ms | 290,83 / 297,22 / 90,43 | 151,15 / 143,03 / 68,85 | 85,75 / 83,84 / 20,88 |
| pod-dakika | 264,16 / 262,25 / 12,98 | 284,25 / 287,50 / 10,05 | 294,94 / 290,00 / 15,51 |
| slo_d % | 3,69 / 3,34 / 1,34 | 1,89 / 1,88 / 1,01 | 0,70 / 0,58 / 0,43 |

## Testler

İki yönlü kesin permütasyon testi (8'e 8, 12.870 ayrım). Holm düzeltmesi yalnız SLO ihlalinde. Son sütun Mann-Whitney ile çapraz kontrol.

| Ölçüt | Çift | Ortalama farkı | p | p (Holm) | p (MW) |
| --- | --- | --- | --- | --- | --- |
| SLO ihlali % | Y1-Y2 | 1,74 | 0,007 | 0,014 | 0,021 |
| SLO ihlali % | Y1-Y3 | 2,91 | <0,001 | <0,001 | <0,001 |
| SLO ihlali % | Y2-Y3 | 1,17 | 0,009 | 0,014 | 0,007 |
| p95 ms | Y1-Y2 | 20,98 | 0,074 |  | 0,031 |
| p95 ms | Y1-Y3 | 36,87 | <0,001 |  | <0,001 |
| p95 ms | Y2-Y3 | 15,89 | 0,016 |  | 0,040 |
| p99 ms | Y1-Y2 | 139,68 | 0,004 |  | 0,003 |
| p99 ms | Y1-Y3 | 205,08 | <0,001 |  | <0,001 |
| p99 ms | Y2-Y3 | 65,40 | 0,008 |  | 0,005 |
| pod-dakika | Y1-Y2 | -20,09 | 0,007 |  | 0,014 |
| pod-dakika | Y1-Y3 | -30,78 | <0,001 |  | 0,002 |
| pod-dakika | Y2-Y3 | -10,69 | 0,141 |  | 0,400 |
| slo_d % | Y1-Y2 | 1,81 | 0,007 |  | 0,021 |
| slo_d % | Y1-Y3 | 3,00 | <0,001 |  | <0,001 |
| slo_d % | Y2-Y3 | 1,19 | 0,009 |  | 0,007 |

## Hipotezler

- **H1 (ana) desteklendi:** Y2, Y1'den az ihlal yaptı (p = 0,014).
- **H2 desteklendi:** Y3, Y1'den az ihlal yaptı (p < 0,001).
- **H3 desteklendi:** Y2 ile Y3 farklı (p = 0,014), Y3 daha iyi.
- **H4 desteklendi:** Y2 (p = 0,007) ve Y3 (p < 0,001), Y1'den pahalı. Y2 ile Y3 arasındaki maliyet farkı anlamlı değil (p = 0,141).

## Y3 neden daha iyi çıktı?

Muhtemel neden güvenlik payı. Kural, tahmine son 5 dakikanın ortalama hatasını ekliyor. Son değer daha çok yanıldığı için payı da büyük oldu: koşularda ortalama 144 istek/sn, Y2'de 113. Alt sınır da ortalama 5,8 pod oldu, Y2'de 5,5. Bu inceleme ön kayıtta yoktu, sonuçlar görüldükten sonra yapıldı.

## Sınırlar

- Kazancın Holt-Winters'tan geldiği söylenemez: aynı kural en basit tahminle bu günde daha iyi sonuç verdi.
- Tek makine (Mac üzerinde kind), zamanda sıkıştırılmış kayıt, CPU'dan hesaplanan yük.
- Her tekrarda sıra aynı (Y1, Y2, Y3); saat ve arka plan etkisi tamamen dışlanamaz.
- HPA hedefini düşürmek gibi daha basit çözümler denenmedi.
