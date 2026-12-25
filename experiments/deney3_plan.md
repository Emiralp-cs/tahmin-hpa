# Deney 3 on kaydi (kosulardan once yazildi, 21 Aralik 2026)

## Neden
Danisman geri bildirimi (21 Aralik 2026): egitim verisi verinin kucuk bir kismiydi (1-12 Temmuz,
89.280 dakikanin 17.280'i) ve test tek bir sabahti. Deney 3'te veri zamana gore %80 egitim,
%20 test olarak bolunur ve canli deney test kismindan secilen bir pencerede tekrarlanir.

## Soru
Deney 2 ile ayni: pod'lar yavas acildiginda (120 sn), alt siniri onceden yukselten kontrol katmani
(Y2, Y3) HPA'ya (Y1) gore SLO ihlalini azaltiyor mu? Ikincil: Holt-Winters (Y2), ayni kuralin
"son deger" ile calisan haline (Y3) gore ek fayda sagliyor mu?

## Deney 2'den farklar (ayarlar: config_deney3.json)
- Eksik gunler veriden cikarildi: en az 30 dakika ust uste 0 istek "kayit yok" sayilir; kaydi
  60 dakikadan fazla eksik olan gun tamamen cikarilir (forecast/hw.py, complete_days).
  Cikarilan 7 gun: 28, 29, 30, 31 Temmuz ve 1, 2, 3 Agustos (bu gunlerde 102.505 istek vardi).
  Kalan: 55 tam gun, 79.200 dk, 3.359.107 istek. 13 Agustos'taki 32 dakikalik bosluk gunun icinde
  kalir; model o dakikalarda ogrenmez. Butun gunler cikarildigi icin gunun dakikasi kaymaz.
  Temmuz'un ilk 13 gununde eksik gun yok, deney 1 ve 2'nin sonuclari ve parametreleri degismez
  (kontrol edildi: forecast/train.py deney 2 icin ayni degerleri verir).
- Bolme (tam gunler uzerinden, zamana gore): egitim 44 gun (1 Temmuz - 20 Agustos, eksik 7 gun
  haric; 63.360 dk, %80), test 11 gun (21-31 Agustos; 15.840 dk, %20).
- Holt-Winters parametreleri egitim kisminda ayni izgarayla yeniden ogrenildi:
  alpha = 0,1, beta = 0, gamma = 0,1 (deney 2'de gamma = 0,3). forecast/hw_params_deney3.json.
- Pencere: 31 Agustos 1995 09:45-13:14 (210 dk). Secim kurali (kosulardan ve sonuclardan once):
  test kismindaki, ceyrek saatte baslayan 210 dakikalik pencereler icinde ortalama yuku en yuksek olan.
  Kayit 13 Temmuz ile ayni uzunlukta, deneyde yine 52,5 dakika surer.
- Olcek (scale): 4 -> 9. Kural: pencerenin tepe degeri deney 2'deki gibi saniyede 1.620 istek olsun
  (yaklasik 10 pod). Bu pencerenin tepe degeri kayitta dakikada 180 istek; 180 x 9 = 1.620.
  Planlanan toplam istek: 2.871.585. Isinma hizi (ilk dakika): saniyede 918 istek.
- Faz olcumu (slo_sabah, slo_firlatma) bu pencere icin anlamsizdir; k6 yine yazar ama analize girmez.
- Sonuclar: experiments/results3. Pilot: experiments/pilot3.
Ayni kalanlar: servis kodu ve imaji (web:v2), hazir olma gecikmesi 120 sn, HPA (%60 hedef, 1-10 pod,
varsayilan davranis), cpu_per_request 0,00074, tahmin ufku 10 adim, belirsizlik payi (20 adim),
guven kapisi (yalniz Y2), bekleme (8 adim), isinma (3 dk artis + 5 dk sabit), kume ve Mac.

## Hipotezler
- H1 (ana): Y2'nin SLO ihlal orani Y1'den dusuktur.
- H2: Y3'un SLO ihlal orani Y1'den dusuktur.
- H3: Y2 ile Y3 arasinda SLO ihlalinde fark vardir.
- H4: Y2 ve Y3'un maliyeti (pod-dakika) Y1'den yuksektir.

## Olcutler ve test
- Birincil: SLO ihlal orani (durum 200 degil ya da 100 ms'den uzun).
- Ikincil: p95, p99, pod-dakika; duyarlilik icin slo_d (gonderilemeyen istekler de ihlal sayilir).
- Test: her olcut ve yontem cifti icin iki yonlu exact permutasyon testi (5'e 5, 252 ayrim).
  SLO icin uc cift arasinda Holm duzeltmesi. Anlamlilik esigi p < 0,05.

## Kurallar
- Gecerlilik: tum kosular analize girer. Yalnizca teknik arizada kosu tekrarlanir ve belgelenir:
  kosu tamamlanmadi (JSON ya da CSV yok), istek sayisi planlanandan %0,1'den fazla sapiyor,
  kontrol betiginin CSV'si 200 satirdan az. Gecikme sureleri dislama nedeni degildir.
- Durma: yontem basina 5 tekrar, sonuc ne olursa olsun ek tekrar yok.
- Sira: her tekrarda Y1, Y2, Y3 (experiments/run.sh).
- Pilot: 1 kosu (Y2), analize girmez. Yalnizca teknik kontrol: kosu tamamlandi mi, CSV 200 satirdan
  fazla mi, istek sayisi planlanana yakin mi, olcum basinda pod basina CPU %40-75 araliginda mi.
  Pilotun SLO sonucuna bakilarak hicbir ayar degistirilmez.

## Cevrimdisi kontrol (bu kayittan once)
- Pencerede 10 dk sonrasi ortalama mutlak hata (kayit birimi, istek/dk): Holt-Winters 19,3,
  son deger 24,9 (forecast/train.py).
- Kural, kayittaki yukle cevrimdisi calistirildi: Y2 alt siniri 6-10 pod (ortalama 8,0), 22 degisim,
  adimlarin %97'sinde Holt-Winters; Y3 alt siniri 6-10 pod (ortalama 9,1), 27 degisim.

## Beklenti
- Y2 ve Y3, Y1'den az ihlal yapar ve daha pahalidir.
- Bu pencerede Holt-Winters son degerden daha iyi tahmin ettigi icin (cevrimdisi %22) Y2 ile Y3
  arasindaki fark deney 2'dekinden buyuk olabilir; bu bir beklentidir, hipotez H3 iki yonludur.

## Degisiklik (25 Aralik 2026, asil kosulardan once)
- Ne goruldu: ilk pilotta (experiments/pilot3, Y2) olcum, kume oturmadan basladi. Isinmanin sonunda
  2 pod vardi (gereken 6); olcumun ilk 135 saniyesinde hazir pod sayisi 0-2 arasindaydi, pod basina
  CPU %100 civariydi ve isinmada 18.206 istek cevapsiz kaldi. Yukarida yazili teknik kontrol
  (olcum basinda pod basina CPU %40-75) saglanmadi.
- Neden: baslangic yuku deney 2'de saniyede 248, burada 918 istek. Isinma 1 pod'la basladigi ve her
  yeni pod 120 saniyede hazir oldugu icin HPA 8 dakikada yetisemedi.
- Degisiklik: isinmadan once pencerenin ilk dakikasindaki yukun HPA kuralina gore gerektirdigi pod
  sayisi acilir: ceil(918 x 0,00074 / 0,12) = 6 (minReplicas = 6). Isinma ayni kalir (3 dk artis +
  5 dk sabit). Olcum baslarken minReplicas yeniden 1 yapilir, yani HPA serbesttir. Ayni formul
  deney 2'nin baslangic yuku icin 2 pod verir; deney 2 kosularinin cogu da 2 pod'la basladi.
- Uc yontem icin de aynidir. Ayar: config_deney3.json, "prescale". Kod: experiments/run.sh.
  k6 uyarilari artik ekran yerine <kosu>-k6.log dosyasina yazilir.
- Pilotun SLO ihlal oranina bakilmadan karar verildi. Baska hicbir ayar degismedi.

## Degisiklik 2: pencere ve kurallar (25 Aralik 2026, asil kosulardan once)
Asil deneyden once tasarimin tamami yeniden kontrol edildi. Hicbir asil kosu yapilmamisti.

### Pencere
- Eski pencere (31 Agustos 09:45-13:14, en yogun aralik) birakildi. Neden: yuk yuksek ama neredeyse duz
  (15 dakikalik ortalamalar dakikada 79-110 istek). Arastirma sorusu yuk artarken onceden pod acmakla ilgili.
- Yeni pencere: 30 Agustos 1995 05:45-09:14 (210 dk). Kural yalnizca yuke bakar: test kismindaki, ceyrek
  saatte baslayan 210 dakikalik pencereler tepe degeri saniyede 1.620 istek olacak sekilde olceklenir;
  15 dakikalik ortalamasi pencere basina gore en cok artan secilir. Yuk yaklasik 4,8 katina cikar.
- Olcek 14,2 (tepe dakikada 114 istek, saniyede 1.619). Isinma hizi saniyede 469 istek, baslangic 3 pod.
- Pilotun SLO orani (%23,15) bu karardan once gorulmustu, ama karar ona gore verilmedi: o kosu bozuk
  baslangic nedeniyle gecersizdi ve eski pencereye aitti.

### Benzetim ve beklenti
- k6, pod, HPA ve kontrol betiginin basit bir benzetimi yazildi. Bozuk pilotu yakin verdi (benzetim %25,
  gercek %23). Deney 2'deki Y1-Y2 farkini ise gercekten kucuk gosterdi; bu yuzden yontemler arasi fark
  icin guvenilir degildir, yalnizca baslangic ve cokme riskini kontrol etmek icin kullanildi.
- Yeni pencerede duzgun baslangicla 144 benzetim kosusunda cokme olmadi. Uc yontemin ihlali de sifira yakin.
- Test kismindaki 354 aralikta yalniz HPA'nin ihlali ortanca %0,00. Yani en olasi sonuc: siradan bir gunde
  yontemler arasinda SLO farki yok ya da cok kucuk. Bu sonuc da aynen raporlanir.

### Guncellenen kurallar
- Tekrar nedeni yalnizca teknik ariza: JSON ya da CSV yok, ya da CSV 200 olcumden az. Gonderilemeyen istek
  sayisi artik tekrar nedeni degil, cunku asiri yuklenme yontemin kendi sonucu olabilir; duyarlilik olcutu
  slo_d'de ihlal sayilir.
- Pilot (experiments/pilot3b, Y2, tam kosu) teknik kosullari: olcum 3 hazir pod'la baslar, isinmada ve
  olcumde cevapsiz istek yok denecek kadar az (%0,1'den az), olcum basinda pod basina CPU %40-75,
  CSV en az 200 olcum. SLO oranina bakilarak ayar degistirilmez.
- Pilot 25 Aralik 22:00'ye kadar bu kosullari saglamazsa deney 3'un asil kosulari yapilmaz.
- experiments/run.sh: arizali kosu digerlerini durdurmaz; ayni komut yeniden calistirilinca yalnizca eksik
  kosular yapilir.
- Tekrar sayisi 5'ten 8'e cikarildi (yontem basina 8, toplam 24 kosu, yaklasik 26 saat). Neden: deney 2'deki
  buyuklukte bir Y1-Y2 farkini ve yayilimi varsayan hesapta, farki yakalama olasiligi 5 tekrarla yaklasik %68,
  8 tekrarla yaklasik %95 (exact permutasyon testi, esik 0,05/3). Sonuca bakip tekrar eklenmez.
- Permutasyon testi 8'e 8 icin 12.870 ayrimla yapilir; Holm duzeltmesi ve 0,05 esigi ayni.
- 27 Aralik 12:00'ye kadar 24 kosu bitmezse yalnizca uc yontemin de tamamlandigi tekrarlar analiz edilir.
- Hipotezler, olcutler, yontemler ve kosu sirasi (her tekrarda Y1, Y2, Y3) degismedi.
