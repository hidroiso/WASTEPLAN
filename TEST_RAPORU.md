# NETEN WASTEPLAN PRO 0.2.0 — doğrulama ve teslim kapsamı

## Yapılan testler
26.11.2026 hesap ortamı: 20 bağımsız Python kabul testi geçti (tests/test_results.txt). Windows kullanıcı arayüzü ve .exe kurulum testi bu ortamda yapılamadı; sanal X ekran denemesinde yerel ekran bağlantısı kurulamadı. Uygulama kaynak kodu sözdizimi kontrolünden geçti.

| Test | Sonuç |
|---|---|
| Kullanıcının 3 gerçek MEDAS dosyası | Uşak nüfus 114, Uşak kişi başı atık 14, Muş kişi başı atık 14 kayıt; 2024 1,10 ve 0,94 |
| 2026 örnek nüfus ve atık | 259.735 kişi, 90.253,000 t/yıl, 76.715,050 t/yıl karışık giriş |
| 2026 kompost bağımsız matematik sınaması | 19.097,950 t/yıl giriş, 4.125,1572 net proses kütlesi/kayıp; 52.562,7521 t/yıl koşullu depolama |
| 2026 belirsiz rotalar | 20.027,1407 t/yıl bekleyen, ayrıca 13.537,95 t/yıl ayrı toplama nihai alıcı kanıtı yok |
| Yıllık akış 2026–2062 | 37 yıl, bu konfigürasyonda 962 dinamik hesap sütunu ve 8.214 ayrıntılı yönlendirme satırı; en yüksek mutlak genel denge farkı 5,83×10^-11 t |
| 2028 artık yıl | 366 gün, örnek ilçe yuvarlaması ile 96.051 t/yıl |
| Dinamik tesis/lot | Devre dışı kompost, kısıtlı kapasite, ara yıl kapanışı, alternatif rota, kalan izinli lot hacmi; kayıp/negatif akım üretilmedi |
| Kaynak ve proses | Fazla pay, döngü ve %100 olmayan karakterizasyon reddi; kompost KM, biyometanizasyon, gaz FOD başlangıcı, kapanış sonrası gaz, dönemli nüfus kontrolü |
| Mevzuat sayısal kıyas | %60 kapasite ve %15 bertaraf ayrı; ATY sınır eşitliği uygun değil, eksik kanıt nihai uygunluk çıkarmaz |
| Excel bağımsız yeniden hesap | LibreOffice Calc ile paket içi örnekten 9.732 hesap formülü tam yeniden üretildi; uyuşmayan sonuç 0. Diğer 25.859 hücre girdi veya anlık hesap izi. |
| Fizibilite örnek Word/PDF | 2026–2028 kısa sınama: 10 bölüm, 40 düzenlenebilir tablo, 9 şekil. Word 12 sayfa, PDF 13 sayfa; Word render edildi, sayfa kompozisyonları incelendi; PDF sayfa dışı metin yok. |
| Dosya kaydı | Tek yazıcı kilidi, ikinci oturum engeli, önceki revizyon yedeği, atomik yerel kayıt |
| Resmî kaynak filtresi | Yalnız HTTPS gov.tr; farklı alan/port engeli |

## Tamamlanmış temel işlevler

- Masaüstü uygulama kaynağı, Türkçe ekranlar, NETEN logosu.
- İlçe ve yıllık veri, karakterizasyon, dönem ve ek nüfus, tesis seçimi, dönemsel kapasite, yönlendirme, tam hesap tablosu, hücre izleri, genel ve ünite şemaları.
- Bağımsız proje kaydı, yedek ve senaryo karşılaştırması; gerçek MEDAS pivot aktarımı; açık akım ve eksik parametre işaretleri.
- Yaş kütle proses hesabı ve sınırlı fiziksel model; lot hacmi, saha parametreli gaz/enerji, aylık sızıntı suyu, taşıma ve finans ön hesapları.
- İki örnek fizibilite yapısına göre rapor taslağı; Excel, Word, PDF, PNG ve SVG dosyaları.

## Nihai ürün için açık kalemler

1. Windows 11 yerel GUI, derleme, kurulum ve kapsamlı kullanıcı kabul sınaması; NAS ağ kopması/çok kullanıcı senaryoları.
2. Mevzuat kütüphanesindeki A01–A06 açık kayıtlar. İmzalı genelge/ekler, güncel tam kod/izin/MET matrisi, fermente/kompost ürün koşulları, envanter katsayılarının sayısal satırları; hiçbir kesin saha katsayısı varsayılmadı.
3. Tüm proseslerin ayrıntılı bileşen/katı/su/enerji dengeleri, kapalı döngü/iç geri devir, gerçek fiziksel ürün kompozisyonu ve atıksu arıtım bağlantısı; günlük/olay bazlı pik havuz ve drenaj hesapları.
4. Tam formüle bağlı Excel aktarımı (mevcut bağlı projeksiyon ve kompozisyon formülleri doğrulandı, rota ve ileri proses sonuçları anlık iz).
5. TÜİK canlı arayüz/API sözleşmesi; mevzuat değişikliklerinin madde bazında karşılaştırılması ve onaylı kural paketi sürümü.
6. Saha/hidrojeoloji/harita, atık kodu ve lisans, ekipman, ölçüm ve maliyet verileri gerçek projeye göre sağlanmalıdır. Rapor, eksikleri doldurulabilir alan olarak çıkarır; nihai başvuru dosyasını otomatik onaylamaz.

Kütle farkı sıfır olması tek başına nihai izin veya geri kazanım uygunluğu değildir.

## Sürüm 0.3.0 — çalışma kitabı kabul testleri

Önceki 0.2.0 raporunda belirtilen motor testlerinin tamamı yeni sürümde yeniden çalıştırılmıştır. 11 ilave çalışma kitabı testiyle **31/31** test geçmiştir. Bkz. tests/test_results.txt ve ARAYUZ_REVIZYONU.md. Muş örneğinin yeni ana Excel görünümü, mevcut programın aynı hesap değerlerini 243 ana dinamik kolon halinde gösterir; 1.093 sütunlu genişletilmiş görünüm kullanılabilir.
