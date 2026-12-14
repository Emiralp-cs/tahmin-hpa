# Deney oncesi beklenti (asil deneyden once yazildi)

- Y1 (sadece HPA): en cok SLO ihlali, en az pod-dakika.
- Y3 (kural, tahmin yok): Y1'den az ihlal, biraz daha fazla pod-dakika.
  Sebep: her 15 sn'de toleranssiz ve yukari yuvarlayarak karar veriyor.
- Y2 (kural + Holt-Winters): Y3'ten biraz az ihlal ya da ayni; biraz daha fazla pod-dakika.
  Tahmin "son deger"den sadece ~%4 iyi oldugu icin Y2-Y3 farkinin kucuk olmasi bekleniyor.
  Fark varsa sabah yukselisinde, firlatma aninda degil.
