# NETEN WASTEPLAN PRO — Fizibilite raporu karşılık matrisi
**26.11.2026 — 0.2.0 masaüstü inceleme sürümü**

## Amaç
Kullanıcının gönderdiği iki fizibilite raporunun bölüm, tablo ve şekil yapıları referans alınmıştır. Bu dosyalar tasarım örneğidir; tarihsel proje oranları, eski mevzuat, eski nüfus ve fiyatlar yeni projeye aktarılmaz. Resmî mühendislik dayanağı ayrı kütüphanede yalnız gov.tr kaynaklarına bağlıdır.

| Bölüm | Programdaki kaynak ve çıktı | İlk sürümde durum |
|---|---|---|
| 1 Tesis yeri | Proje ve saha bilgileri, koordinat/parsel/metin; ünite işletme takvimi | Saha ve mekânsal veriler kullanıcı girişi; otomatik harita yok |
| 2 Atık tür ve kodları | Tesis bazında kabul kodu ve belge, genel akış | Kodlar kullanıcı/izin belgesiyle girilir; tam mevzuat kod matrisi açık |
| 3 Nüfus | İlçe veri serileri, dört yöntemin kıyası, yıllık eşdeğer nüfus ve isteğe bağlı dönem/ek nüfus | Hesaplanır; UNDP eski oranları kullanılmaz, dış yıllık senaryo girilebilir; otel/yazlık kişi sayısı saha girdisi |
| 4 Atık | kg/kişi-gün ve artış, 18 bileşen, kompozisyon, kaynakta ayırma, ilçe bazında projeksiyon | Hesaplanır; Excel aktarımı ve kaynak kayıtları |
| 5 Tesisler | Üniteler, başlangıç/hedef yıl kütle dengesi, her yıl kapasite ve çıkış, genel/ünite iş akımları | Dinamik rotalara dayalı; açık akımlar gösterilir. Yaş kütle ve sınırlı fiziksel denge modelleri |
| 6 Diğer üniteler | Taşıma/yıkama, kantar/idari bina vb. açıklamaları | Taşıma/yıkama hesapları; yardımcı yapı bilgileri manuel |
| 7 Gaz/su | FOD kohortları, gaz/enerji, aylık/yıllık su, havuz, mekanik proses suyu | Saha girdili ön hesap; detaylı drenaj, günlük pik, gaz katsayıları ve arıtma kanıtı açık |
| 8 Yüzeysel su ve atıksu | Drenaj, temiz su, evsel atıksu ve deşarj saha bölümleri | Manuel saha verisi ve doğrulama; günlük hidrolik tasarım henüz yok |
| 9 Yeraltı suyu | Jeoloji/hidrojeoloji ve tedbirler | Saha/uzman girdisi; otomatik uygunluk yok |
| 10 Maliyet | Yıllık CAPEX/OPEX/gelir ve iskonto, NBD | Hesaplanır; tesis ekipman maliyet kırılımı manuel not ve yıllık kayıt |

## Kaynak raporlardaki tüm içerik tabloları
Word otomatik numara alanları bazı Balıkesir başlıklarında boş göründüğünden sıra numarası kapak hariç fiziksel içerik sırasını ifade eder.

### Balıkesir Nihai Fizibilite Rap_siyah_03.01.2023.docx
57 içerik tablosu, 25 inline görsel nesne.

| Sıra | Kaynak tablo başlığı | Yeni program karşılığı |
|---:|---|---|
| 1 | Proje Yerinin Koordinatları (Tesislerin Bulunacağı Alanın Sınır Koordinatları) | Saha bilgisi — manuel koordinat/parsel/ölçü |
| 2 | Lot-2 Alanının Koordinatları | Saha bilgisi — manuel koordinat/parsel/ölçü |
| 3 | Proje Yerinin En Yakın Yerleşimlere Mesafesi | Saha bilgisi — manuel koordinat/parsel/ölçü |
| 4 | Proje Ünitelerinin Alan Bilgileri | Saha bilgisi — manuel koordinat/parsel/ölçü |
| 5 | Proje Alanını İçeren Parsellerin Nitelik ve Mülkiyet Durumu | Saha bilgisi — manuel koordinat/parsel/ölçü |
| 6 | Mekanik Ayırma Tesisine Kabul Edilecek Atıklar | Tesis kabul kodu ve belge — manuel, tam kod matrisi açık |
| 7 | Kompost Tesisi’ ne Kabul Edilecek Atıklar | Tesis kabul kodu ve belge — manuel, tam kod matrisi açık |
| 8 | Atıktan Türetilmiş Yakıt Hazırlama Tesisine Kabul Edilecek Atıklar | Tesis kabul kodu ve belge — manuel, tam kod matrisi açık |
| 9 | II. Sınıf Düzenli Depolama Alanına Kabul Edilecek Atıklar | Tesis kabul kodu ve belge — manuel, tam kod matrisi açık |
| 10 | Projeden Faydalanacak Belediyelerin Adrese Dayalı Nüfus Kayıt Sistemi Sonuçları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 11 | Aritmetik Artış Katsayıları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 12 | Geometrik Artış Katsayıları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 13 | Bileşik Faiz Metodu Artış Katsayıları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 14 | İller Bankası Metodu Artış Katsayıları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 15 | Birleşmiş Milletler Kalkınma Programının Öngördüğü 2010-2055 Yılları Arasında Türkiye’ nin Nüfus Artış Hızları | Dış nüfus senaryosu — manuel seri; eski oranlar alınmaz |
| 16 | UNDP Artış Metoduna Göre Gelecekteki Kış Dönemi Nüfus Değerleri | Dış nüfus senaryosu — manuel seri; eski oranlar alınmaz |
| 17 | Kış Dönemi Nüfus Projeksiyon Sonuçlarının Karşılaştırılması | Nüfus projeksiyonu / yöntem karşılaştırması |
| 18 | TÜİK’ den Alınan Balıkesir İli Yazlık Sayısı ve Toplam Kişi Sayısı | Özel dönem / ek nüfus — kullanıcı verisi; dönemli hesap |
| 19 | Belediyelerce Ruhsatlandırılan Yerlerde Tesise Giriş Sayısı | Özel dönem / ek nüfus — kullanıcı verisi; dönemli hesap |
| 20 | Kültür ve Turizm İl Müdürlüğünce Ruhsatlandırılan Yerlerde Tesise Giriş Sayısı | Özel dönem / ek nüfus — kullanıcı verisi; dönemli hesap |
| 21 | Toplam Yazlık Nüfus | Özel dönem / ek nüfus — kullanıcı verisi; dönemli hesap |
| 22 | Toplam Yazlık Nüfus | Özel dönem / ek nüfus — kullanıcı verisi; dönemli hesap |
| 23 | Toplam Yaz Dönemi Nüfusu | Özel dönem / ek nüfus — kullanıcı verisi; dönemli hesap |
| 24 | Birleşmiş Milletler Kalkınma Programının Öngördüğü 2010-2055 Yılları Arasında Türkiye’ nin Nüfus Artış Hızları | Dış nüfus senaryosu — manuel seri; eski oranlar alınmaz |
| 25 | UNDP Artış Metoduna Göre Gelecekteki Yaz Dönemi Nüfus Değerleri | Dış nüfus senaryosu — manuel seri; eski oranlar alınmaz |
| 26 | UNDP-Düşük Artış Metoduna Göre Gelecekteki Yaz Dönemi Nüfus Değerleri | Dış nüfus senaryosu — manuel seri; eski oranlar alınmaz |
| 27 | Toplam Nüfus | Nüfus projeksiyonu / yöntem karşılaştırması |
| 28 | Kişi Başı Ortalama Belediye Atık Miktarı Projeksiyonu | Kişi başı atık projeksiyonu |
| 29 | Yılı Kış Dönemi Atık Karakterizasyonu Sonuçları | 18 bileşen ve dönem/ortalama kompozisyonu |
| 30 | Yılı Yaz Dönemi Atık Karakterizasyonu Sonuçları | 18 bileşen ve dönem/ortalama kompozisyonu |
| 31 | Ortalama Belediye Atığı Kompozisyonu | 18 bileşen ve dönem/ortalama kompozisyonu |
| 32 | Atık Türlerine Göre Toplam Atık Projeksiyonu | Toplam/ilçe/bileşen atık projeksiyonu |
| 33 | Her Faaliyet İçin Her Bir Ünitede Gerçekleştirilecek İşlemler | Ünite türü, proje açıklaması ve yönlendirme |
| 34 | Ünitelerin Kapasiteleri | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 35 | Mekanik Ayırma Tesisi Kütle-Denge Sistemi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 36 | ATY Hazırlama Tesisi Kütle-Denge Sistemi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 37 | Kompost Tesisi Kütle-Denge Sistemi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 38 | II. Sınıf Düzenli Depolama Alanı Kütle-Denge Sistemi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 39 | Mekanik Ayırma Tesisinin Kapasitesi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 40 | Kompost Tesisi’ nin Kapasitesi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 41 | ATY Hazırlama Tesisleri İçin Gerekli Ekipmanlar | Ekipman listesi — tesis açıklaması ve resmî Ek-2 kanıtı |
| 42 | ATY Hazırlama Tesislerinde Hazırlanacak Yakıtın Özellikleri | ATY sekiz kalite sayısal kontrolü; ek izin/parti incelemesi |
| 43 | Atıktan Türetilmiş Yakıt Hazırlama Tesisi’ nin Kapasitesi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 44 | Sızdırmaz Malzemeler İle İlgili Standartlar | Saha tedbiri ve izleme — manuel belge |
| 45 | İşletme ve Kapatma Sonrası Süreçte İzlenecek Meteorolojik Veriler ve İzleme Sıklıkları | Rapor saha/teknik kayıt ve ilgili hesap tablosu |
| 46 | Depo Gazı ve Sızıntı Suyunun Kontrolü ve İzlenmesi İçin Analiz Sıklığı ile Bakılacak Parametreler | Gaz kohortları, yıllık gaz ve enerji tabloları |
| 47 | II. Sınıf Düzenli Depolama Alanı’ nın Kapasitesi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 48 | k Değerleri Seçim Matrisi | Depo gazı L0/k saha girdisi; katsayı doğrulaması açık |
| 49 | II. Sınıf Düzenli Depolama Alanlarına Gelecek Atık Miktarları | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 50 | IPCC modeline Göre Depo Gazı Hesabı | Gaz kohortları, yıllık gaz ve enerji tabloları |
| 51 | Yağış ve Buharlaşma Değerleri | Aylık yağış/ET girdileri ve su dengesi |
| 52 | Belediye Atıklarının Tipik Fiziksel Özellikleri | Nem/KM saha ölçümü ve proses verisi; eski oranlar alınmaz |
| 53 | Sızıntı Suyu Miktarları | Ünite suyu, aylık/yıllık su ve havuz ön hesabı; pik tasarım açık |
| 54 | Mekanik Ayırma Tesisi’ nden Kaynaklanacak Sızıntı Suyu Miktarları | Ünite suyu, aylık/yıllık su ve havuz ön hesabı; pik tasarım açık |
| 55 | Mekanik Ayırma Tesisi’nde Oluşacak Sızıntı Suyu Miktarı | Ünite suyu, aylık/yıllık su ve havuz ön hesabı; pik tasarım açık |
| 56 | Kompost Tesisi’ nde Oluşması Muhtemel Sızıntı Suyu Miktarı | Ünite suyu, aylık/yıllık su ve havuz ön hesabı; pik tasarım açık |
| 57 | Kompost Tesisi’ nde Oluşması Muhtemel Sızıntı Suyu Miktarı | Ünite suyu, aylık/yıllık su ve havuz ön hesabı; pik tasarım açık |

**Şekil karşılıkları:**

| Kaynak şekil | Yeni program karşılığı |
|---|---|
| Proje Yeri | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Lot 2 Alanı, Eski –Yeni ÇED Alanı ve Yeni Kurulacak Ünitelerin Gösterimi | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Proje Alanına Ait Parsellerin Uydu Görüntüsü Üzerinde Gösterimi | Saha görseli / teknik çizim — kullanıcıya ait veri |
| UNDP Artış Metoduna Göre Gelecekteki Kış Dönemi Nüfus Değerleri Grafiği | Nüfus yöntem karşılaştırma grafiği; dış seri manuel |
| Kış Dönemi Nüfus Projeksiyon Sonuçlarının Karşılaştırılması | Nüfus yöntem karşılaştırma grafiği; dış seri manuel |
| UNDP Artış Metoduna Göre Gelecekteki Yaz Dönemi Nüfus Değerleri Grafiği | Nüfus yöntem karşılaştırma grafiği; dış seri manuel |
| UNDP Artış Metoduna Göre Gelecekteki Yaz Dönemi Nüfus Değerleri Grafiği | Nüfus yöntem karşılaştırma grafiği; dış seri manuel |
| Genel İş Akım Şeması ve Kütle Denge Sistemi (2039 Yılına Göre) | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Mekanik Ayırma Tesisi Genel Görünümü (Temsili) | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Mekanik Ayırma Tesisi İş Akım Şeması  (Hedef Yıl 2039) | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Kompost Tesisi İş Akım Şeması (Hedef Yıl 2039) | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Atıktan Türetilmiş Yakıt Hazırlama Tesisi İş Akım Şeması (Hedef Yıl 2039) | Saha görseli / teknik çizim — kullanıcıya ait veri |
| II. Sınıf Düzenli Depolama Tesisi İş Akım Şeması (Hedef Yıl 2039) | Saha görseli / teknik çizim — kullanıcıya ait veri |
|  | Saha görseli / teknik çizim — kullanıcıya ait veri |
| II. Sınıf Düzenli Depolama Taban ve Yan Yüzey Teşkili | Saha görseli / teknik çizim — kullanıcıya ait veri |
| II. Sınıf Düzenli Depolama Alanları Üst Örtü Teşkili | Saha görseli / teknik çizim — kullanıcıya ait veri |
| (a) Gaz Üretim Hızı ve (b) Kümülatif Gaz Üretimi (1.Hızlı Ayrışabilir Atık 2.Orta Derecede Ayrışabilir Atık 3.Yavas Ayrışabilir Atık ) | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Metan Gazı Oluşumu | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Kümülatif Metan Gazı Oluşumu | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| LFG Üretimi ve Geri Kazanımı | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Metan Geri Kazanımı, Oksidasyon ve Yayılım | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Yıllara Göre Oluşması Muhtemel Ortalama Aylık Sızıntı Suyu Miktarları | Aylık/yıllık su ve havuz grafiği |

### Uşak Nihai Fizibilite Raporu 21.04.2020_renkli.docx
40 içerik tablosu, 19 inline görsel nesne.

| Sıra | Kaynak tablo başlığı | Yeni program karşılığı |
|---:|---|---|
| 1 | Proje Alanı Sınır Koordinatları | Saha bilgisi — manuel koordinat/parsel/ölçü |
| 2 | Proje Yerinin En Yakın Yerleşimlere Mesafesi | Saha bilgisi — manuel koordinat/parsel/ölçü |
| 3 | Proje Ünitelerinin Alan Bilgileri | Saha bilgisi — manuel koordinat/parsel/ölçü |
| 4 | Mekanik Ayırma Tesisi’ ne Kabul Edilecek Atıklar | Tesis kabul kodu ve belge — manuel, tam kod matrisi açık |
| 5 | Biyometanizasyon Tesisine Kabul Edilecek Atıklar | Tesis kabul kodu ve belge — manuel, tam kod matrisi açık |
| 6 | Atıktan Türetilmiş Yakıt Üretim Tesisi’ ne Kabul Edilecek Atıklar | Tesis kabul kodu ve belge — manuel, tam kod matrisi açık |
| 7 | Projeden Faydalanacak Belediyenin Adrese Dayalı Nüfus Kayıt Sistemi Sonuçları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 8 | Aritmetik Artış Katsayıları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 9 | Geometrik Artış Katsayıları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 10 | Bileşik Faiz Metodu Artış Katsayıları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 11 | İller Bankası Metodu Artış Katsayıları | Nüfus projeksiyonu / yöntem karşılaştırması |
| 12 | Nüfus Projeksiyon Sonuçlarının Karşılaştırılması | Nüfus projeksiyonu / yöntem karşılaştırması |
| 13 | Kişi Başına Düşen Katı Atık Miktarı Projeksiyonu | Kişi başı atık projeksiyonu |
| 14 | 2019 Yılı Yaz Dönemi Atık Karakterizasyonu | 18 bileşen ve dönem/ortalama kompozisyonu |
| 15 | 2019 Yılı Kış Dönemi Atık Karakterizasyonu | 18 bileşen ve dönem/ortalama kompozisyonu |
| 16 | 2019 Yılı Yaz-Kış Ortalama Atık Karakterizasyonu | 18 bileşen ve dönem/ortalama kompozisyonu |
| 17 | Ortalama Katı Atık Kompozisyonu | 18 bileşen ve dönem/ortalama kompozisyonu |
| 18 | Toplam Atık Projeksiyonu ve Atık Türlerine Göre Dağılımı | Toplam/ilçe/bileşen atık projeksiyonu |
| 19 | Her Faaliyet İçin Her Bir Ünitede Gerçekleştirilecek İşlemler | Ünite türü, proje açıklaması ve yönlendirme |
| 20 | Ünitelerin Kapasiteleri | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 21 | Mekanik Ayırma Tesisi Kütle-Denge Sistemi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 22 | Biyometanizasyon Tesisi Kütle-Denge Sistemi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 23 | Atıktan Türetilmiş Yakıt Hazırlama Tesisi Kütle-Denge Sistemi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 24 | Düzenli Depolama Alanı Kütle-Denge Sistemi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 25 | Mekanik Ayırma Tesisine Gelen Atıkların Türlerine Göre Tesislere Dağılımı | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 26 | Biyometanizasyon Tesisi’ ne Yıllara Göre Giren Atık Miktarı ve Proses Sonucu Oluşan Ürün Miktarları | Rapor saha/teknik kayıt ve ilgili hesap tablosu |
| 27 | ATY Hazırlama Tesisleri İçin Gerekli Ekipmanlar | Ekipman listesi — tesis açıklaması ve resmî Ek-2 kanıtı |
| 28 | ATY Hazırlama Tesislerinde Hazırlanacak Yakıtın Özellikleri | ATY sekiz kalite sayısal kontrolü; ek izin/parti incelemesi |
| 29 | Atıktan Türetilmiş Yakıt Hazırlama Tesisi’ nin Kapasitesi | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 30 | k Değerleri Seçim Matrisi | Depo gazı L0/k saha girdisi; katsayı doğrulaması açık |
| 31 | Katı Atık Düzenli Depolama Alanlarına Gelecek Atık Miktarları | Yıllık ünite giriş/çıkış, ilk-hedef yıl denge, rota; lot kapasitesi |
| 32 | Depo Gazından Elektrik Enerjisi Üretim Hesabı | Gaz kohortları, yıllık gaz ve enerji tabloları |
| 33 | Biyometanizasyon Tesisi’ nde Oluşacak Biyogaz Miktarı ve Elektrik Enerjisi Üretim Hesabı | Gaz kohortları, yıllık gaz ve enerji tabloları |
| 34 | Yağış ve Buharlaşma Değerleri | Aylık yağış/ET girdileri ve su dengesi |
| 35 | Sızıntı Suyu Miktarları | Ünite suyu, aylık/yıllık su ve havuz ön hesabı; pik tasarım açık |
| 36 | Evsel Katı Atıkların Tipik Fiziksel Özellikleri | Nem/KM saha ölçümü ve proses verisi; eski oranlar alınmaz |
| 37 | Mekanik Ayırma Tesisinde Oluşacak Sızıntı Suyu Miktarı | Ünite suyu, aylık/yıllık su ve havuz ön hesabı; pik tasarım açık |
| 38 | Mekanik Ayırma Tesisinde Oluşacak Sızıntı Suyu Miktarı | Ünite suyu, aylık/yıllık su ve havuz ön hesabı; pik tasarım açık |
| 39 | İçme ve Kullanma Suyu İhtiyacı | Evsel su ve atıksu — manuel saha |
| 40 | Tesisler Yatırım Maliyeti | Maliyet, yıllık finans ve NBD; detay fiyat girdisi |

**Şekil karşılıkları:**

| Kaynak şekil | Yeni program karşılığı |
|---|---|
| Ovademirler Köyü’ ne Bağlı Tarla Kenarındaki Kulübe | Saha görseli / teknik çizim — kullanıcıya ait veri |
|  | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Proje Yerinin En Yakın Yerleşimlere Göre Konumu | Saha görseli / teknik çizim — kullanıcıya ait veri |
|  | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Rüzgârın Esme Sayılarına Göre Yıllık Rüzgâr Diyagramı | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Genelleştirilmiş İş Akım Şeması | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Nüfus Projeksiyon Sonuçlarının Karşılaştırılması | Nüfus yöntem karşılaştırma grafiği; dış seri manuel |
|  | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Genelleştirilmiş İş Akım Şeması ve Kütle Denge Sistemi (Hedef Yıl 2037) | Saha görseli / teknik çizim — kullanıcıya ait veri |
|  | Saha görseli / teknik çizim — kullanıcıya ait veri |
|  | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Mekanik Ayırma Tesisi İş Akım Şeması | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Biyometanizasyon Tesisi İş Akım Şeması | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Meşale Sisteminin Çalışma Prensibi | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Atıktan Türetilmiş Yakıt Hazırlama Tesisi İş Akım Şeması | Saha görseli / teknik çizim — kullanıcıya ait veri |
| Depo Gazı ve Biyogazdan Elektrik Enerjisi Üretim Tesisi İş Akım Şeması | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
|  | Saha görseli / teknik çizim — kullanıcıya ait veri |
| (a) Gaz Üretim Hızı ve (b) Kümülatif Gaz Üretimi (1.Hızlı Ayrışabilir Atık 2.Orta Derecede Ayrışabilir Atık 3.Yavas Ayrışabilir Atık ) | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Metan Gazı Oluşumu | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Kümülatif Metan Gazı Oluşumu | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Net Enerji Üretimi Grafiği | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Biyogazdan Net Enerji Üretimi Grafiği | Yıllık gaz/enerji grafiği; bazı ayrışma/oksidasyon grafikleri açık |
| Yıllara Göre Oluşması Muhtemel Ortalama Aylık Sızıntı Suyu Miktarları | Aylık/yıllık su ve havuz grafiği |

## Teslim ve açık konular
0.2.0: üretilebilen tablolar ve şemalar aynı hesap revizyonundan Word/PDF ve Excel paketine aktarılır. İşlem gören atığın fiziksel ürün karakterizasyonu, tüm ekipman çizimleri, haritalar, laboratuvar raporları, saha mühendislik ve izin belgeleri kullanıcı tarafından eklenir. Depo gazı k/L0, kompost/fermente ürün, sızıntı suyunun günlük/pik boyutlandırması ile açık mevzuat eklerinin tümü tamamlanmadan nihai rapor onayı verilmez.
