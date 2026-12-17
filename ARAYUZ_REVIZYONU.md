# NETEN WASTEPLAN PRO 0.3.0 Excel çalışma kitabı revizyonu

26 Kasım 2026 — kullanıcı geri bildirimi üzerine. İlk masaüstü sürümündeki uzun, tek seviyeli hesap tablosu ve ayrı formlar ana çalışma deneyimi olarak yeterli değildi.

## Ana çalışma düzeni

Özgün Örnek Projeksiyon.xlsx sayfasındaki A:IX başlık sırası gerçek hesap motoru üzerinde yeniden kurulmuştur. 2026–2062 Muş örneğinde 243 ana sütun, 37 yıl vardır. Boş 17 ilçe yuvası yerine gerçek ilçe sayısı, seçilmemiş tesis yerine dinamik tesis grubu kullanıldığından sabit 258 kolon zorunlu değildir. Tüm ara hesaplar açıldığında 1.093 sütun; ayrı ayrıntı sekmesinde bütün motor anahtarları korunur. Özgün Excel Referansı ayrı salt okunur sekmedir (258 sütun, 38 yıl; eski hata ve varsayımlar aktarılmadan).

| Kullanıcının istediği | Bu revizyondaki uygulama |
|---|---|
| Excel gibi çalışma | Ana açılış ekranı çalışma kitabı: birleşik grup/alt grup başlıkları, sütun harfi, satır numarası, yıl ve q sabit, yatay/dikey kaydırma |
| Aynı hesap akışı | Nüfus, nüfus %, ilçe atık, yanabilir/bakiye/özel/organik/ambalaj, toplam, azaltım, MA, ATY/BM/biyokurutma/KO/DD, araç, su/gaz, genel denge |
| Veriyi Excel gibi girme | Sarı girdi hücresi, F2/çift tıklama/klavye girişi, Ctrl+C/V aralık yapıştırma, Ctrl+Z geri al; formül ve hesap hücresi koruması |
| Tesis seçimine göre görünüm | Ayrı Tesis Seçimi çalışma sayfası; yıllık aktif/duruş, kapasite, giriş/çıkış profili ve rota; bağımsız yıl override |
| Proses hesaplarını görme | Yaş kütle varsayımlarının yıllık oranları ve gerçek giriş/çıkışları aynı satırda; gerçek bileşen/hedef akımı; teknik ayrıntı ayrıca açılabilir |
| Veri aktarımı | MEDAS ve manuel veri sayfaları; tek yıllık ortalama veya ağırlıklı dönem profili; 18 bileşen |
| Rapor ve dışa aktarım | Önceki rapor modülü korunmuş; Excel çıktısında aynı ana çalışma sayfası, grup başlıkları, renkler ve sabit kolonlar |

## Kabul testleri

31 otomatik test geçti; önceki 20 motor/rapor testleri korunmuş, 11 yeni çalışma kitabı testi eklenmiştir. Nüfus ve kişi başı atık tek/multi-hücre, yıllık hedef, kompost ön işlem oranı, kapasite, seçili tesis, genişletilmiş kolon kapsamı, özgün 258 kolon ve Excel birleşik başlık testleri başarılı.

37 yıllık Muş örneğinin ana Excel çıktısındaki 7.805 sayısal hücre bağımsız elektronik tablo motoru ile tekrar okunmuş; 9.732 temel motor formülü aynı sonucu vermiştir. Toplam 15.650 bağlı formül mevcut (ana ve motor sayfaları, çapraz bağlantılar birlikte); diğer ileri proses/rota çıktıları anlık değerlendirilen hesap ve formül izi olarak ayrıdır. Programın kendi hücre editörü ise kullanıcı girdisiyle motoru yeniden çalıştırır.

## Sınırlar

0.3.0 mühendislik inceleme sürümüdür. Windows 11 ortamı olmadığı için gerçek Windows EXE/GUI testi yapılamamıştır; kaynak, BASLAT.cmd ve DERLE.cmd paket içindedir. Sunulan PNG'ler aynı hesaplanmış çalışma sayfası modeli ve renk düzeninden üretilmiş önizlemelerdir, alınmış Windows ekran görüntüsü değildir.
Tam mevzuat/ileri proses formül doğrulaması ve tüm proses formüllerinin Excel içinde bağımsız yeniden çalışması henüz açık; önceki kısıtlar değişmemiştir. Rapor yapısı 2 referans rapordaki 10 bölüme göre korunur.
