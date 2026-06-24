# Proje Açıklaması

## Proje başlığı

**Beyin MR Görüntülerinden Tümör Segmentasyonu ile Hastaya Özel Dijital İkiz Oluşturulması**

## Problem

Tıbbi görüntüleme sistemlerinde MR, BT ve ultrason gibi görüntüler hastalıkların teşhis ve takibinde kritik rol oynar. Ancak görüntülerin elle incelenmesi zaman alıcıdır ve kullanıcıya bağlı değişkenlik gösterebilir. Bu projede beyin MR görüntülerinden tümör bölgesinin otomatik olarak çıkarılması ve hastaya özel dijital ikiz temsiline dönüştürülmesi hedeflenmiştir.

## Amaç

Bu projenin amacı, MR görüntüsünden tümör maskesini üretmek, tümör hacmini hesaplamak ve 3B görselleştirme ile dijital ikiz kavramını göstermektir.

## Sistem akışı

1. MR görüntüsü sisteme yüklenir.
2. Görüntü normalize edilir.
3. Segmentasyon yöntemi ile tümör bölgesi çıkarılır.
4. Tümör maskesi üzerinden hacim hesabı yapılır.
5. Tümörün 2B ve 3B görselleştirmesi oluşturulur.
6. Sonuçlar JSON formatında dışa aktarılır.

## Dijital ikiz ile ilişkisi

Dijital ikiz, gerçek bir hastaya ait anatomik veya patolojik yapının bilgisayar ortamındaki sanal karşılığıdır. Bu projede MR görüntüsünden çıkarılan tümör bölgesi hastaya özel sanal tümör modeli olarak temsil edilmektedir. Tümör hacmi, merkezi ve 3B görünümü dijital ikiz bileşenlerini oluşturur.

## Neden prototipte eşikleme var?

Bu projenin hızlı çalıştırılabilir olması için segmentasyon modülünde percentile ve Otsu-benzeri eşikleme yöntemleri kullanılmıştır. Akademik raporda önerilen gerçek sistemde bu modül U-Net, 3D U-Net veya MONAI tabanlı eğitilmiş model ile değiştirilebilir.

## Hocaya anlatım cümlesi

"Bu projede beyin MR görüntüsü üzerinden tümör bölgesini segment eden, segmentasyon sonucundan tümör hacmini hesaplayan ve bu çıktıyı 3B görselleştirme ile hastaya özel dijital ikiz modeline dönüştüren bir karar destek prototipi geliştirilmiştir."
