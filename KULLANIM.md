# NETEN WASTEPLAN PRO Masaüstü inceleme sürümü
**Sürüm 0.3.0 — 26 Kasım 2026 — Excel çalışma kitabı görünümü**

Neten Çevre Dan. Müh. ve Ölç. Hiz. San. ve Tic. Ltd. Şti.  
Mürsel Uluç Mah. 948. Cad. No:69/B Çankaya ANKARA  
Tel 0 312 480 52 80 · Faks 0 312 480 52 84

## 1 Çalıştırma

1. ZIP dosyasını normal bir Windows klasörüne çıkarın.
2. Bilgisayarda Python 3.10+ (Tkinter ile, Windows yükleyicisi) varsa **BASLAT.cmd** ile masaüstü uygulamasını doğrudan açın. Excel/MEDAS dosya kütüphaneleri paket içerisindedir. Temel hesaplama çevrim dışı çalışır. Program açılışta Excel benzeri çalışma kitabını gösterir.
3. Word/PDF fizibilite raporu, PNG ve tek dosya Windows derlemesi için bir kez **KURULUM.cmd** ile yazılım bağımlılıklarını kurun; internet bağlantısı gerekir. Bundan sonra aynı bilgisayarda BASLAT.cmd ile çalıştırın. Kütüphane yükleme yazılım kurulumudur, mühendislik kaynağı değildir.
4. **DERLE.cmd** Windows bilgisayarında kaynak kodundan `dist\NETEN_WASTEPLAN_PRO.exe` üretecek derleme tarifidir. Bu teslimde Windows ortamı bulunmadığından hazır EXE üretilmedi; DERLE.cmd Windows üzerinde henüz sınanmadı.
5. Fizibilite raporu taslağı ve örnek Excel ile şemaları **ornek_ciktilar** klasöründen uygulama açmadan inceleyebilirsiniz.

## 2 Ana çalışma ekranı

Program örnek Muş sınama projesini doğrudan **Atık Projeksiyonu** çalışma sayfasında açar. Bu, gerçek tesis tasarımı değildir. Yıl ve kişi başı atık sabit sütun; nüfus, nüfus payı, toplam atık, yanabilen, bakiye, tehlikeli/elektronik, organik, ambalaj, azaltım, mekanik ayırma ve seçili diğer tesislerin hesapları örnek Excel sırasıyla yatay devam eder.

- Sarı hücre doğrudan girdi; beyaz hesap; yeşil toplam; turuncu açık rota/kanıt veya hata uyarısı.
- Hücreyi seçip F2, çift tık veya yazmaya başlayarak düzenleyin. Formül çubuğundan da sarı hücrede değer değiştirebilirsiniz. Enter kayıt ve yeniden hesaplamadır. Ctrl+C / Ctrl+V ile tablo aralığını kopyalayın/yapıştırın. Ctrl+Z son çalışma sayfası değişikliğini geri alır.
- Nüfus/atık otomatik projeksiyon değerleri hesap hücresi; ilgili yıl için veri override girişi Nüfus Verileri/Atık Verileri sayfasındadır. Sarı örnek Muş nüfus ve q değerleri özgün yıllık seriden alınan doğrudan girdilerdir.
- Grup listesinden örneğin Mekanik Ayırma veya Kompost bölümüne gidin. Yıl ve q sütunları sabit kalır. “Tüm hesap ayrıntılarını ana sayfada aç” bütün motor kolonlarını aynı sayfaya ekler. Seçilmemiş tesisleri isterseniz ayrı görünümde açabilirsiniz.
- Tesis Seçimi: tesis seçili hücresine çift tıklayın; Evet/Hayır, tarih, kapasite, birim ve kaynak girin. Listede olmayan bir tesisi Evet yaparak ekleyin. Paralel hat için Tesis ekle. Proses Kabulleri tablosunda temel katsayıları, Atık Projeksiyonu'nda yıllık katsayıları girin.
- Yönlendirmeler sekmesinde gerçek kaynak, hedef, bileşen, pay ve öncelik. Ana akışta tanımlanmış rotanın yıllık payını düzenleyin. Kapasite, duruş ve uygun hedef değişince açık rotalar ayrı hesaplanır.
- Yıllık ambalajdan ayrı toplama hedefi (%) girişi, toplam atığa oranlanmış ambalaj hedefidir. Mevcut ambalaj miktarını aşarsa giriş reddedilir. Diğer bileşenlerin ayrı toplama oranları ayrı girilir. Bu oran nitelikli sıfır atık belgesi %15 bertaraf azalımıyla aynı değildir.
- Özgün Excel Referansı sayfası yalnız Muş örneği için özgün A:IX (258 kolon ve 38 yıl) önbellekli değerleri gösterir. Eski hatalar, formüller veya katsayılar yeni motora uygulanmaz. Referans ile yeni senaryo ayrı tutulur.
- Yeni proje düğmesiyle boş çalışma kitabı açın; Proje Bilgileri, Nüfus Verileri, Atık Verileri, Karakterizasyon ve Tesis Seçimi sayfalarında veri girebilirsiniz. İlçe/rota/profil ekleme düğmeleri çalışma kitabı üstündedir.
- Muş dosyasında nüfus, özgül atık ve karakterizasyon kullanıcının örnek Excel'indendir. 2026 kompost akımı bağımsız doğrulama senaryosudur. Tesis kapasitesi, gaz, su ve örtü katsayıları gerçek saha veya yasal değer **değildir**. Belirsiz nihai alıcı ve rotalar korunmuştur.

## 3 Yeni proje

1. Proje bilgileri, hizmet alanları ve yöntem. İlçe nüfus serisini MEDAS dosyasından veya manuel girin. İl geneli kg/kişi-gün göstergesini ortak veri olarak eşleştirin; nüfus ve atık yılını ayrı saklayın. İl toplam kantar tonajı birden fazla ilçeye kopyalanamaz.
2. Karakterizasyonda 18 oran %100 olmalıdır. Tek ortalama yeterlidir; birden çok dönem varsa tonaj ağırlığını girin. İsteğe bağlı yazlık/ek nüfus için Proje > Dönem / yazlık nüfus. Dönemlerin çakışmadığı kullanıcı tarafından doğrulanmalı, toplam takvim gününü aşamaz.
3. Tesisleri ekleyin. Bir tesis türü tekrarlanabilir. Faal/kapalı, dönem, kapasite ve bileşen kabulü ayrı kaydedilir. Proses girdileri ölçüm/deney/teknik kabul dayanağı ile girilir. Boş katsayı yerine program keyfî sayı koymaz.
4. Yönlendirme: AYRI ve KARIŞIK kaynaklarının rotası; prosesin Ürün, Bakiye, Ön işlem reddi, İkinci ürün ve varsa Proses suyu çıkışı; hedef, pay veya kalan ve öncelik. Fiziksel proses suyu t kütle akımıdır; sıvı alıcı ve arıtma bağlantısı ayrıca belgelenmelidir. Döngüsel geri devir şimdilik engellenir. Bileşen izleme, ürünün gerçek fiziksel/kimyasal analizi değildir.
5. Destek üniteleri: gaz/enerji ve sızıntı suyu için bağlı depolama lotunu ve saha katsayılarını girin. Önceki fiilî depolama yıllarını lot parametresine ekleyebilirsiniz. Atık kabul kapanınca geçmiş gömmenin gaz hesabı sürer.
6. Hesapla ve uyarılar. Mevzuat sayısal eşiği, nihai kazanım kanıtı ve kütle farkı ayrı.
7. Mevzuat / Çıktı → Rapor saha bilgileri, nakliye/yıkama, finans, mevzuat kıyas girdileri. Rapor hedef yılını seçin. **Fizibilite paketi** Word, PDF, Excel, genel ve tesis bazında SVG/PNG şekilleri tek ZIP olarak verir. Word ve PDF aynı tablo/şekil modeliyle, gönderilen iki rapordaki 10 bölüm sırayla hazırlanır.
8. Projeyi .neten olarak kaydedin. Yerel/NAS dosya yanında `.lock` tek yazar kilidi ve `NETEN_Yedekler` klasörü kullanılır. Açık ikinci oturum salt okunur olur. Yedekler önceki revizyonları içerir; program kapatıldığında kilidi kaldırılır. Çökmüş oturum kilidini canlı kullanıcı olmadığını doğrulamadan silmeyin.

## 4 Doğrulama ve kapsam

Bu bir **mühendislik inceleme sürümüdür**, nihai Bakanlık uygunluk/ÇED/çevre lisans karar sistemi değildir. Tamamlanan işlevler ve açık kalemler TEST_RAPORU.md ve belgeler/FIZIBILITE_RAPORU_KARSILIK_MATRISI.md'de yer alır.

- Excel dışa aktarımı Atık Projeksiyonu sayfasında aynı birleşik grup başlıkları ve veri renkleriyle açılır; ilk iki kolon ve dört başlık satırı sabittir. Projeksiyon ve kompozisyonun bağlı Excel formülleri dışa aktarılır; ana q ve uygun nüfus girdileri motor formül sayfasına doğrudan bağlıdır. Dinamik rota ve bazı ileri proses/lot/gaz/su değerleri ilk sürümde hesap anlık değerleri ve formül izleri olarak kaydedilir. Bu hücreler Excel'de düzenlenince tüm motor yeniden işlemez; değişikliği uygulamada yapıp tekrar çıkarın.
- Yaş kütle ve sınırlı fiziksel kompost, biyokurutma, biyometanizasyon ve ATY denge modelleri kullanıcı verisiyle çalışır. Detaylı KM/su/enerji, döngüsel geri devir, katı/sıvı ürün analizleri, detaylı kalite/tescil, tüm atık kodları, izleme/teknik uygunluk ve günlük pik havuz tasarımı henüz tamamlanmamıştır.
- Mevzuat kaynağı değişiklik kontrolü URL ve belge özeti (SHA256) izler; yalnız HTTPS gov.tr, alan dışı yönlendirme engellenir. Yeni metin/eklerin madde madde farkı, onaylı kural paketinin otomatik yürürlüğe alınması ve tam belge matrisi sonraki aşamadır. Bir belge değişimi hesap formülünü sessizce değiştirmez.
- TÜİK MEDAS bağlantıları açılır, kullanıcının indirdiği xls/xlsx/CSV önizleme/eşleme dahil aktarılır. Doğrudan canlı veri API akışı henüz doğrulanmış değildir.
- 2020 Uşak ve 2023 Balıkesir eski fizibilite raporlarının yalnız yapısı ve çıktı ihtiyacı dikkate alındı. Nihai rapor için saha/hidrojeoloji/izin, haritalar, ekipman ve kapasite gerçek verileri ve güncel resmî kontrol tamamlanır.
- Windows 11 arayüz/kurulum, ağ paylaşımında kopma ve çok kullanıcılı NAS testi bu Linux hesap ortamında yapılamadı. İlk Windows kullanımında bunlar ayrıca sınanacaktır.

## 5 Kaynak kodu

app.py: masaüstü ana arayüz; sheetgrid.py: çalışma kitabı kontrolü; workbook.py: dinamik Excel düzeni ve güvenli hücre düzenlemeleri; spreadsheet_export.py: birleşik başlıklı Excel çıktısı; engine.py: yıllık hesap motoru; dataio.py: dosya ve kaynak işlemleri; reportgen.py: fizibilite rapor modeli; flowview.py: otomatik akım şemaları; make_examples.py: örnek veri üretimi; tests: bağımsız kabul testleri. Belgeler resmî kaynak, formül ve teknik şartname sürümleridir. vendor klasöründe Excel okuma/yazma için paketlenmiş yazılım bileşenleri ve dağıtım bilgileri bulunur. NETEN proje kaynak kodu bu paketle teslim edilir.
