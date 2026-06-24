# Teslim Notu

Bu klasörde raporla uyumlu çalışan bir prototip uygulama bulunmaktadır.

## Çalıştırma komutu

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Demo

Uygulama açıldığında sol menüde **Demo veriyi kullan** seçeneği seçilidir. Bu seçenek ile sistem örnek MR hacmini ve örnek tümör maskesini otomatik yükler.

## Teslimde söylenebilecek kısa açıklama

Bu uygulama, raporda önerilen dijital ikiz mimarisinin kavram kanıtıdır. MR verisi alınır, tümör bölgesi segment edilir, hacim bilgisi hesaplanır ve 3B sanal tümör modeli oluşturulur. Gerçek klinik uygulamada segmentasyon modülü derin öğrenme modeliyle değiştirilecektir.
