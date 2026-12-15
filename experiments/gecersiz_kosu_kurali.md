# Gecersiz kosu kurali (Y2-3 ve Y3-3 bitmeden yazildi)

Bir kosu, k6 sonucunda http_req_receiving p95 > 20 ms ise gecersiz sayilir ve tekrarlanir.
Gerekce: Normal kosularda bu deger 4-8 ms. Cevap sadece 3 bayt oldugu icin bu sure
otomatik olceklemeden degil, istemci veya ag tarafindaki gecikmeden etkilenir.
Kural tum kosulara ayni sekilde uygulanir. Gecersiz kosular silinmez, experiments/anomali/ altina tasinir.
Y3-1 bu kurala gore gecersiz (receiving p95 = 96 ms).
