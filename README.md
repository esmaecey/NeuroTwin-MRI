# Beyin MR Görüntülerinden Tümör Segmentasyonu ile Hastaya Özel Dijital İkiz Oluşturulması

Bu proje, **Tıbbi Görüntüleme Sistemleri** dersi için hazırlanmış hızlı çalıştırılabilir bir prototiptir. Amaç, beyin MR görüntülerinden tümör bölgesinin segmentasyonunu yaparak hastaya özel **dijital ikiz** akışını göstermektir.

> Uyarı: Bu uygulama eğitim ve dönem projesi amaçlıdır. Klinik tanı, tedavi kararı veya gerçek hasta değerlendirmesi için kullanılamaz.

## Proje fikri

Sistem şu akışı izler:

```text
MR görüntüsü → Ön işleme → Tümör segmentasyonu → Hacim hesabı → 3B tümör dijital ikizi → Raporlama
```

Bu prototipte otomatik segmentasyon için basit eşikleme yöntemleri kullanılmıştır. Raporda önerilen gerçek sistemde bu bölümün yerine **U-Net, 3D U-Net, Attention U-Net veya MONAI tabanlı derin öğrenme modeli** kullanılabilir.

## Klasör yapısı

```text
beyin_mr_dijital_ikiz_projesi/
│
├── app.py                         # Streamlit arayüzü
├── requirements.txt               # Gerekli Python paketleri
├── README.md                      # Proje açıklaması
│
├── src/
│   ├── io_utils.py                # .npy / .nii / .nii.gz okuma
│   ├── preprocess.py              # MR normalizasyonu
│   ├── segmentation.py            # Segmentasyon fonksiyonları
│   ├── metrics.py                 # Hacim, Dice, IoU hesaplama
│   └── visualization.py           # 2B/3B görselleştirme
│
├── sample_data/
│   ├── demo_mri.npy               # Demo MR hacmi
│   └── demo_tumor_mask.npy        # Demo tümör maskesi
│
├── docs/
│   ├── PROJE_ACIKLAMASI.md        # Hocaya anlatılacak kısa proje özeti
│   └── TESLIM_NOTU.md             # Teslim ve çalıştırma notu
│
└── notebooks/
    └── 01_digital_twin_demo.ipynb # Colab/Jupyter demo defteri
```

## Kurulum

Terminal veya Anaconda Prompt içinde:

```bash
cd beyin_mr_dijital_ikiz_projesi
python -m venv .venv
```

Windows için:

```bash
.venv\Scripts\activate
```

Linux/macOS için:

```bash
source .venv/bin/activate
```

Paketleri kur:

```bash
pip install -r requirements.txt
```

## Çalıştırma

```bash
streamlit run app.py
```

Açılan sayfada **Demo veriyi kullan** seçeneği ile sistem hemen çalışır.

## Kendi veri setini kullanma

Uygulama şu dosya türlerini destekler:

- `.npy`
- `.nii`
- `.nii.gz`

MR hacmi 3 boyutlu olmalıdır. İsteğe bağlı olarak gerçek tümör maskesi de yüklenebilir. Gerçek maske yüklenirse Dice ve IoU değerleri hesaplanır.

## Üretilen sonuçlar

Uygulama şu çıktıları verir:

- MR hacim boyutu
- Tümör voxel sayısı
- Tümör hacmi: mm³ ve cm³
- Tümör merkezi yaklaşık konumu
- 2B MR kesiti üzerinde maske gösterimi
- Tümör maskesi projeksiyonu
- 3B dijital ikiz görünümü
- JSON sonuç dosyası

## Projede kullanılan yöntemler

- Görüntü normalizasyonu
- Percentile tabanlı eşikleme
- Otsu-benzeri eşikleme
- Bağlı bileşen analizi
- Tümör hacim hesabı
- Dice ve IoU segmentasyon metrikleri
- 3B isosurface görselleştirme

## Gerçek sistemde önerilen geliştirme

Bu prototip bir kavram kanıtıdır. Proje geliştirilecekse şu adımlar önerilir:

1. BraTS veya Medical Segmentation Decathlon Brain Tumour verisinin kullanılması
2. MONAI/PyTorch ile 3D U-Net eğitimi
3. Çok sınıflı tümör segmentasyonu: ödem, nekrotik alan, kontrast tutan tümör
4. Segmentasyon maskesinden hastaya özel 3B beyin-tümör modeli oluşturulması
5. Zaman içindeki hacim değişiminin dijital ikiz üzerinde takip edilmesi

