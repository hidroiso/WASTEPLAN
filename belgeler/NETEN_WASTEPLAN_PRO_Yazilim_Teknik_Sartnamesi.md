# NETEN WASTEPLAN PRO
## Yazılım Teknik Şartnamesi

**İnceleme sürümü · 26 Kasım 2026 · Tam hesap akışı, modüler seçim ve fizibilite raporu çıktıları**

**Neten Çevre Dan. Müh. ve Ölç. Hiz. San. ve Tic. Ltd. Şti.**  
Mürsel Uluç Mah. 948. Cad. No:69/B Çankaya / ANKARA  
Telefon 0 312 480 52 80 · Faks 0 312 480 52 84

Bu şartname, Türkiye'deki belediye atıklarına hizmet veren entegre katı atık yönetim tesislerinin mühendislik ve fizibilite çalışmalarını kapsar. Bu sürümdeki gereksinimler Aşama 1 kaynak ve formül dokümanlarındaki açık kayıtlarla birlikte değerlendirilir. Formül kütüphanesinin tamamlanması ve NETEN onayı, nihai mühendislik kullanımına hazırlanmış sürümün ön koşuludur. Kullanıcının 26.11.2026 tarihli yapım talimatı üzerine inceleme amaçlı masaüstü sürümü geliştirilmiştir; doğrulanmamış sayılar bağlayıcı varsayılan yapılmaz ve açık mevzuat kayıtları korunur.

## 1. Platform, proje ve veri girişleri

| No | Gereksinim | Kabul koşulu |
|---|---|---|
| T01 | Bağımsız Windows 11 masaüstü uygulaması, Türkçe arayüz, verilen NETEN logosu ve firma bilgileri | Windows 11'de kurulum, proje açma, hesaplama ve dışa aktarma yapılır. Bağlantı kapalı testte kayıtlı proje ve kaynak sürümüyle aynı sonuç elde edilir. |
| T02 | Yetkili kullanıcı için proje, çalışma senaryosu, il/ilçe/belediye, kapsanan yerleşimler, sınır değişikliği, baz ve bitiş yılı, tesis işletme yılı tanımı | Aynı projede farklı nüfus ve tesis senaryoları yan yana karşılaştırılır. Coğrafi kod ve yıl her seride saklanır. |
| T03 | Nüfus ve kişi başı belediye atığı verisi için TÜİK MEDAS bağlantısı, resmî veri aktarımı ve manuel giriş | [MEDAS nüfus sayfası](https://biruni.tuik.gov.tr/medas/?kn=95&locale=tr) ve [MEDAS ana sayfası](https://biruni.tuik.gov.tr/medas/) açılır. Kullanıcının indirdiği `.xls`, `.xlsx` ve desteklenen CSV aktarımında birim, gösterge, yıl, coğrafya, toplam satırı ve boş yıl hücreleri önizlenir. Resmî erişim noktası ve veri sözleşmesi doğrulanırsa canlı sorgu devreye alınır. Bağlantı yokken dosya ve manuel giriş çalışır. |
| T04 | Nüfus serisi, kg/kişi-gün serisi, ölçülen toplanan/tesise gelen tonaj ve gömme kayıtları için bağımsız alanlar | Gerçek MEDAS dosyalarıyla Uşak 2024 kişi başı değer ve ilçe nüfus serisi okunur. 2024 atık değeri ile 2025 nüfus referans yılı korunur. Tonaj girmeden projeksiyon çalışır. Alternatif kantar girdisi kapsam ve yıl eşleşmesiyle tarihsel kişi başı değere dönüştürülür. Aynı akım iki kez sayılmaz. |
| T05 | Karakterizasyonda yıllık ortalama, tek ölçüm dönemi veya yaz/kış gibi birden fazla dönem | Projeksiyon hesabı tek yıllık ortalamayla çalışır. Resmî numune kampanyası ve Ek-3 raporlama şartları kendi kontrolünü korur. Dönemli hesapta gün ve akım tonajı ağırlıklarının toplamı, bileşen kapanışı ve temsil kapsamı gösterilir. |
| T06 | Yerel veri doğrulaması ve izlenebilirlik | Özgün dosya veya özeti, veri kaynağı, indirilme tarihi, ölçüm yılı, birim, belge/sayfa ve kabul eden kullanıcı izlenir. Boş ve resmî eksik veri işaretleri sıfıra dönüştürülmez. Türkçe ondalık ve binlik ayırıcı doğru okunur. |

## 2. Tesis modeli, kapasite ve yönlendirme

| No | Gereksinim | Kabul koşulu |
|---|---|---|
| T07 | Tesis ve hatların eklenmesi, çıkarılması, çoğaltılması ve dönemsel etkinlik yönetimi | Aynı türden iki ünite ayrı kapasite, proses parametresi, başlangıç ve bitiş tarihiyle çalışabilir. Tesis ağında kabul edilen atık kodu, akım türü ve ıslak/kuru baz tanımlıdır. |
| T08 | Aktarma, mekanik ayırma, kompost, biyokurutma, biyometanizasyon, ATY, düzenli depolama, gaz toplama/kullanım ve sızıntı suyu üniteleri | Her ünite kendi giriş, ürün, bakiye, ölçülen kayıp, stok ve çalışma takvimini raporlar. Ünite kapsamına göre su, KM, UKM ve enerji alanları gösterilir. |
| T09 | Akım yönlendirme, kapasite bölüşümü, devre dışı tesis ve harici lisanslı tesis yönetimi | Tarihli kapasiteye uyan akım tanımlı öncelikli güzergâha gider. Duruşta alternatif alıcı, izinli stok veya açık kalan akım raporlanır. Harici alıcının belge süresi, atık kodu, alım kapasitesi ve teslim/kazanım kanıtı kaydedilir. Alıcı kabulü belirsiz akım görünür kalır. |
| T10 | İzlenebilir iç geri devir ve seri üniteler | Devir ünite içi dengeye girer, tesis sınırı net akımlarında bir kez mahsuplaşır. Paralel paylaştırma toplamı girişi aşamaz. Çözülemeyen çevrim hesaplamayı ve senaryo onayını durdurur. Kaynak ve izlenen fraksiyon kimliği, nihai kazanımda mükerrer sayımı önler. |
| T11 | Yıllık ve ünite bazında yaş kütle, su, kuru madde, UKM ve enerji dengesi | Giriş ve çıkışlar, stok değişimi, harici su ve katkı, gaz/buhar, yıkama suyu ve ölçülen retler görünür. Negatif fiziksel akım veya tolerans dışı fark doğrulama hatası verir. Tolerans hesap birimi ve ölçüm hassasiyetiyle belgelenir. |
| T12 | Tasarlanan ve fiilen gerçekleşen kapasitenin izlenmesi | Kapasite t/saat, t/işletme günü ve t/yıl birimlerinden çalışma süresiyle dönüştürülür. Takvim ve işletme günü ayrımı korunur. Ortak hatlar birden fazla senaryoda kullanıldığında aynı anda kullanılabilir kapasite aşılmaz. |
| T13 | Senaryo karşılaştırması ve fizibilite | İşletmeye giriş, yönlendirme, toplam atık, geri kazanılmış çıktı, gömme, lot ömrü, kaynak/bakiye dengesi, elektrik/ısı, yıllık maliyet ve gelir aynı yıl üzerinden karşılaştırılır. CAPEX/OPEX, fiyat tarihi, para birimi, iskonto, nakit akışı, vergi ve satış kabulü proje girdisi olarak izlenir. |

### Tesis seçimi ve yıllara göre işletme durumu

Proje açıldığında kullanıcı **Tesis ve Ünite Seçimi** ekranında mevcut veya planlanan üniteleri kendisi belirler. Her proje farklı bir tesis bileşimi ve yönlendirme düzeniyle hesaplanabilir. Herhangi bir prosesin bütün projelerde zorunlu olarak mevcut olduğu varsayılmaz; seçilen konfigürasyonun uygunluğu ayrı denetlenir. Seçim, projenin hesap senaryosuna aittir.

| No | Gereksinim | Kabul koşulu |
|---|---|---|
| T33 | Tesis türlerini ve her ünitenin projeye dâhil olup olmadığını kullanıcı seçer. | Aktarma, ayrı toplama/geri dönüştürülebilir ayırma, mekanik ayırma, kompost, biyometanizasyon, biyokurutma, ATY, düzenli depolama, gaz toplama, meşale, elektrik/ısı üretimi, sızıntı suyu toplama/arıtma ve harici tesis seçenekleri bağımsız eklenebilir. Aynı türden birden fazla tesis veya hat farklı isim ve kimlikle tanımlanır. |
| T34 | Tesis envanteri ve işletme durumu birbirinden ayrı tutulur. | Her ünite için mevcut, yeni yatırım/planlanan, harici alıcı veya seçilmemiş kapsam bilgisi; tarih aralıklarıyla faal, henüz devreye alınmamış, geçici duruş, kapalı ve varsa kapanış sonrası izleme durumu tanımlanır. Dönem dışı atık kabul kapasitesi sıfırdır. Depolamanın atık kabulü kapanınca önceki gömme kayıtlarından türeyen gaz ve sızıntı suyu hesapları ve ilgili takip devam eder. |
| T35 | Yıl bazında işletmeye alma ve kapasite değişikliği. | Kullanıcı işletme başlangıç/bitiş tarihini, yıllık çalışma takvimini, kapasiteyi, etap/hat eklemelerini ve duruşları girebilir. Her yıl için mevcut ve kullanılabilir kapasite ayrı gösterilir; yıl içi işletme başlangıcı ve duruş süresi çalışma takvimine yansır. Geçmiş yıl sonuçları ve onaylanmış senaryolar değiştirilmez. |
| T36 | Modüler akım bağlantıları ve alternatif kabul noktaları. | Kullanıcı akımın bileşenini, kaynak ünitesini, sonraki üniteyi, payını/tonajını veya kapasiteye bağlı önceliğini seçer. Uygun harici lisanslı alıcı alternatif olarak tanımlanabilir. Payların ve tonajın mevcut akımı aşması engellenir. Kapasite aşımında kalan tonaj, tanımlı ve uygun alternatif rotaya veya stok/bekleyen akıma yazılır. Hiçbir atık seçilmeyen bir tesise otomatik kaybolmaz; tanımlanmamış uygunluk varsayılmaz. |
| T37 | Seçime göre yıllık hesap tablosu ve iş akım şeması. | Excel eşdeğeri ana ekran seçilen tesislerin bütün ara hesaplarını yıl satırları üzerinde otomatik oluşturur. Seçilmemiş tesis grupları sade görünümde gizlenebilir; tüm tesis görünümünde durumları görülebilir. Projeye dâhil fakat o yıl çalışmayan tesisin durumu, kapasitesi ve değişen güzergâhı görünür kalır. İş akım şemaları, denge, rapor ve Excel dışa aktarımı aynı seçimi ve senaryoyu kullanır. |
| T38 | Alternatif tesis kombinasyonları ve revizyon güvenliği. | Mevcut tesis, yeni ünite ilavesi, kapasite artışı, harici işlem ve farklı başlangıç yılı senaryoları aynı proje verileriyle karşılaştırılır. Üniteyi devre dışı bırakmak veya senaryodan çıkarmak tarihsel kaydı ve diğer senaryoları silmez. Yeni seçimle etkilenen hesaplar ve uyarılar yeniden üretilir; mevzuat hedefi uğruna proses verimleri değiştirilmez. |

**Örnek konfigürasyon (yalnız işlevsel sınama, Muş veya Uşak için tesis kararı değildir):**

| Tesis/ünite | 2026–2029 | 2030–2034 | 2035 ve sonrası |
|---|---|---|---|
| Mekanik ayırma | Mevcut, faal | Faal | Kapasitesi artırılmış |
| Kompost | Mevcut, faal | Faal | Faal |
| Biyometanizasyon | Seçilmemiş | Seçilmemiş | Seçilmemiş |
| Biyokurutma | Seçilmemiş | Seçilmemiş | Seçilmemiş |
| ATY | Planlanan, henüz devrede değil | Faal | Faal |
| Düzenli depolama | Faal | Faal | Faal |

Örnekte 2030 öncesinde ATY'ye giriş olmaz. Uygun yanabilir akım, kullanıcı tarafından tanımlanmış kabul edilebilir bir başka güzergâha ya da kapasite/rota eksiği bulunan akım olarak dengeye yansır. ATY devreye girince yalnız kabul edebildiği miktar gider; geri kalan kütle aynı yıllık tabloda başka rotada veya açık akımda görünür. Benzer şekilde iki mekanik ayırma hattı, iki kompost hattı veya birden çok depolama lotu ayrı ünite olarak seçilebilir.

Tesis seçimi için kabul testleri: (a) yalnız bir mekanik ayırma ve düzenli depolama konfigürasyonu, (b) kompost ve ATY'nin farklı tarihlerde devreye alınması, (c) paralel hat ve kapasite artışı, (d) bakım duruşu/harici alıcı, (e) atık kabulü kapanmış depolama sahasında gaz ve sızıntı suyu takibi. Her testte yıllık tablo, iş akım şeması, kütle dengesi ve dışa aktarım aynı senaryoyu göstermeli; belirsiz rota ile eksik uygunluk kanıtı açık kalmalıdır.

## 3. Mevzuat, güncelleme ve çıktılar

| No | Gereksinim | Kabul koşulu |
|---|---|---|
| T14 | Sürümlü mevzuat ve formül kütüphanesi | Her kayıt için kurum, resmî bağlantı, belge adı ve sürümü, yürürlük tarihi, madde/ek/sayfa, geçerlilik kapsamı, birimler ve doğrulama tarihi bulunur. Proje kural sürümünü sabitler. Sonuç kaydı kullanılan formül ve girdiye geri izlenebilir. |
| T15 | Mevzuat güncelleme modülü | Resmî `.gov.tr` kaynaklarındaki değişiklikler içerik özeti, yayım/yürürlük, değişen madde/ek ve etkilenen kurallarla incelemeye alınır. Yetkili NETEN onayından sonra yeni sürüm yayımlanır. Önceden onaylı proje eski sürümle yeniden üretilebilir. Çevrim dışı kullanıcı doğrulanmış güncelleme paketini içeri alabilir. |
| T16 | Uygunluk kontrolleri | %60 kapasite ve %15 bertaraf azaltımı farklı kapsam ve paydalarla çalışır. Süreli istisna ve ölçüm eksiği açıkça görünür. Her sonuçta dayanak ve uygun/uygun değil/değerlendirilemedi/uygulanmaz durumu vardır. ÇED, izin/lisans ve MET değerlendirmeleri proje kapsamı ve yürürlük tarihinden türetilir. |
| T17 | Genel ve ünite bazlı otomatik akım şemaları | Şema, hesapta kullanılan aynı yönlendirme kayıtlarından türetilir. Seçilen yıl/senaryo, akım miktarları, birimler, açık kalan akımlar ve harici hedefler görünür. PNG ve SVG dosyaları açılır ve metinler okunur. |
| T18 | Formüllü Excel, Word ve PDF raporları | Excel'de kullanıcı girdi değiştirip bağımlı hücrelerin yeniden hesaplanmasını doğrular. Word/PDF'de özet, mevzuat hükümleri, kaynak, akım şemaları ve denge tabloları yer alır. Bakanlık rapor formatları sürümüyle eşleşir. Belgeler aynı proje revizyonundan üretilir. |
| T19 | Arşiv, NAS, kullanıcı kilidi, otomatik yedek | Yerel ve NAS projesi açılır. İkinci eşzamanlı yazıcı oturum engellenir veya salt okunur açılır. Kopma sırasında son kabul edilmiş sürüm korunur. Yetkili kullanıcı kilit sahibi ve zamanını görür. Yedek geri yükleme tatbikatında aynı proje sürümü ve sonuç üretilir. |
| T20 | Revizyon ve kaynak kodu teslimi | Girdi, formül, mevzuat, yönlendirme, onay, kullanıcı ve zaman değişiklikleri eski/yeni değerlerle izlenir. NETEN; uygulama kaynak kodunu, derleme ve kurulum tarifini, veri formatı açıklamasını, doğrulama örneklerini ve bağımlılık lisanslarını teslim alır. |

### Program içi hesap akışı

| No | Gereksinim | Kabul koşulu |
|---|---|---|
| T21 | Programda ayrı bir **Hesap Akışı** ekranı. Excel'deki gibi yıllar satırlarda, hesaplar ve ünite grupları sütunlarda yer alır. | Seçilen senaryoda aynı ekranda nüfus, kişi başı atık, yıllık belediye atığı, karakterizasyon, ünite girişleri ve çıkışları, dış sevk, stok, düzenli depolama, gaz ve sızıntı suyu izlenir. Yatay kaydırmada yıl, dikey kaydırmada sütun başlıkları görünür. İlçe ve ünite ayrıntıları açılıp kapatılabilir. |
| T22 | Hesaplanan değerler için formül ve girdi takibi. | Kullanıcı bir sonuç hücresini seçince formülü, yerine konan değerleri, birimleri, veri ve formül kaynaklarını, uygulanan verim veya payı ve bağlı önceki/sonraki hesapları görür. Elle girilen, aktarılan ve hesaplanan değerlerin türü görünür. Eksik veri ve hesaplanmış sıfır ayrı gösterilir. |
| T23 | Yıllık tablo ile akım şeması arasında geçiş. | Seçili yıl, senaryo ve akım iki görünümde eşleşir. Bir ünitenin girdi, ürün, bakiye ve stok miktarları ile hangi hedefe ne kadar atık gittiği görünür. Duruş veya kapasite aşımında alternatif alıcıya, stoka veya bekleyen akıma giden tonaj izlenir. Ünite ve tesis toplamları T11 kütle dengesiyle eşleşir. |
| T24 | Hesap akışının yeniden hesaplanması ve Excel çıktısıyla çapraz kontrolü. | Yetkili kullanıcı bir girdiyi veya yönlendirmeyi değiştirdiğinde etkilenen sonuçları aynı zincirde izler. Ekran, şema ve formüllü Excel çıktısı aynı yıl, senaryo ve revizyonda aynı hesap sonuçlarını verir. Önceki proje revizyonu yeniden açılabilir. |

Referans doğrulamada Örnek Projeksiyon.xlsx dosyasındaki 2026 ana seri kullanılır. **90.253 t/yıl** ve **76.715,05 t/yıl** mekanik giriş izlenir; eski **52.563,05 t/yıl** düzenli depolama sonucu, kaynağı belli referans hücre değeridir. Formül dokümanı §9.5, ara yuvarlama olmadan 52.562,7521 t/yıl örnek depo rotasını, 20.027,1407 t/yıl açık rotayı ve 0 aritmetik denge farkını gösterir. Nihai alıcı, ön işlem ve depolama kabulü ayrıca doğrulanıncaya kadar bu değerler kesin tasarım değildir. Gerçek kabul edilmiş gömme kaydı, depo gazı ve sızıntı suyu hesaplarının ortak kaynağıdır; depolama toplamına bir kez girer. [Örnek Projeksiyon.xlsx](https://chatgpt.com/library?file_id=libfile_363d05c65cf4819190ea716a7a729393&account_id=personal)

### Tam Excel görünümü ve kapsam (bağlayıcı geliştirme kabul taslağı)

| No | İşlev | Kabul koşulu |
|---|---|---|
| T25 | **Tam hesap tablosu** varsayılan ana çalışma görünümü | Örnek Excel'in A:IX aralığındaki 258 sütunun işlevi, Matematiksel Formüller §9'da yer alan 19 gruba eksiksiz eşleşir. Kullanıcı 2025–2062 veya seçtiği bütün yılları, tüm aktif tesisleri ve tüm ara hesapları aynı tabloda yatay/dikey izler. Boş ilçe yuvaları gereksiz yere gösterilmez; kullanıcı yeni bölge/tesis eklediğinde grup dinamik genişler. |
| T26 | Ayrıntı seviyesi ve kullanıcı kontrolü | Üstte senaryo, yıl aralığı, tesis ve birim seçimi; altta bütün hesap akışı. Bir grup daraltılırsa özeti, açılırsa her bileşeni, her ilçeyi, tüm giriş/çıkışları ve formülleri görünür. “Tümünü genişlet” görünümünde hiçbir etkin hesap bir rapor ekranı arkasına gizlenmez. Yıl, grup başlığı ve ilk seçilen tanımlayıcı sütunlar sabit. Arama, doğrudan grup/hücreye gitme, senaryo farkı ve kullanıcı tarafından değiştirilebilir sütun genişliği. |
| T27 | Görsel kontrol, mutlak/yüzde denge ve akım kimliği | Girdi, formül sonucu, veri yok/beklemede, hata, mevzuat şartı ve saha kabulü metin+simgeyle ayırt edilir. Seçilen hücre sağ panelde denklemi, yerine konan sayıları, birimleri, kullanılan ham veriyi ve koşulları gösterir; önceki/sonraki hücreye doğrudan geçilir. Veri kaynağı, formül/kuralların sürümü ve onay tarihi izlenir. Hesaplanan sıfır ile eksik veri farklıdır. |
| T28 | Kaynaktan son adrese kadar izlenebilirlik | Her atık bileşeninin hangi ilçeden, hangi yılda geldiği; hangi tesisin hangi girişine dönüştüğü; ürün, ret, kayıp, iç devir, dış sevk, stok ve bekleyen rotalar görünür. Bekleyen akım sıfır veya geri kazanım sayılmaz. Ekran ve otomatik akım şeması aynı akım kimliğiyle eşleşir. Genel denge 0 olsa dahi bekleyen akım/izin kanıtı eksikse proje onaylanamaz. |
| T29 | Tam bağlı tablo seti | Yıllık tablo yanında nüfus yöntem karşılaştırması, 18 kategorinin ham karakterizasyonu ve ortalama/isteğe bağlı dönemli kompozisyonu; gaz kohort matrisi ve grafik, aylık/pik sızıntı suyu, mekanik su, gaz/enerji, araç ve yıkama; ekonomik çıktı ve diğer yeni modüller aynı projede sekmelerle açılır. Yıllık tablodan alt kayda çift yönlü bağlantı. Önceki Excel'deki 36 gizli sayfanın işlevi eski/alternatif senaryo ve kaynak envanterinde korunur; bozuk denklemler etkin seri olarak açılmaz. |
| T30 | Mevzuat hedefleri ve tesis seçimi birbirinden bağımsız | Bir yılın hedefi değişince tesislerin kabul miktarı, verim veya ürün verimi kendiliğinden değişmez. %60 kapasite açığı, %15 sertifika kıyas sonucu, fiilî kazanım ve bertaraf oranı ayrı sütun gruplarıdır. Ulusal politika göstergesi K08 bilgi amaçlıdır. Önerilen kapasite/yönlendirme değişiklikleri ancak yeni kullanıcı senaryosunda hesaplanır. |
| T31 | Tam Excel dışa aktarımı | Yıllık tablo ve bütün etkin alt tablolar formüllü Excel'de aynı sıra, yıl aralığı, kaynak ve hesap kimlikleri ile görünür. Hangi alanın özgün veri veya kabul olduğu işaretlenir. Elektronik tablo hata hücreleri ya da rotasız kütle onaylı sonuç olarak taşınmaz. Excel ile uygulama aynı hesap sürümü ve aynı girdi hassasiyetini kullanır. |
| T32 | Akış bütünlüğü kabulü | Matematiksel Formüller QA-10–18 senaryoları geçer. 2038–2062'nin 25 yılındaki negatif geri kazanılabilir bakiye hatası engellenir; 2026'daki 20.027 t/yıl rotasız kütle açık gösterilir. Devre dışı tesis, ara aktarma, çoklu hat, sezon ve harici alıcı testleri hiçbir kütleyi kaybettirmemelidir. |

**Ekran kurgusu — tam görünümün yatay grupları** (her grup genişletilebilir; tüm yıllarda aynı ardışık düzen korunur):

1. Yıl, nüfus, yöntem, kapsama oranı ve kg/kişi-gün.
2. İlçe atık miktarları, toplam ve 18 bileşenin ayrı tonajları; organik, yanabilir, bakiye, özel, ambalaj.
3. Ayrı toplama, mekanik ayırma giriş, bileşen, ürün ve bakiye.
4. Seçili proseslerin tamamı: kompost, biyometanizasyon, biyokurutma, ATY, her ünite örneğinin giriş/çıkışı, kapasitesi, ret ve dış sevki. Seçilmemiş tesisler gizlenebilir; seçilmiş fakat ilgili yılda faal olmayan tesis grupları işletme durumuyla görünür; aktif akımın hedefi açıkça yazılır.
5. Düzenli depolama: kaynağına göre gömme, t/gün ve t/yıl, m³/yıl, örtü, lot, kümülatif ve kalan kapasite.
6. Gaz ve enerji: depolama kohortları, toplam/CH₄ gazı, toplama ve kullanım, brüt/net elektrik ve ısı. Her yılın gaz ve enerji sonucu ilgili depo/reaktörün çıktısından alınır.
7. Su: aylık değerlerden yıllığa çıkılan yağış, sızıntı suyu, yıkama, temiz yağmur/drenaj, mekanik/proses atıksuyu, dengeleme havuzu ve arıtma.
8. Taşıma, maliyet, gelir, yatırım, yıllık denge ve mevzuat uygunluğu; kayıp, açık rota ve veri eksiği kayıtları.

**Örnek 2026 ekran bandı**, gerçek proje kararı olmayan test verisi (§9.5). Aynı yıl soldan sağa bir satırdır; aşağıda ekran genişliği için iki banda ayrılmıştır:

| Yıl | Nüfus | kg/kişi-gün | Toplam t/yıl | Ayrı toplama t/yıl | MA giriş t/yıl |
|---:|---:|---:|---:|---:|---:|
| 2026 | 259.735 | 0,952 | 90.253,000 | 13.537,950 | 76.715,050 |

| Yıl | Kompost giriş | Koşullu DD rotası | Net proses kaybı (test) | Bekleyen yanabilir | Bekleyen geri kazanılabilir | Denge farkı |
|---:|---:|---:|---:|---:|---:|---:|
| 2026 | 19.097,950 | 52.562,752 | 4.125,157 | 15.604,744 | 4.422,397 | 0,000 |

Birim t/yıl; ekranda bu iki bandın yanı sıra her tesisin tüm ara alanları, su ve gaz sonuçları da aynı yılın bağlantılı sütun grubudur. Hesaplanamayan veya onaysız veri görünür kalır. Örnek depo gazı, sızıntı ve enerji katsayıları gerçek saha verisi olarak doldurulmaz.

### Fizibilite raporuna doğrudan aktarım — kullanıcı referansları

26.11.2026 tarihinde alınan [Uşak Nihai Fizibilite Raporu (21.04.2020)](https://chatgpt.com/library?file_id=libfile_9051a74466848191a72079d2bdff7f8b&account_id=personal) ve [Balıkesir Nihai Fizibilite Raporu (03.01.2023)](https://chatgpt.com/library?file_id=libfile_7fd90133ef8c81919d6ff46e12c0aac8&account_id=personal) aynı 10 bölümlük rapor yapısını içerir. Kapak tabloları dışında sırasıyla 40 ve 57 içerik tablosu tespit edilmiştir. Bu raporlar çıktı biçimi ve işlev referansıdır; tarihsel mevzuat, katsayı ve proje bilgileri güncel resmî dayanak olarak kullanılmaz.

| No | Gereksinim | Kabul koşulu |
|---|---|---|
| T39 | Fizibilite raporu hazırlama temel kullanım amacıdır | Tesis yeri, atık kabul kodları, nüfus, atık projeksiyonu, tesisler, diğer üniteler, gaz/sızıntı suyu, yüzeysel su/atıksu, yeraltı suyu ve maliyet olmak üzere 10 bölüm. Ölçülmeyen saha verisi veya izin belgesi yerine uydurma değer yazılmaz. |
| T40 | Başlangıç ve hedef yıl kütle denge tabloları | Her tesis için kullanıcı seçili ilk/hedef yıl kapasite, girdi-çıktı, nihai rota, kayıp ve kontrol tabloları; yıllık tablolar bütün planlama dönemi için ayrı verilir. Proses ve destek ünitesi seçimi çıktıya yansır. |
| T41 | Nüfus/atık ve karakterizasyon rapor tabloları | Alan/yıl bazında TÜİK veya kullanıcı kayıtları, alternatif nüfus yöntemlerinin karşılaştırması, kg/kişi-gün, karakterizasyonun 18 bileşeni, bileşen ve ilçe tonajı. Tek yıllık ortalama veya isteğe bağlı dönemli karakterizasyon; ek yazlık/turizm hizmet nüfusu ve kişi-gün ağırlığı ayrı. |
| T42 | Genel ve ünite bazlı iş akımı, grafikler | Kullanıcı hedef yılı seçince o yılın gerçek hesaplanmış rota kayıtlarından şema; yıl bazında nüfus, gaz, enerji, sızıntı suyu grafik ve tabloları. Aynı alıcıya giden farklı akımlar ayrıntı tablosunda korunur. Açık ve bekleyen akım gösterilir. |
| T43 | Rapor veri girişi ve açık saha kayıtları | Saha/parsel/koordinat, mesafe, mülkiyet, ünite alanı, atık kodu, yardımcı ünite, drenaj, deşarj, hidrojeoloji ve fiyat tarihi alanı; eksik değer rapor taslağında işaretlenir. |
| T44 | Fizibilite dosya paketi | Seçili proje ve hedef yıl için düzenlenebilir Word, PDF, yıllık Excel, ilgili ünite tabloları, PNG/SVG iş akımları ve açık kayıt özeti aynı revizyondan oluşturulur. Word tabloları düzenlenebilir gerçek tablolar olmalıdır. |
| T45 | Örnek raporların kapsama denetimi | İki raporun bütün içerik tabloları ve şekilleri karşılık matrisiyle eşleştirilir. Eski sayısal kabul ve resmî dayanaklar ayrılır. Hesaplanamayan veya sahaya özgü öğeler açık kalır. |

## 4. Onay ve doğrulama sırası

1. Aşama 1 resmî kaynak ve formül incelemesi. Açık belge ve katsayı kayıtları somut kanıtla kapatılır veya projeye özgü parametre olarak gerekçeli biçimde onaylanır. Örnek Excel'in etkin hesap zinciri bağımsız sonuçlarla, diğer sayfaların durumu envanterle belgelenir.
2. NETEN Aşama 1 onayı. Formül sürümü, hangi uygulama koşullarına dayandığı ve örnek Excel'den ayrılan birim, yuvarlama ve senaryo kararları imzaya bağlanır.
3. Teknik şartname ve kapsam onayı. Windows dağıtım modeli, hesaplama teknolojisi, NAS arızası ve kilit politikası, rapor formatı ve tesis modülü kabul senaryoları belirlenir.
4. Sonraki geliştirme teslimleri. Gerçek MEDAS dosyaları, yıllık ortalama ve dönemli karakterizasyon, kapasite yetersizliği, devre dışı tesis, dış alıcı, değişen mevzuat ve geri yükleme senaryoları üzerinden test edilir. Her aşama ayrı kullanıcı onayıyla kapanır.

**Doküman durumu** İnceleme taslağı. 0.2.0 masaüstü uygulaması geliştirilmiş ve örnek hesaplar sınanmıştır. Windows kurulum, kapsamın tamamlanması ve nihai mevzuat/formül doğrulaması ayrı onay gerektirir.
