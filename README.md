# Holt-Winters ile proaktif HPA

Kind kumesindeki tek bir web servisine NASA'nin STS-70 firlatma gunu trafigi hizlandirilarak
oynatilir. Y1'de yalniz HPA calisir; Y2'de bir Python betigi yuku Holt-Winters ile tahmin edip
HPA'nin minReplicas degerini yuk gelmeden yukseltir. Iki yontem 3'er kez karsilastirilir.

## Dosyalar

| Dosya | Ne yapar |
| --- | --- |
| `config.json` | Tum ayarlar (pencere, olcek, pod CPU'su, tahmin ufku, SLO) |
| `cluster/kind.yaml` | Tek dugumlu kind kumesi, Mac'te 8080 portu |
| `app/server.py`, `app/Dockerfile` | Her istekte biraz CPU harcayan web servisi |
| `app/k8s.yaml` | Deployment, NodePort Service, HPA (CPU %60, 1-10 pod) |
| `data/prepare_nasa.py` | NASA kayitlarini dakikalik istek sayisina cevirir |
| `forecast/hw.py`, `forecast/train.py` | Holt-Winters modeli, parametre ogrenme, dogruluk tablosu |
| `loadgen/make_stages.py`, `loadgen/replay.js` | Pencereyi k6 asamalarina cevirir ve oynatir |
| `loadgen/constant.js`, `experiments/capacity.sh` | Istek basina CPU olcumu |
| `controller/controller.py` | Olcum, tahmin, minReplicas (Y2) ve CSV kaydi |
| `experiments/run.sh` | Bir ya da alti kosuyu calistirir |
| `analysis/analyze.py` | Sonuc tablosu ve pod sayisi grafigi |

## Calistirma

```
kind create cluster --config cluster/kind.yaml
helm install metrics-server metrics-server/metrics-server -n kube-system --set 'args={--kubelet-insecure-tls}'
docker build -t web:v1 app && kind load docker-image web:v1 --name tez
kubectl apply -f app/k8s.yaml
python3 data/prepare_nasa.py
python3 forecast/train.py
python3 loadgen/make_stages.py
experiments/run.sh
python3 analysis/analyze.py
```
