# Tahmine dayalı Kubernetes ölçekleme

**Bitirme projesi:** Kubernetes'te Holt-Winters Tahminiyle Proaktif Ölçekleme\
Emir Alp Esmergül, İzmir Bakırçay Üniversitesi, Bilgisayar Mühendisliği, 2026\
Danışman: Dr. Öğr. Üyesi Bengisu Yalçınkaya

Kubernetes'in Horizontal Pod Autoscaler'ı (HPA) CPU yükseldikten sonra yeni pod açar. Uygulama yavaş
açılıyorsa (burada 120 sn), yeni pod hazır olana kadar istekler yavaşlar. Bu projede HPA'nın üstüne
küçük bir kontrol katmanı eklendi: her 15 saniyede yükü ölçer, Holt-Winters ile 150 saniye sonrasını
tahmin eder ve HPA'nın alt sınırını (`minReplicas`) yük gelmeden yükseltir. HPA yerinde kalır;
betik durursa sistem sıradan HPA'ya döner.

## Sonuç

Pod'ların 120 saniyede açıldığı iki deneyde kontrol katmanı (Y2), yalnız HPA'ya (Y1) göre
SLO ihlalini, yani 100 ms'yi aşan ya da hatalı isteklerin oranını azalttı: **%62 (deney 2)** ve **%48 (deney 3)**.
Bedeli yaklaşık %7 daha fazla pod-dakika oldu.

| Yöntem | Deney 2: SLO ihlali | Deney 2: pod-dakika | Deney 3: SLO ihlali | Deney 3: pod-dakika |
| --- | --- | --- | --- | --- |
| Y1: yalnız HPA | %9,68 | 300 | %3,60 | 264 |
| Y2: HPA + Holt-Winters | %3,66 | 321 (+%6,7) | %1,86 | 284 (+%7,6) |
| Y3: HPA + aynı kural, tahmin yerine son değer | %5,40 | 344 (+%14,5) | %0,69 | 295 (+%11,7) |

- **Y2 ile Y1 farkı iki deneyde de anlamlı** (Holm düzeltmesinden sonra p = 0,048 ve p = 0,014).
- **Holt-Winters en iyi seçenek çıkmadı:** deney 3'te en basit tahmin (Y3) daha az ihlal yaptı (p = 0,014).
  Kazanç tahmin modelinden değil, pod'ları erken açan kuraldan geliyor olabilir.
- **Pod'lar 30 saniyede açılınca (deney 1)** SLO ihlalinde anlamlı fark çıkmadı (Y1 %2,31, Y2 %1,32,
  Y3 %3,84; p ≥ 0,3), Y2 ise %7,7 daha pahalıydı. Muhtemel açıklama: HPA zaten yetişiyor.

![Deney 3 sonuçları](experiments/deney3_sonuc.png)

| | Deney 1 | Deney 2 | Deney 3 |
| --- | --- | --- | --- |
| Pod'un hazır olma süresi | 30 sn | 120 sn | 120 sn |
| Oynatılan kayıt | 13 Temmuz 07:00-10:29 | 13 Temmuz 07:00-10:29 | 30 Ağustos 05:45-09:14 |
| Modelin öğrendiği veri | 1-12 Temmuz | 1-12 Temmuz | 44 gün (verinin %80'i) |
| Yöntem başına koşu | 5 | 5 | 8 |
| Deneyden önce yazılan | [beklenti](experiments/beklenti.md) | [plan](experiments/deney2_plan.md) | [plan](experiments/deney3_plan.md) |
| Ayrıntılı sonuç | ham veri: `experiments/results/`, git etiketi `deney1` | [sonuç](experiments/deney2_sonuc.md) | [sonuç](experiments/deney3_sonuc.md) |

## Tahmin yöntemleri (benzetim)

Altı yöntem yalnızca kayıt üzerinde, Kubernetes kullanmadan karşılaştırıldı. 55 tam günün ilk 44'ü eğitim, son 11'i test.
Hata, 10 adım (deneyde 150 sn) sonrası için ortalama mutlak hata; deney 2'nin ölçeğiyle istek/sn.

| Yöntem | Ortalama hata (istek/sn) | Son değere göre |
| --- | --- | --- |
| Gradient boosting | 45,2 | %25 daha iyi |
| ARIMA | 46,0 | %23 daha iyi |
| **Holt-Winters** | **47,6** | **%21 daha iyi** |
| Hareketli ortalama (10 dk) | 47,9 | %20 daha iyi |
| Son değer | 60,1 | - |
| Dünün aynı dakikası | 72,7 | %21 daha kötü |

Holt-Winters en iyi model değil, ama farkı saniyede yaklaşık 2 istek ve yapısı basit. Kod:
[analysis/model_karsilastirma.py](analysis/model_karsilastirma.py), sonuç: [experiments/model_karsilastirma.csv](experiments/model_karsilastirma.csv).

## Kontrol kuralı (Y2 ve Y3 için aynı)

Her 15 saniyede bir:

1. **Ölç:** pod'ların toplam CPU'sundan istek hızını hesapla.
2. **Tahmin et:** Holt-Winters ile 10 adım (150 sn) sonrasını tahmin et. Y3'te tahmin = şu anki yük.
3. **Pay ekle:** tahmine son 20 adımın ortalama tahmin hatasını ekle.
4. **Güven kapısı (Y2):** Holt-Winters son 20 adımda "son değer"den kötüyse o adımda son değeri kullan.
5. **Bekle:** alt sınır = son 8 adımın (2 dk) en yüksek ihtiyacı; hızlı çıkar, geç iner.

Gereken pod = yukarı yuvarla( max(tahmin + pay, yük) [istek/sn] × 0,00074 / (0,2 × 0,6) ), 1 ile 10
arasında. 0,00074 bir isteğin CPU'su (çekirdek), 0,2 × 0,6 ise %60 hedefte bir pod'un taşıdığı CPU.

## Deney düzeni

- **Küme:** Mac üzerinde kind, tek düğüm (Kubernetes v1.37.0), metrics-server (chart 3.14.0).
- **Uygulama:** her istekte biraz CPU harcayan Python web servisi; pod 200m CPU, hazır olma süresi
  120 sn (deney 1'de 30 sn). HPA: CPU %60 hedef, 1-10 pod.
- **Trafik:** NASA Kennedy Uzay Merkezi web sunucusunun Temmuz ve Ağustos 1995 kayıtları
  ([NASA-HTTP](https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html)). Her deneyde 210 dakikalık bir bölüm
  k6 ile oynatılır; kayıttaki 1 dakika = 15 sn.
- **Ölçüt:** SLO ihlali = 100 ms'yi aşan ya da hatalı isteklerin oranı; ayrıca p95, p99, pod-dakika.
- **Koşu:** sıfırlama, 8 dk ısınma (deney 1'de 5 dk; ölçülmez), 52,5 dk ölçüm. Üç deneyde toplam 54 koşu.
- **Analiz:** iki yönlü kesin permütasyon testi (deney 2'de 252, deney 3'te 12.870 ayrım), SLO'da
  Holm düzeltmesi. Deney 2 ve 3'te hipotezler ve testler koşulardan önce yazılıp git'e kaydedildi; hiçbir koşu atılmadı.

## Dosyalar

| Dosya | Ne yapar |
| --- | --- |
| `config.json`, `config_deney3.json` | Tüm ayarlar (pencere, ölçek, pod CPU'su, tahmin ufku, SLO, pay ve bekleme) |
| `cluster/kind.yaml` | Tek düğümlü kind kümesi, Mac'te 8080 portu |
| `app/server.py`, `app/Dockerfile`, `app/k8s.yaml` | Web servisi; Deployment, Service ve HPA |
| `data/prepare_nasa.py`, `data/nasa_minutely.csv` | NASA kayıtlarından dakikalık istek sayısı (çıktı repoda) |
| `forecast/hw.py`, `forecast/train.py` | Holt-Winters modeli ve parametre öğrenme |
| `loadgen/` | Pencereyi k6 aşamalarına çevirme, oynatma, ısınma, kapasite ölçümü |
| `controller/controller.py` | Kontrol betiği: ölçüm, tahmin, `minReplicas`, CSV kaydı |
| `experiments/run.sh` | Bir koşuyu ya da deneyin bütün koşularını çalıştırır |
| `analysis/analyze.py` | Özet tablo, permütasyon testleri, pod grafiği |
| `analysis/model_karsilastirma.py` | Altı tahmin yöntemini kayıt üzerinde karşılaştırır |
| `experiments/results2/`, `experiments/results3/` | Deney 2 ve 3 ham verisi (k6 JSON, kontrol betiği CSV) |
| `experiments/results/`, `experiments/anomali/` | Deney 1 ham verisi |
| `experiments/*.md` | Ön kayıtlar, deney sırasında yazılan kararlar ve sonuçlar |
| `demo/` | Canlı demo (yaklaşık 4 dk), bkz. [demo/README.md](demo/README.md) |

## Çalıştırma

Gerekenler: Docker Desktop, kind, kubectl, helm, k6, Python 3 (grafik için matplotlib; model karşılaştırması için
numpy, pandas, scikit-learn, statsmodels).

```
kind create cluster --config cluster/kind.yaml
helm repo add metrics-server https://kubernetes-sigs.github.io/metrics-server/
helm install metrics-server metrics-server/metrics-server -n kube-system --version 3.14.0 --set 'args={--kubelet-insecure-tls}'
docker build -t web:v2 app
kind load docker-image web:v2 --name tez
kubectl apply -f app/k8s.yaml
python3 forecast/train.py
python3 loadgen/make_stages.py
DIR=experiments/results2 experiments/run.sh
python3 analysis/analyze.py experiments/results2
```

15 koşunun hepsi yaklaşık 16,5 saat sürer; tek koşu için `DIR=experiments/results2 experiments/run.sh Y2 1`.

Deney 3 için aynı komutlar `CONFIG=config_deney3.json` ile çalışır (24 koşu, yaklaşık 25 saat):

```
CONFIG=config_deney3.json python3 forecast/train.py
CONFIG=config_deney3.json python3 loadgen/make_stages.py
CONFIG=config_deney3.json DIR=experiments/results3 experiments/run.sh
```

`data/nasa_minutely.csv` repoda hazır; yeniden üretmek için NASA kayıtları `data/raw/` altına konup
`python3 data/prepare_nasa.py` çalıştırılır.

## Sınırlar

- Deney 2 tek başına zayıf: p eşiğe yakın. Y2'nin bir koşusu (Y2-5) ölçüme 4 pod ile başladı, diğerleri 2 ile;
  bu koşu çıkarılınca fark aynı yönde kalıyor ama düzeltilmiş eşiği geçmiyor. Deney 3 bu yüzden daha çok tekrarla yapıldı.
- İki gün de aynı sitenin 1995 kaydından, tek bir uygulamayla. Daha basit çözümler (HPA hedefini düşürmek gibi) denenmedi.
- Tek makine, kind, zaman sıkıştırılmış iz, CPU'dan türetilen yük. Gerçek bir kümede denenmedi.
- Sonuç yavaş açılan (120 sn) uygulamalar için; 30 sn açılışta fark görülmedi.

## Kaynaklar

- Winters, P. R. (1960). Forecasting sales by exponentially weighted moving averages. *Management Science*, 6(3), 324-342.
- Arlitt, M. F., & Williamson, C. L. (1996). Web server workload characterization. *ACM SIGMETRICS*.
  Veri: [NASA-HTTP](https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html).
