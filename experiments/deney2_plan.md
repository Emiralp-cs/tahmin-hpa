# Deney 2 on kaydi (pilot ve ana kosulardan once yazildi, 16 Aralik 2026)

## Soru
Pod'lar yavas acildiginda (120 sn), alt siniri onceden yukselten kontrol katmani (Y2, Y3)
HPA'ya (Y1) gore SLO ihlalini azaltiyor mu? Ikincil soru: Holt-Winters tahmini (Y2), ayni kuralin
"son deger" ile calisan haline (Y3) gore ek fayda sagliyor mu?

## Deney 1'den farklar (deney 1'in kodu: git etiketi deney1)
- Pod acilis gecikmesi 30 -> 120 sn (app/k8s.yaml). Gerekce: AWS ve Google tahminli olceklemeyi
  uzun acilan uygulamalar icin oneriyor (Google: 2 dakikadan uzun).
- Tahmin ufku 3 -> 10 adim (config.json): 120 sn acilis + yaklasik 30 sn olcum ve karar gecikmesi.
- Kontrol kurali (controller/controller.py), Y2 ve Y3 icin ayni:
  - Belirsizlik payi: tahmine son 20 adimdaki ortalama tahmin hatasi eklenir (error_window = 20).
  - Bekleme: alt sinir = son 8 adimdaki (2 dk) en yuksek ihtiyac (hold_steps = 8).
  - Sadece Y2: Guven kapisi. Holt-Winters'in son 20 adimlik hatasi "son deger"inkinden buyukse
    o adimda "son deger" kullanilir.
- Isinma: 3 dk artis + 5 dk sabit (deney 1'de 2 dk sabit).
- Faz olcumu (loadgen/replay.js): sabah (kayitta 07:00-09:29) ve firlatma (09:30-10:29) ayri SLO orani.
- Sonuclar: experiments/results2.
Ayni kalanlar: servis kodu, pencere (13 Temmuz 07:00-10:29), scale 4, cpu_per_request 0.00074,
HPA (%60 hedef, 1-10 pod, varsayilan davranis), Holt-Winters parametreleri.

## Hipotezler
- H1 (ana): Y2'nin SLO ihlal orani Y1'den dusuktur.
- H2: Y3'un SLO ihlal orani Y1'den dusuktur.
- H3: Y2 ile Y3 arasinda SLO ihlalinde fark vardir (tahminin kendi katkisi).
- H4: Y2 ve Y3'un maliyeti (pod-dakika) Y1'den yuksektir.
- H5 (kesif amacli): Farklar sabah ve firlatma fazlarinda ayri ayri incelenir.

## Olcutler ve test
- Birincil: SLO ihlal orani (durum 200 degil ya da 100 ms'den uzun).
- Ikincil: p95, p99, pod-dakika, faz basina SLO ihlal orani.
- Test: her olcut ve yontem cifti icin iki yonlu exact permutasyon testi (5'e 5).
  SLO icin uc cift arasinda Holm duzeltmesi. Anlamlilik esigi p < 0,05.
- Komut: python3 analysis/analyze.py experiments/results2

## Kurallar
- Gecerlilik: Tum kosular analize girer. Yalnizca teknik arizada kosu tekrarlanir ve belgelenir:
  kosu tamamlanmadi (JSON ya da CSV yok), istek sayisi beklenenden %0,1'den fazla sapiyor,
  kontrol betiginin CSV'si 200 satirdan az. Gecikme sureleri dislama nedeni degildir.
- Durma: Yontem basina 5 tekrar. Sonuc ne olursa olsun ek tekrar yapilmaz.
- Sira: Her tekrarda Y1, Y2, Y3 (experiments/run.sh).
- Pilot: 1 kosu (Y2, experiments/pilot2), analize girmez. Yalnizca teknik kontrol: kosu tamamlandi mi,
  faz metrikleri var mi, CSV'de yeni sutunlar var mi, olcum basinda pod basina CPU %40-75 araliginda mi
  (isinma oturmus mu). Pilota gore yalnizca isinma suresi degisebilir; SLO sonucuna bakilarak hicbir ayar
  degistirilmez.

## On kontrol ve cevrimdisi test (bu kayittan once yapildi)
- On kontrol kurali once "kapi" olarak yazildi (16 Aralik 06:55 UTC), NASA verisi gelmeden once
  "beklenti"ye cevrildi. Sonuc (h = 10, Holt-Winters hatasi / son deger hatasi):
  (a) NASA penceresi 0,93; (b) deney 1'in Y1 kosularindaki canli yuk 1,02.
- Cevrimdisi kural testi (deney 1'in Y1 yuku tekrar oynatildi; parametreler testten once sabitti):
  alt sinir degisim sayisi kosu basina 50-68'den 14-24'e indi. Yeni kuralin ortalama alt siniri
  6,4-6,9 pod; HPA'nin kendi ortalama pod sayisi 5,7-6,0. Y2, adimlarin yaklasik %45'inde
  Holt-Winters'i, kalaninda "son deger"i kullandi.

## Beklenti
- Y1 en cok ihlali yapar: HPA hazir olmayan pod'lar varken buyutmeyi yavaslatir.
- Y2 ve Y3, Y1'den az ihlal yapar ve daha pahalidir.
- Y2 ile Y3 arasindaki fark kucuktur (on kontrol: tahmin canli yukte "son deger"den iyi degil).

## Pilot sonrasi notlar (18 Aralik 2026, ana kosulardan once)
- Kume yeniden kuruldu: Docker'daki konteynerler silinmisti (imajlar duruyordu). Ayni dugum imaji
  (kindest/node v1.37.0, sha256:a1ed56...) ve ayni uygulama imaji (web:v2, 5ea6a9c2ecae) kullanildi.
  metrics-server: chart 3.14.0, uygulama 0.9.0 (deney 1'deki surum kayitli degil).
  Pilot ve ana kosularin hepsi bu kumede calisir.
- Pilot teknik kontrolu (Y2-pilot, experiments/pilot2): kosu tamamlandi; CSV 211 satir, yeni sutunlar var;
  faz metrikleri var; istek + dusen istek = 2.281.019 (deney 1'deki her kosuyla ayni planlanan toplam);
  olcum basinda 3 pod, pod basina CPU %56,8 (aralik %40-75) -> isinma oturmus, isinma suresi degismedi.
  Alt sinir 21 kez degisti (cevrimdisi testte 14-24). Y2 adimlarin %49'unda Holt-Winters'i kullandi.
- Isinmada yaklasik 75 sn hata (09:36:36-09:37:49; 2.628 zaman asimi, 79 baglanti sifirlanmasi):
  artis sirasinda tek pod asiri yuklendi, yeni pod'larin hazir olmasi 120 sn surdu. Isinma olcume girmez,
  olcum bundan yaklasik 4 dk sonra basladi ve uc yontem ayni isinmayi kullanir.
- Ek duyarlilik olcutu (slo_d), pilotun SLO sonucuna bakilmadan eklendi: k6, o anda bos sanal kullanici
  bulamadiginda istegi gondermez ("dusen" istek; pilotta 347, deney 1'de 12-193). Asiri yuk aninda
  gonderilmeyen bu istekler olcumden kaybolur. slo_d bunlari da ihlal sayar. Ana analiz (slo) degismez.
