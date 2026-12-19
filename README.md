# Tahmine dayalı Kubernetes ölçekleme

Bitirme projesi. Emir Alp Esmergül, Bilgisayar Mühendisliği, İzmir Bakırçay Üniversitesi, 2026.

Kubernetes'in Horizontal Pod Autoscaler'ı (HPA) CPU yükseldikten sonra yeni pod açar. Uygulama yavaş
açılıyorsa (burada 120 sn), yeni pod hazır olana kadar istekler yavaşlar. Bu projede HPA'nın üstüne
küçük bir kontrol katmanı eklendi: her 15 saniyede yükü ölçer, Holt-Winters ile 150 saniye sonrasını
tahmin eder ve HPA'nın alt sınırını (`minReplicas`) yük gelmeden yükseltir. HPA yerinde kalır;
betik durursa sistem sıradan HPA'ya döner.

## Sonuç (deney 2: 120 sn açılış, yöntem başına 5 koşu)

| Yöntem | SLO ihlali | p95 gecikme | Pod-dakika |
| --- | --- | --- | --- |
| Y1: yalnız HPA | %9,68 | 187 ms | 300,45 |
| Y2: HPA + Holt-Winters | %3,66 | 78 ms | 320,60 (+%6,7) |
| Y3: HPA + aynı kural, tahmin yerine son değer | %5,40 | 102 ms | 344,10 (+%14,5) |

- **Y2, Y1'e göre ihlali %62 azalttı:** p = 0,016; üç karşılaştırma için Holm düzeltmesinden sonra
  p = 0,048 (eşik 0,05). Ana hipotez desteklendi, ama sonuç eşiğe yakın.
- **Y3 ile Y1 farkı** aynı yönde ama anlamlı değil (Holm sonrası p = 0,13).
- **Y2 ile Y3 arasında** anlamlı fark yok (p = 0,33): kazancın tahmin modelinden mi kuraldan mı
  geldiği bu deneyle ayrılamadı.
- **Maliyet:** Y2, Y1'den %6,7 daha fazla pod-dakika kullandı (p = 0,008).

![Deney 2 sonuçları](experiments/deney2_sonuc.png)

Ayrıntılar: [experiments/deney2_sonuc.md](experiments/deney2_sonuc.md) (tüm testler, koşu tablosu,
sınırlar), ön kayıt: [experiments/deney2_plan.md](experiments/deney2_plan.md).

**Deney 1** (30 sn açılış, git etiketi `deney1`): SLO ihlalinde anlamlı fark çıkmadı (Y1 %2,31,
Y2 %1,32, Y3 %3,84; p ≥ 0,3), Y2 %7,7 daha pahalıydı (p = 0,008). Muhtemel açıklama: pod 30 saniyede
açılınca HPA yetişiyor. Deney 2'deki değişiklikler (120 sn açılış, 10 adımlık ufuk, kuraldaki üç güvenlik önlemi)
bu sonuçtan sonra yapıldı ve ön kayıtta yazılı.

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
  120 sn. HPA: CPU %60 hedef, 1-10 pod.
- **Trafik:** NASA Kennedy Uzay Merkezi web sunucusunun Temmuz 1995 kayıtları
  ([NASA-HTTP](https://ita.ee.lbl.gov/html/contrib/NASA-HTTP.html)), 13 Temmuz 07:00-10:29
  (STS-70 fırlatma günü). Kayıttaki 1 dakika = 15 sn; k6 ile oynatılır. Sabah bölümü 07:00-09:29,
  fırlatma bölümü 09:30-10:29.
- **Ölçüt:** SLO ihlali = 100 ms'yi aşan ya da hatalı isteklerin oranı; ayrıca p95, p99, pod-dakika.
- **Koşu:** sıfırlama, 8 dk ısınma (ölçülmez), 52,5 dk ölçüm. Yöntem başına 5 koşu, toplam 15.
- **Analiz:** iki yönlü kesin permütasyon testi (5'e 5, 252 bölünme), SLO'da Holm düzeltmesi.
  Hipotezler ve testler koşulardan önce yazılıp git'e kaydedildi; hiçbir koşu atılmadı.

## Dosyalar

| Dosya | Ne yapar |
| --- | --- |
| `config.json` | Tüm ayarlar (pencere, ölçek, pod CPU'su, tahmin ufku, SLO, pay ve bekleme) |
| `cluster/kind.yaml` | Tek düğümlü kind kümesi, Mac'te 8080 portu |
| `app/server.py`, `app/Dockerfile`, `app/k8s.yaml` | Web servisi; Deployment, Service ve HPA |
| `data/prepare_nasa.py`, `data/nasa_minutely.csv` | NASA kayıtlarından dakikalık istek sayısı (çıktı repoda) |
| `forecast/hw.py`, `forecast/train.py` | Holt-Winters modeli ve parametre öğrenme (1-12 Temmuz) |
| `loadgen/` | Pencereyi k6 aşamalarına çevirme, oynatma, ısınma, kapasite ölçümü |
| `controller/controller.py` | Kontrol betiği: ölçüm, tahmin, `minReplicas`, CSV kaydı |
| `experiments/run.sh` | Bir koşuyu ya da 15 koşunun hepsini çalıştırır |
| `analysis/analyze.py` | Özet tablo, permütasyon testleri, pod grafiği |
| `experiments/results2/` | Deney 2 ham verisi (k6 JSON, kontrol betiği CSV) |
| `experiments/results/`, `experiments/anomali/` | Deney 1 ham verisi |
| `experiments/*.md` | Ön kayıtlar, deney sırasında yazılan kararlar ve sonuçlar |
| `demo/` | Canlı demo (yaklaşık 4 dk), bkz. [demo/README.md](demo/README.md) |

## Çalıştırma

Gerekenler: Docker Desktop, kind, kubectl, helm, k6, Python 3 (grafik için matplotlib).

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
`data/nasa_minutely.csv` repoda hazır; yeniden üretmek için NASA kayıtları `data/raw/` altına konup
`python3 data/prepare_nasa.py` çalıştırılır.

## Sınırlar

- Yöntem başına 5 koşu; ana sonuç eşiğe yakın. Y2'nin bir koşusu (Y2-5) ölçüme 4 pod ile başladı,
  diğerleri 2 ile; bu koşu çıkarılınca fark aynı yönde kalıyor ama düzeltilmiş eşiği geçmiyor.
- Tek makine, kind, zaman sıkıştırılmış iz, CPU'dan türetilen yük. Gerçek bir kümede denenmedi.
- Sonuç yavaş açılan (120 sn) uygulamalar için; 30 sn açılışta fark görülmedi.
