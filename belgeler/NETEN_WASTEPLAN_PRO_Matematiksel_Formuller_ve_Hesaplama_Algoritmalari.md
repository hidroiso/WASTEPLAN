# NETEN WASTEPLAN PRO
## Matematiksel Formüller ve Hesaplama Algoritmaları

**Neten Çevre Dan. Müh. ve Ölç. Hiz. San. ve Tic. Ltd. Şti.**  
**26 Kasım 2026 · Aşama 1 uçtan uca hesap akışı ve denge doğrulaması**

Kaynak kodları M01–M16 ve K01–K08, **NETEN WASTEPLAN PRO – Resmî Mevzuat ve Kaynak Kütüphanesi** dokümanındaki tam bağlantı, madde/ek, belge konumu ve doğrulama tarihine karşılık gelir. Bu dokümandaki “proje hesabı” matematiksel bağıntı veya dengeyi ifade eder. Bir formülün teknik dayanağı, sayısal parametrelerin kaynağından ayrı kayıt edilir.

| Tür | Hesap kaydı | Örnek |
|---|---|---|
| Bağlayıcı kural | Ölçülen veya tasarlanan büyüklüğü hükmün kapsamı, operatörü ve birimiyle karşılaştırır. | M01 eşiği, ATY kloru ve şartlı istisna |
| Resmî teknik yöntem | Kurumun yayımladığı teknik uygulamayı belirtilen kapsamda kullanır. | İLBANK nüfus yöntemi, Bakanlık saha su dengesi |
| Proje hesabı | Birim dönüşümü, mühendislik dengesi ve senaryo matematiği. | kg/kişi-gün ile yıllık tonaj, lot hacmi |
| Saha verisi ve mühendislik kabulü | Ölçüm, onaylı proje, sözleşme veya gerekçeli senaryo girdisi olarak sürümlenir. | Ayırma verimi, yağış serisi, işletme süresi, motor verimi |

Genel hesaplar yaş kütlede ton, hacimde m³, normal gaz hacminde açıkça tanımlanan referans sıcaklık/basınç ve nem bazında Nm³, enerjide MJ veya kWh kullanır. KM kuru madde, UKM uçucu kuru maddedir. `w` yaş baz nem fraksiyonudur. İşlem içinde fraksiyonlar 0–1 arasında tutulur. Sonuçlar aksi belirtilmedikçe sunumda yuvarlanır. Birim uyuşmazlığı, eksik parametre, sıfır payda ve kapsam çakışması ayrı doğrulama durumlarıdır.

## 1. Nüfus, atık ve karakterizasyon

| Kimlik | Eşitlik ve birim | Kaynak ve geçerlilik |
|---|---|---|
| PRJ-01 · Aritmetik | `a = (N₂−N₁)/(y₂−y₁)` [kişi/yıl], `N_y = N₂ + a × (y−y₂)` [kişi]. | Proje yöntemi, İLBANK İçmesuyu Etüt ve Fizibilite Şartnamesi Ek-1 ve K01 s. 5. Ölçüm yılları ve sınırlar karşılaştırılabilir, `y₂>y₁`. Durağan/azalan seri mümkündür. Negatif sonuç olursa senaryo geçersizdir. [İLBANK nüfus yöntemleri](https://www.ilbank.gov.tr/storage/uploads/files/icmesuyu-etut-fizb-tekn-sart.pdf) |
| PRJ-02 · Geometrik ve bileşik | `r = ln(N₂/N₁)/(y₂−y₁)`, `g = exp(r)−1`, `N_y = N₂ × exp(r × (y−y₂)) = N₂ × (1+g)^(y−y₂)`. | K01 s. 5 ve İLBANK İçmesuyu Şartnamesi Ek-1. Pozitif nüfus gerekir. Excel LOG10 ve bileşik faiz sayfaları farklı katsayı yuvarlaması yaptığından sonuçları ayrışır. |
| PRJ-03 · İLBANK | `p_ham = 100 × ((N₂/N₁)^(1/(y₂−y₁))−1)`, `p = min(3,max(1,p_ham))` [%/yıl], `N_y = N₂ × (1+p/100)^(y−y₂)`. | K01 s. 5–6. İLBANK yöntemi seçildiğinde kullanılan teknik şartname. Coğrafya, nüfus eğilimi ve alternatif yöntem kıyası belgelenir. Örnek Excel ara yüzdeyi iki ondalıkta yuvarlar. [Katı Atık Tesisleri Proje Teknik Şartnamesi](https://www.ilbank.gov.tr/storage/uploads/files/kati_atik_tesisleri_proje_teknik_sartnamesi_1660053317.pdf#page=5) |
| PRJ-04 · Dış senaryo | `N_y = N_(y−1) × (1+g_y)` veya doğrudan yıllık kişi serisi. | K02 TÜİK veri serisi veya belgeli kullanıcı girdisi. Excel'in UNDP başlıklı serileri örnek senaryodur. Oranların özgün kaynağı doğrulanmadan resmî Türkiye/ilçe projeksiyonu sayılmaz. |
| PRJ-05 · Hizmet nüfusu | `N_hizmet,b,s = N_(b,y) × kapsama_(b,s) + N_ek,b,s` [kişi]. Nüfus gün eşdeğeri `Σ(N_s × gün_s)/gün_y`. | K01 s. 5–6 ve K02. Sadece kapsama, kayıtlı nüfus ve ek nüfus tanımları çakışmıyorsa uygulanır. Turist-gece verisi doğrudan kişi-gün olarak girilebilir. |
| PRJ-06 · Kişi başı atık girdisi | `q_y` [kg/kişi-gün] TÜİK veya kullanıcı serisinden seçilir. Sabit senaryo `q_y=q_ref`; değişim senaryosu `q_y=q_ref×∏(1+g_t)`. | K01 s. 6 ve K02. Katsayı ve yılı proje kabulü. Kullanıcı MEDAS'tan kişi başı toplanan atık girerse ilgili akım **toplanan belediye atığı** olarak etiketlenir. Aynı toplama kapsaması ikinci kez uygulanmaz. |
| PRJ-07 · Kantar alternatifi | `q_y = 1000 × M_y/(N_hizmet,y × gün_y)` [kg/kişi-gün]. | Birim dönüşümü. Aynı yıl, hizmet alanı ve akım türü eşleşir. Tesise giren tonajdan elde edilen özgül değer “tesis girişi” olarak izlenir. Endüstriyel/harici akım ayrı tartılır. |
| PRJ-08 · Yıllık tonaj | `M_y = Σ_b Σ_s(N_hizmet,b,s × q_b,s × gün_s/1000) + M_ayrı,y` [t/yıl]. | K01 s. 5–6, K02 ve boyut dönüşümü. Bir yıllık ortalama varsa tüm yıl tek dönem. Mevsim varsa takvim günleri çakışmaz ve 365/366 güne kapanır. Ek kaynak, kişi başı veri içinde yer almıyorsa eklenir. Örnek Excel'in 365 sabitli ve ilçe bazında yuvarlamalı kuralı yalnızca karşılaştırma testinde aynen uygulanır. |
| PRJ-09 · Kaynak, toplama, tesis | Oluşan akımdan ayrı toplama, karışık toplama, toplama dışı ve stok çıkar. Toplanan akımdan yerel/harici tesis, izinli stok ve bekleyen akım çıkar. Her düğümde girdi miktarı ve stok denklemi kapanır. | Proje hesabı, M04–M05. Gerçek kantar varsa aynı senaryonun öngörü ve fiilî kayıtları ayrı gösterilir. |
| KAR-01 · Tartım | `m_j = Σ(brüt−dara)` [kg], `p_j=100 × m_j/Σm_j` [%]. | 2024/8 Kılavuzu §2.6 ve Ek-2; toplam pozitif, 18 bileşen, aynı numune ve kg bazı. [Bakanlık kılavuzu](https://webdosya.csb.gov.tr/db/cygm/icerikler/gng2024-8at-kkarakter-zasyonuklvz-20241219090945.pdf) |
| KAR-02 · Ek-3 | Bileşen yüzdeleri için numunelerin aritmetik ortalaması ve standart sapması. Örnek standart sapma halinde `√(Σ(p_i−p̄)²/(n−1))`. | Kılavuz Ek-3 s. 15. Kullanılan Excel sapma işlevinin resmî dosya karşılaştırması açık. `n<2` olduğunda örnek standart sapma boş kalır. |
| KAR-03 · Yıllık ortalama | Geçerli yıllık ortalama doğrudan kullanılır. Dönemli projeksiyonda `p_y,j = Σ(M_s×p_s,j)/ΣM_s`; `M_j=M_akım×p_j/100`. | Proje hesabı. Saha Ek-3 örnekleme çıktılarından ayrıdır. Akım ve tonaj ağırlıkları temsil gerekçesiyle belgelenir. Alt bileşenlerin paydasının toplam atık veya alt grup olduğu kayıt edilir. |

**MEDAS uygulaması.** Kullanıcının Uşak dosyasındaki 2024 değeri 1,10 kg/kişi-gün olup il düzeyi göstergedir. Nüfus referansı 2025 olabilir. Referans yılları ayrı tutulur ve seçilen `q` eğilimiyle ortak hesap yılına gelinir. İl değeri ilçe hizmet alanına uygulanıyorsa temsiliyet kabulü kaydedilir. Kantar serisi olmadan öngörü üretilebilir. Gönderilen örnekteki %0,68 eğilim Uşak için bir girdi kararı sayılmaz. K01'deki 0,5–2,0 kg/kişi-gün aralığı İLBANK şartnamesinin belediye evsel atık yaklaşımıdır. [TÜİK MEDAS](https://biruni.tuik.gov.tr/medas/?kn=95&locale=tr) · [İLBANK şartnamesi, s. 6](https://www.ilbank.gov.tr/storage/uploads/files/kati_atik_tesisleri_proje_teknik_sartnamesi_1660053317.pdf#page=6)

### MEDAS dosyalarıyla aktarım doğrulaması

Kullanıcının gönderdiği iki eski Excel dosyası bağımsız olarak okundu. Aşağıdaki değerler, ileride uygulamanın aktarım ekranını sınamak için kaynak dosyadan alınan beklenen sonuçlardır.

| Dosya ve kayıt kapsamı | Beklenen okuma | Hesap akışında denetim |
|---|---|---|
| `pivot_ilçe.xls`, Sheet0, A6:C119 | 2007–2025 döneminde 19 yıl × 6 ilçe = **114 ilçe-yıl kaydı**. İlçe adının sonundaki kod korunur. Aynı yıl grubunda, dolu ilk yılın ardından devam satırlarında yıl hücresi boştur. | Yıl, ilgili ilçe satırlarına kendi grubu içinde aktarılır. 2024 altı ilçe toplamı 375.310 kişi, 2025 toplamı 374.405 kişidir. İlçe toplamı ADNKS nüfusu olarak görünür. Proje hizmet alanı seçimi ve hizmet nüfusu ayrıca tanımlanır. |
| `pivot_atık.xls`, Sheet0, C5:D18 | Uşak-64 serisinde 2001–2024 arasında **14 gözlem**. Son gözlem 2024'te **1,10 kg/kişi-gün**. 2025 gözlemi bulunmuyor. | Kayıtlar il düzeyi, yılı ve kg/kişi-gün birimiyle aktarılır. Gözlenmeyen yıllar boş kalır. 2025 veya sonraki yıllar için kullanılan değer, seçilen senaryo ile hesaplanan tahmin olarak görünür. |

### Karakterizasyon ve ÇED kabul kontrolleri

| Kontrol | Beklenen sonuç |
|---|---|
| KAR-04 · Araç seçimi | 2024/8 Kılavuzu Tablo 3'ün ilk gün kontrolünde, 10 sefer içinden 1., 3. ve 6. geliş sırasına ait kayıtlar numuneye bağlanır. Seçim listesi ile alınan numuneler ayrı tarih ve sıra kaydında tutulur. Ek-4'ün dosya formülü açıldığında ayrıca doğrulanır. [Kılavuz, §2.6.1/C ve Tablo 3](https://webdosya.csb.gov.tr/db/cygm/icerikler/gng2024-8at-kkarakter-zasyonuklvz-20241219090945.pdf) |
| ÇED-01 · Kapasite eşikleri | Yalnız Ek-1 12(c) ve Ek-2 5(e) için uygun bir faaliyet örneğinde 0,99 t/gün bu iki kapasite eşiğini karşılamaz. 1 ve 99,99 t/gün 5(e) kontrolünü, 100 t/gün 12(c) kontrolünü karşılar. Toplam yıllık tonaj ve tesisin günlük kapasitesi ayrı girdilerdir. Diğer faaliyet ve mevzuat satırları ayrıca değerlendirilir. [2022 Ek listesi](https://webdosya.csb.gov.tr/db/nevsehir/icerikler/cevresel-etk--degerlend-rmes--yonetmel-g--ek-20220803132418.pdf) · [05.03.2026 değişikliği, md. 23–24](https://www.resmigazete.gov.tr/eskiler/2026/03/20260305-3.htm) |

## 2. Tesis akımları, mekanik ayırma ve hedef ölçümü

| Kimlik | Eşitlik ve birim | Kaynak ve geçerlilik |
|---|---|---|
| KD-01 · Tesis veya ünite dengesi | `Δ = ΣM_giriş + stok_baş − ΣM_çıkış − stok_son` [t/dönem], benzer biçimde su ve KM ayrı denklemle kapatılır. | Proje hesabı, M04–M05/M08–M10 işletme ve fizibilite. Aynı tesis sınırında iç devir mahsuplaşır. Açıklanamayan fark, fiziksel akım olarak başka düğüme atanmaz. |
| KD-02 · Kapasite | `M_i,max = (t/saat)_i × h_uygun,i`; dönem tasarım debisi `M_i/h_uygun,i` veya `M_i/gün_uygun,i`. | Proje hesabı. Bakım, vardiya ve takvim ayrımı; ortak ekipman ve eşzamanlı kapasite. Fiilen kabul edilecek kütle, stok ve lisans sınırıyla kısıtlanır. |
| KD-03 · Yönlendirme | Her kaynak/fraksiyon için `Σ_j M_i→j + ΔS_i + M_bekleyen = M_i,uygun`. | Proje hesabı ve M04–M05 kabul hükümleri. Akımlar, onaylı öncelik, kapasite, malzeme uyumu ve dönem durumuna göre dağıtılır. Devre dışı tesisin kapasitesi o dönem sıfırdır. Bekleyen akım ayrıca görünür. |
| MA-01 · Seçicilik | `M_j,k = M_giriş,k × s_j,k`; `Σ_j s_j,k = 1`, `0≤s_j,k≤1`. | M09 md. 10–11 ve Ek-5, kütle dengesi proje hesabı. `k` bileşen, `j` ürün/bakiye; matris kantar, numune, test veya gerekçeli proses verimine dayanır. Her kütle fiziksel bir çıkışa veya stoğa atanır. |
| MA-02 · Saflık ve verim | Bileşen yakalama `M_j,k/M_giriş,k`, saflık `M_j,k/Σ_k M_j,k`, ürün kütle verimi `M_j/M_giriş`. | Proje hesabı. Aynı numune temsili ve zaman aralığı. Katalog garantisi, saha testi ve hedef parametresi ayrı saklanır. |
| HE-60 · Tasarım | `100 × M_geri_kazanılabilir,2035 / M_toplanan_belediye,2035`. | M01, Geçici Md. 1/1. Bu oran maddenin mühendislik uygulama hesabıdır. Pay, belgeli tasarım ve aynı 2035 girdisi üzerinden nihai kazanıma ulaşabilir kütleyi içerir. Tesisteki fiziksel kapasiteler ve dış alıcılar kanıtla izlenir. Alıcının hukuken sayılabilirliği doğrulanmadıysa ayrı şartlı satır. |
| HE-15 · Belge girdisi | `100 × (M_bertaraf,referans−M_bertaraf,değerlendirme)/M_bertaraf,referans`. | M02 Ek-4 A/B. Matematiksel azalma hesabı. Kapsam ve dönem usulüne uygun, karşılaştırılabilir kayıt, referans tonaj >0. Sonuç %15 eşiğine ayrı bakılır. Güncel belge puanlaması teyit edilene kadar yalnız gösterge. |

Tahmini hedef açığı pozitifse, aynı verimlerle karşılanamayan kütle, tıkanan ünite ve dönem gösterilir. Verimler HE-60/HE-15 sonucunu tutturmak için değiştirilmez. Yakalama, stoklama, hazır ürün veya harici sevk hareketi tek başına nihai kazanım kanıtı sayılmaz.

## 3. Kompost, biyokurutma, biyometanizasyon ve ATY

M08 ve M09 tebliğleri, proses kabulü ve kalite kontrolü için hukuki dayanak sağlar. Aşağıdaki denge bağıntıları proses performansı hesabıdır. Nem, biyobozunma, KM/UKM ve enerji girdilerinde aynı besleme ve aynı dönem kullanılır.

### Kompost

Kompost Tebliği Ek-4, belediye atığı işlenecekse nüfus ve atık projeksiyonu, kabul kodları, proses ve ekipman bilgisi, gaz/sızıntı suyu/atıksu yönetimi, yağmur suyu ve maliyet analizini ister. Tebliğ, giriş atığı ve işletme şartları ile ürün kullanımını düzenler. Ek-2, 2020’de yürürlükten kaldırılmıştır. Madde 11, yığın sıcaklığının günlük ve nemin haftalık izlenmesini ister. Madde 12 ve 13, ürünün kullanımı ve piyasaya arzı için Tarımda Kullanılan Organik, Mineral ve Mikrobiyal Kaynaklı Gübrelere Dair Yönetmeliğe atıf yapar. [Kompost Tebliği](https://webdosya.csb.gov.tr/db/cygm/icerikler/tbl-29286kompost-20201001155023.pdf) · [Ekler ve Ek-4, madde 1–9](https://webdosya.csb.gov.tr/db/cygm/icerikler/tbl-29286kompost_ek--20201001155056.pdf)

| Hesap | Denklem | Uygulama |
|---|---|---|
| KO-01 Karışım ve nem | `KM_i = M_i × (1 − w_i)` ve `w_karışım = (Σ M_i × w_i + V_su × ρ_su) / (Σ M_i + V_su × ρ_su)` | Yaş kütle t, su m³, `w` yaş bazda oran. Yapı malzemesi ve geri devreden eleme üstü, reaktör girişinde görünür. |
| KO-02 Kuru ve organik madde | `UKM_i = KM_i × f_UKM,KM,i`. `UKM_son = UKM_besleme × (1−f_bozunma) − UKM_diğer_çıkış`. `KM_ürün = UKM_ürün + sabit_katı_ürün`. | Bozunma oranı kuru organik madde bazında. Ön ayırma sonrasındaki reaktör girişini kullan. Mineral/sabit katı, elemeye ve sızıntı suyuna ayrılan kuru maddelerle dengelenir. |
| KO-03 Yaş ürün ve su | `M_ürün = KM_ürün/(1−w_ürün)`. `M_su,ürün = M_ürün−KM_ürün`. | Buharlaşma, sızıntı suyu, atıksu, numune ve stok ayrı akım. Oksijen içeren hava akımı eklenmeden biyokütle kaybı doğrudan toplam baca gazı kütlesi sayılmaz. |
| KO-04 Brüt ve net performans | `Y_net = M_satılabilir_ürün / M_taze_atık`. `Y_reaktör = M_reaktör_çıkış / M_reaktör_besleme`. | Ürün, uygunsuz ürün, ön ayırma reddi, eleme üstü dış çıkış ve iç geri devir ayrı tutulur. Net ürün verimi katkılarla yükselirse kaynakları kütle dengesinde göster. |
| KO-05 Karışım C/N | `C/N = Σ(KM_i × f_C,i) / Σ(KM_i × f_N,i)` | C ve N ölçümleri aynı kuru bazda olmalıdır. Kalite analizi ve tesis proses hedefi ayrı kaydedilir. |

**Kayıplar.** Mevzuatta her kompost tesisine uygulanacak sabit bir yaş kütle veya kuru organik madde kayıp oranı doğrulanmadı. Kantar, gelen/çıkan nem ve UKM, eleme retleri, ek su ve katkı verileriyle kütle kapanışı kurulur. İşletme verisi yoksa pilot veya teknolojiye ve beslemeye özgü belgeli senaryo girdisi gerekir. TBB teknik el kitabı yaş ve kuru karışım dengelerini gösterir. [TBB Katı Atık Geri Dönüşüm ve Arıtma Teknolojileri El Kitabı, denklem 4.2–4.4](https://www.tbb.gov.tr/sites/default/files/online/kitaplar/kati_atik_teknolojileri/files/basic-html/page131.html)


### Biyometanizasyon

Tebliğ madde 11, sızdırmaz reaktör, gaz depolama/arıtma, gaz kaçağı erken uyarısı, süreç izleme ve uygun gaz kullanımını düzenler. Kullanılmayan biyogaz uygun meşalede yakılır. Sıvı ihtiyacı mümkün olan azami oranda sıvı fermente ürünün geri devrinden sağlanır. Madde 13’e göre kuru maddesi %15’e kadar olan ürün sıvı fermente ürün sınıfındadır. Sıvı veya katı ürünün kullanımında Tarımda Kullanılan Organik, Mineral ve Mikrobiyal Kaynaklı Gübrelere Dair Yönetmelik uygulanır. Bakanlığın ek paketindeki Ek-3 tablosunda yer alan kalıntı biyogaz potansiyeli kararlılık ölçümüdür. Beslemenin üretim BMP’si ayrı testtir. [Tebliğ, madde 11–13](https://webdosya.csb.gov.tr/db/cygm/icerikler/tbl-29498mabbfuy-20200923173058.pdf) · [Tebliğ ekleri](https://webdosya.csb.gov.tr/db/cygm/icerikler/tbl-29498mabbfuy-ek-20200923173118.pdf)

| Hesap | Denklem | Uygulama |
|---|---|---|
| BM-01 KM ve UKM | `UKM_i = M_i × 1000 × f_KM,i × f_UKM,KM,i` [kg UKM/dönem] | `M_i` t yaş. UKM/KM ile UKM/yaş payları ayrı alanlardır. Ön ayırma kayıpları sonrasındaki besleme kullanılır. |
| BM-02 Metan | `V_CH4 = Σ(UKM_i × BMP_i × f_gerçekleşme,i)` [Nm³] | BMP birimi Nm³ CH₄/kg UKM. `f_gerçekleşme` test potansiyelinden sahaya geçiş içindir. Gerçekleşmiş özgül verim kullanılırsa katsayı tekrar uygulanmaz. |
| BM-03 Biyogaz | `V_biyogaz,i = V_CH4,i / x_CH4,i` veya `UKM_i × Y_biyogaz,i`. `V_CH4 = Σ V_biyogaz,i × x_CH4,i` ise ikinci yolun metan çıktısıdır. | Ölçüm veya öngörü metan fraksiyonu, kuru/yaş gaz ve standardizasyon koşulu bildirilir. Karışım metan oranı gaz hacmiyle ağırlıklandırılır. |
| BM-04 Fermente ürün ve ayırma | `M_besleme + M_ek_su + M_devir = M_fermente_ham + M_gaz + M_diğer + ΔM_stok`. `M_fermente_ham = M_katı + M_sıvı + M_ayırma_kaybı`. | Gaz hacmi, bileşime ve referans koşullarına göre kütleye çevrilir. Sıvı geri devri tesisin net ürün çıkışında mahsup edilir. Katı-sıvı ayırmada yaş kütle ve kuru madde kapanışları ayrı yapılır. |
| BM-05 Elektrik ve ısı | `E_net = V_CH4,motor × AID_CH4 × η_e / 3,6 − E_iç`. `E_ısı = V_CH4,motor × AID_CH4 × η_th / 3,6` [kWh]. | Öz tüketim, meşale, gaz arıtma ve reaktör ısı gereksinimleri ilgili akımlara işlenir. |

**Resmî kılavuz örneği.** Bakanlıkta yayımlanan kılavuzdaki model tesis tablosunda orta yağlı yemek artığı için %16 KM, KM’de %87 OKM, **680 Nm³ biyogaz/t OKM** ve **%60 CH₄** verilir. Bu hammadde senaryosunda yaklaşık **56,8 Nm³ CH₄/t yaş atık** elde edilir. Aynı tablodaki biyolojik atık örneği %40 KM, KM’de %50 OKM, 615 Nm³ biyogaz/t OKM ve %60 CH₄ ile **73,8 Nm³ CH₄/t yaş atık** verir. Bu iki satır model varsayımıdır. Belediye organik akımı için sabit verim doğrulanmadı. [Bakanlık Biyogaz Kılavuzu, §2.3.4.1 ve model tesis hammadde tablosu](https://webdosya.csb.gov.tr/db/cygm/editordosya/biyogaz%20kilavuzu%20pdf.pdf)

### Biyokurutma ve ATY

| Kimlik | Hesap | Kaynak ve uygulama |
|---|---|---|
| BK-01 · Kuru katı | `KM_g = M_g(1−w_g)`; `KM_ürün = KM_g + KM_katkı − KM_bozunan − KM_ret − KM_diğer − ΔKM_stok` [t KM]. | K06 Atık Yönetimi §8.2.1.2, M09 m. 10–11 ve proje dengesi. Biyolojik ısı ve kuru organik madde kaybı birlikte modellenir. Ölçüm veya pilot veri gerekir. |
| BK-02 · Çıkış kütlesi ve su | `M_ürün = KM_ürün/(1−w_ürün)`; `M_buhar,net = M_su,giriş − M_su,ürün − M_su,ret − M_su,sızıntı − ΔM_su,stok` [t]. Önemli reaksiyon suyu ayrı girdiye işlenir. | Proje dengesi, K06. Nem 0–1 aralığı ve `w_ürün<1`. Çıkışta termal ve fiziksel enerji hesabı yapılır. |
| BK-03 · Isı bilançosu | `Q_biyolojik + Q_haricî = Q_buharlaşma + Q_duyulur + Q_kayıp + ΔU` [MJ]. `Q_buharlaşma = m_buhar,kg × h_fg`. | Proje hesabı, K06. Sıcaklıkta suyun buharlaşma entalpisi, besleme, hava, tesis ve egzoz durumu belgelenir. Elektrik tüketimi ayrı sayaçta tutulur. |
| ATY-H01 · Katı, su ve enerji | `M_uygun ATY` eleme ve kurutma sonrası uygun ürün akımıdır. `E_yakıt = M_ATY,kg × AID_ürün` [MJ]. Aynı teslim bazındaki `AID_karışım = Σ(m_i×AID_i)/Σm_i` ön tahmindir. | M10 md. 6–12, Ek-3 Tablo 4 ve proje dengesi. Ürün analizi, karışım hesabı ve alıcı uygunluğu ayrı. |
| ATY-H02 · Kalite dönüşümü | `Hg_µg/MJ = Hg_mg/kg × 1000 / AID_MJ/kg`; `metal_mg/MJ = metal_mg/kg / AID_MJ/kg`. | M10 Ek-3 s. 26 ve değişiklikler. Numune, ısıl değer ve metal analizi aynı bazda olmalı. Klor, nem ve PCB için kütle bazlı eşleşme aranır. Yasal “>” ve “<” sınırları ekranda yuvarlama öncesi uygulanır. |

Biyokurutmanın nem giderimi, kompostun biyolojik stabilizasyonu, biyometanizasyonun anaerobik gaz üretimi ve ATY'nin ürün uygunluğu farklı çıktılardır. Bir ünitenin öngörülen çıktısı sonraki ünitenin kabul şartını otomatik karşılamaz. Verim, gaz bileşimi ve termal parametreler kayıt başına kaynak ve kapsamla izlenir.

## 4. Düzenli depolama, gaz ve enerji

| Kimlik | Formül ve birim | Kaynak ve uygulama |
|---|---|---|
| DD-01 · Lot hacmi | `V_atık,y = M_gömülen,y / ρ_y` [m³/yıl]. `V_dolum,y = V_atık,y + V_günlük ve ara örtü,y + V_diğer,y`. | M06 md. 11, 16–17, K01 s. 6 ve 9–12. Yoğunluk gömülen akımın yaş kütlesi ve sıkışmış saha hacmi bazında t/m³. Taban, nihai örtü ve izinli geometri aynı kapasite sınırına iki kez işlenmez. |
| DD-02 · Örtü | `V_örtü,y = Σ(A_örtülen,y,j × h_j)`. | Proje hesabı. `A` m² ve `h` m. Katmanlar için md. 17 ve onaylı saha detayı. Günlük, ara ve nihai örtüler ayrı kademeler. |
| DD-03 · Lot ömrü | `V_kalan,y = V_kalan,y−1 − V_dolum,y`. İlk kapasite aşım yılında, yıl içi sabit giriş kabulüyle dolana kadar zaman payı `V_kalan,y−1 / V_dolum,y`. | Proje hesabı. Etap başlangıcı ve izinli net hacim belgelenir. Aşım tonajı bir sonraki uygun lota, lisanslı dış tesise veya açık akıma gider. |
| DD-04 · Yoğunluk referansı | İLBANK Tablo 2.1’de depolama alanında sıkışmış evsel atık 360–510 kg/m³ ve iyi sıkışmış evsel atık 600–750 kg/m³. | K01 s. 6. Atık türü, sıkıştırma seviyesi, kabul nemi ve ölçüm saha verisiyle doğrulanır. Tesis bakiyesi için yoğunluk proje özelidir. [İLBANK Tablo 2.1](https://www.ilbank.gov.tr/storage/uploads/files/kati_atik_tesisleri_proje_teknik_sartnamesi_1660053317.pdf#page=6) |

### Depo gazı oluşumu ve kullanımı

**Mevzuat.** Atıkların Düzenli Depolanmasına Dair Yönetmelik madde 8, biyobozunur atık kabul eden tesislerde gazın toplanıp enerji üretiminde kullanılmasını, ekonomik değilse meşalede yakılmasını düzenler. Madde 17 üst örtü ve gaz drenajı, madde 25 gaz izleme çerçevesini verir. Bakanlığın KSTK kılavuzu birinci derece modelleri, LandGEM ve GasSim dâhil, teknik seçenek olarak sayar ve saha uygunluğuna dikkat çeker. TÜİK ulusal envanterinde katı atık depolama kategorisinde Tier 2 kullanılır (Ulusal Envanter Belgesi, Tablo 1.4 ve bölüm 7.2). [Yönetmelik, madde 8, 17 ve 25](https://webdosya.csb.gov.tr/db/cygm/icerikler/yon-27533duzenl-depolama20210319-20210322144246.pdf) · [KSTK Kılavuzu, s. 38](https://webdosya.csb.gov.tr/db/ced/haberler/turkiye-kstk-kilavuzu-20220603114950.pdf) · [TÜİK 1990–2024 envanter bülteni](https://veriportali.tuik.gov.tr/Bulten/Index?dil=1&p=Sera-Gazi-Emisyon-Istatistikleri-1990-2024-58000) · [TÜİK Ulusal Envanter Belgesi](https://veriportali.tuik.gov.tr/api/en/data/downloads?p=JVSHxxkjVtG10l1zasJcCZOWRMbdr7YAKk8PLtuGOw3KfcUM2XY9OizxYA3QOPREEQVDi8OHiXW1VZAYHOt7y6S%2F0BlK4tA%2B5jQgmat1IR51R%2FHwdKycznrn0fq4i1d4&t=y)

**DG-01 · Birinci derece kohort hesabı.** NETEN proje hesabı, her gömme döneminin ve bileşenin metan potansiyelini ayrı izler. `a` ve `b`, atığın seçilen gömme tarihi ve varsa gecikme sonrasındaki, sıfır altına inmeyen dönem başı ve sonu yaşıdır. `M_i,c` gömülen yaş tonaj, `L0_c` ömür boyu metan potansiyeli [Nm³ CH₄/t yaş atık], `k_c` bozunma sabiti [1/yıl].

```text
V_CH4(t1,t2) = Σ_i,c M_i,c × L0_c × [exp(−k_c × a_i) − exp(−k_c × b_i)]
```

Bu ifade, varsayılan başlangıç zamanlaması açıkça girilen birinci derece eğrinin dönem integrali olarak kullanılır. Yıllık toplam ve saatlik debi ayrı saklanır. `L0` ile DOC tabanlı potansiyel aynı kütleye iki ayrı üretim olarak uygulanmaz. DOC tabanlı potansiyel kullanılırsa `m_CH4,pot = M × DOC × DOCf × MCF × F × 16/12`. Burada `DOC` t C/t atık, `DOCf` bozunabilir DOC payı, `MCF` metan düzeltme katsayısı, `F` depo gazının hacimce metan payıdır. Sonuç t CH₄’tür. Metan hacmi aynı referans koşullarında yoğunlukla dönüştürülür. Bu denklemdeki `F` zaten metan potansiyelini verir. Aynı metan oranı toplam gazdan metana ikinci kez çevrim için çarpılmaz.

| Hesap | Denklem | Kontrol |
|---|---|---|
| DG-02 Gaz ve yakalama | `V_depo_gazı = V_CH4 / x_CH4`, `V_toplanan = V_depo_gazı × η_toplama` | Gaz bazları aynı. `0 < x_CH4 ≤ 1`, `0 ≤ η_toplama ≤ 1`. Mevcut tesiste sayaç ve metan analiziyle kalibrasyon yapılır. |
| DG-03 Gaz tahsisi | `V_toplanan = V_motor + V_meşale + V_diğer + ΔV_stok` | Rehberin saha dengesi ayrıca göç, yüzey kaybı ve örtü oksidasyonu bileşenlerini içerir. Fiziksel gaz miktarı ve envanter emisyonu farklı çıktılardır. |
| DG-04 Brüt ve net elektrik | `E_brüt = V_CH4,motor × AID_CH4 × η_e / 3,6` [kWh], `E_net = E_brüt − E_iç` | AID MJ/Nm³ ve hacim Nm³. Motor kullanılabilirliği gaz tahsisinde işlendiyse ikinci kez düşülmez. Ortalama güç `E / dönem saati`, çalışma gücü `E / motor çalışma saati`. |
| DG-05 Envanter yaklaşımı | `m_CH4,emisyon = (m_CH4,oluşan − m_CH4,geri_kazanılan) × (1 − OX)` | Ulusal envanterdeki tanımlar ve oksidasyon sınırı ilgili yöntem sürümüyle izlenir. Toplanan ancak yakılmayan/kaçan gazın işletme hesabı ayrı değerlendirilir. |

**Saha girdileri.** Eski ve yeni lotların fiilî gömme tarihleri ile tartılmış tonajı, gömülen akımın bileşimi, atık yerleşimi ve örtü durumu, saha iklimi, gaz miktarı ve CH₄ ölçümleri, enerji/meşale kayıtları. `k`, `L0`, `DOC`, `DOCf`, `MCF`, `OX`, `x_CH4` ve toplama verimi için her sahada geçerli Türk mevzuat varsayılanı doğrulanmadı. Ulusal envanter ve teknik rehber, yöntem ve senaryo kıyası sağlar. Yerel ölçüm ve parametre kaynağı tasarım hesabında kaydedilir. [Bakanlık düzenli depolama denetim rehberi, gaz üretimi ve toplama verimi bölümü](https://webdosya.csb.gov.tr/db/ced/menu/duzenli-depolama-shalari-denetimi-icin-rehber-kitap_20180208010557.pdf)

**TÜİK katsayı tabloları.** Nisan 2026 tarihli 1990–2024 envanterinin içindekilerinde ağırlıklı MCF Tablo 7.13 (s. 334), atık türüne göre DOC Tablo 7.14 (s. 335), kütle ağırlıklı DOC Tablo 7.15 (s. 335), kuru–ılıman iklim için atık türüne göre `k` Tablo 7.16 (s. 336) ve metan geri kazanımı Tablo 7.17 (s. 338) olarak doğrulandı. Tabloların sayısal satırları mevcut erişimde okunamadı. Katsayı seçimi için her satırda atık bileşeni eşlemesi, iklim sınıfı, birim, envanter sürümü ve saha tasarımına aktarım gerekçesi kayda bağlanır. [TÜİK Ulusal Envanter Belgesi, §7.2 ve Tablo 7.13–7.17](https://veriportali.tuik.gov.tr/api/en/data/downloads?p=o5%2F4r6dgh%2Fa2iMParqKQG0ILUq1PdTJasjvYb0v6QMvXsJCTTLUCOkOueLaEK8ZDQApt7K0Y4ra7l7CuadJ1C5tGKEm6dp2LPY4obu6jqka4HNmT%2BRIAN1dOVHIisQky&t=y)

İLBANK şartnamesi s. 11, kendi proje kapsamı için **400–600 m³ toplam depo gazı/t atık** ve yaklaşık **%50–60 CH₄** varsayımlarını verir. Bunlar ilk şema ve kıyas için kullanılan teknik şartname aralıklarıdır. Hacim referans koşulu ve ilgili atık bileşimi doğrulanmadan Nm³ CH₄/t olarak DG-01 girdisine çevrilmez. [İLBANK şartnamesi, s. 11](https://www.ilbank.gov.tr/storage/uploads/files/kati_atik_tesisleri_proje_teknik_sartnamesi_1660053317.pdf#page=11)

**DG-06 · Metan potansiyeli birim zinciri.** DOC yaş atık başına karbon payı, DOCf ayrışabilir pay, MCF saha yönetimi düzeltmesi ve F oluşan gazdaki metan hacim payı olarak kullanılan envanter yaklaşımında `L0_kütle = DOC × DOCf × MCF × F × 16/12` [t CH₄/t yaş atık]. Hacim bazına dönüşüm `L0_hacim = 1000 × L0_kütle / ρ_CH4,N` [Nm³ CH₄/t]. `ρ_CH4,N` [kg/Nm³] seçilen gaz referansına ait olmalıdır. K04 §7.2 yöntem ailesi, birim ve karbon denkliği. Saha `L0` değeri zaten doğrudan metan potansiyeli olarak belirlenmişse DOC zinciri ikinci kez uygulanmaz. Oksidasyon, oluşan metan potansiyeline eklenmez ve emisyon hesabında ayrıca izlenir.

## 5. Sızıntı suyu, arıtma ve yağmur suyu

**Mevzuat.** Madde 7, kirli suların toplanmasını, yağış ve temiz dış akışların ayrılmasını ve uygun arıtmayı düzenler. Belediye atığı depolama sahasında geri devir, Bakanlığın saha bazında izin verebildiği bir uygulamadır. Madde 16/4-ç, toplama havuzunda tesis yerinin meteorolojisi ile depolanacak atığın su içeriğinin dikkate alınmasını ister. [Yönetmelik, madde 7 ve 16](https://webdosya.csb.gov.tr/db/cygm/icerikler/yon-27533duzenl-depolama20210319-20210322144246.pdf)

| Hesap | Denklem | Kaynak ve uygulama |
|---|---|---|
| SS-01 Hücre su dengesi | `SS = P × (1 − R) − ΔS − E` [mm/dönem] | Bakanlık kılavuzunun s. 88–89 eşitliği. `R` yüzey akışının yağışa oranıdır ve denklemde boyutsuzdur. Kılavuzun tanım satırında R için mm/yıl yazımı bulunur. `ΔS > 0` atıkta depolama artışı, `ΔS < 0` su salımı, `E` yüzeyden buharlaşma/terlemedir. |
| SS-02 Hacme çevirme | `V_hücre = Σ_l(SS_l × A_l / 1000)` [m³/dönem] | Alan m². Aktif, ara örtülü ve kapatılmış hücreler ayrı alan ve katsayıyla hesaplanır. Negatif bakiye depolama durumu ve su açığı denetimine girer. Negatif dışarı akış üretilmez. |
| SS-03 Genişletilmiş hücre dengesi | `V_sızıntı = V_sızan_yağış + V_girdi_nemi + V_geri_devir + V_diğer_girdi − V_kayıp − ΔV_tutulan` | Girdi nemi, depolama değişimi ve iç tüketim aynı su kütlesini iki kez işleyemez. Saha debisiyle kalibrasyon. Atığın su tutma kapasitesi ile fiilî su bilançosu aynı değişken değildir. |
| SS-04 Havuz kütle dengesi | `S_t = S_(t−1) + V_hücre,t + V_doğrudan_yağış,t + V_diğer_kirli,t − V_buhar,t − V_arıtma,t − V_taşıma,t − V_geri_devir,t` [m³] | Günlük veya olay bazlı proje hesabı. Hücredeki geri devir giriş, havuzda çıkıştır. Havuzun açık su alanı değişkense kot-alan tablosuna göre dönüştürülür. Temiz dış drenaj havuz girdisi değildir. |
| SS-05 Havuz hacmi | Başlangıç seviyesi ve işletme kurallarıyla simüle edilen `max(S_t)` ile maksimum işletme kotundaki kullanılabilir hacim karşılaştırılır. | Kot-hacim eğrisi, ölü hacim, çökelti/işletme payı, taşkın senaryosu ve serbest yükseklik payı ayrı görünür. Ölü hacim simülasyon stok tanımında zaten varsa tekrar eklenmez. Kapasite aşımı ve çıkışın kullanılabilir stoğu aştığı durumlar kaydedilir. Fiilî çıkış suyun varlığı ve ekipman kapasitesiyle sınırlıdır. |
| SS-06 Kirletici yükü | `L = Q × C / 1000` [kg/gün], `Q` [m³/gün], `C` [mg/L] | Ortalama ve pik yük, konsantrasyon ve debi serileriyle eşleştirilir. Arıtma kapasitesi ve izin koşulu ayrıca kontrol edilir. |

Kılavuz sıkışmış atık için yaklaşık **200–300 mm/m** arazi kapasitesi ve İstanbul açık aktif hücreleri için **10–12 m³/ha-gün** örneği verir. Bunlar teknik referans değerleridir. Projeye ait günlük MGM serisi, yağış şiddeti/süresi, aktüel buharlaşma, işletme alanları, sızıntı suyu ölçümleri ve arıtma duruşları hacmi belirler. Tek ulusal havuz hacmi, sabit gün sayısı veya sabit yağış yüzdesi doğrulanmadı. [Bakanlık saha kılavuzu, s. 88–89](https://webdosya.csb.gov.tr/db/destek/editordosya/Duzenli_Depolama_Tesis_Saha_Yon_ve_isletme_kilavuzu.pdf) · [MGM Uşak iklim verileri](https://www.mgm.gov.tr/veridegerlendirme/il-ve-ilceler-istatistik.aspx?m=USAK)

| Kimlik | Formül ve birim | Kaynak ve uygulama |
|---|---|---|
| SS-07 · Dengeleme ve arıtma | `Q_arıtma,t ≤ min(Q_izin,t, Q_ekipman,t, mevcut su/Δt)`. Arıtma öncesi/sonrası kirletici kütle farkı, arıtılan su, konsantre, çamur, kimyasal ve diğer çıkışlarla belgelenir. İdeal hacim için `V=Q×HRT` [m³], proses modeli hidrolik ve kirletici yüküyle ayrıca kontrol edilir. | M15 ve K01 s. 10, proje hesabı. `Q` [m³/gün], `HRT` [gün]. Arıtma tipi/başarı oranı saha numunesi, izin şartı ve tasarım verisine dayanır. Membranlı sistemde permeat, konsantre ve bakım yıkamaları ayrı kütledir. |
| SS-08 · Alıcı ortam ve kanalizasyon | `C_çıkış = 1000 × L_çıkış/Q_çıkış` [mg/L]. Her parametrede arıtım verimi `1−L_çıkış/L_giriş` ve mevzuat uygunluğu ayrı izlenir. | SKKY Tablo 20.6 veya ilgili kanal bağlantı koşulu, proje hesabı. Aynı numune süresi, alıcı ortam ve deşarj tipi. Sıfır debide konsantrasyon hesabı tanımsızdır. |
| YS-01 · Yağış hacmi | `V_yüzey = P_mm × A_m² × C/1000` [m³]. Küçük ve uygun havzada Rasyonel yöntem seçilirse `Q_pik = C × i_mm/saat × A_ha / 360` [m³/s]. | K07 MGM şiddet–süre–tekerrür verisi, K01 drenaj bölümü ve birim dönüşümü. Yağış tekerrürü, akış katsayısı, konsantrasyon süresi ve kanal hidrolik kapasitesi proje tasarımıyla belgelenir. |
| YS-02 · Su ayrımı | `V_toplam = V_temiz + V_kirli + ΔV_yüzey/stok + V_kayıp`. Temiz ve kirli havzalar alan ve kotla ayrı modellenir. | M06 md. 7/16, M09 md. 10/10. Aynı yağış alanı her iki havzaya yazılmaz. Drenaj arızası veya yağış pikinde kirli suyun havuz ve arıtmaya etkisi ayrıca sınanır. |

Günlük pik ve aylık ortalama sızıntı suyu yıllar ilerledikçe açık hücre, ara örtü ve kapatılan alan değişimine göre ayrı hesaplanır. Su kaynağı ve deşarj kalitesi için yerel şartlar ve arıtma duruşları senaryoya eklenir. [İLBANK s. 9–11](https://www.ilbank.gov.tr/storage/uploads/files/kati_atik_tesisleri_proje_teknik_sartnamesi_1660053317.pdf#page=9)

## 6. Ekonomik fizibilite ve sayısal kabul kontrolleri

| Hesap | Kural | Girdi/kapsam |
|---|---|---|
| FZ-01 · Nakit akışı | `CF_y = gelir_y − işletme gideri_y − yatırım_y + diğer net nakit_y`; `NBD = Σ(CF_y/(1+r)^(y−y₀))`. | M08 Ek-4, M09 Ek-5 maliyet/fizibilite başlıkları ve proje hesabı. Para birimi, fiyat tarihi, nominal/reel yaklaşım ve iskonto oranı belgelenir. |
| FZ-02 · Enerji kullanımı | `E_satış = E_brüt − E_öz − E_kayıp`; kWh ve ölçüm dönemi ile izlenir. Gerekiyorsa elektrik ithalatı ve ısı satışı ayrı giriş/çıkış. | Proje hesabı, K01 s. 18. Kullanım ve satış sözleşmesi, çalışma saati, duruş ve kalite koşulu ayrı girdi. |
| FZ-03 · Eşdeğer kapasite ve karşılaştırma | `F_yük = E_brüt/(P_kurulu × h_takvim)`; `P_çalışma = E_brüt/h_motor`. | P [kW], E [kWh], h [saat]. Kullanılabilir zaman ve yük faktörü aynı çarpan olarak tekrarlanmaz. |
| QA-01 · Karakterizasyon | 14 ve 11 kg brüt, iki eşit 2 kg dara, toplam net numune 70 kg. | Net 21 kg, %30. |
| QA-02 · Yıllık tonaj | 100.000 kişi, 1 kg/kişi-gün, 366 gün. | 36.600 t/yıl. |
| QA-03 · Dönemli akım | 1.000 t girişin 600 ve 400 t iki uygun rotaya ayrılması. İkinci tesis devre dışı ve alternatif yok. | 600 t işlem ve 400 t bekleyen akım. Genel denge 0 t fark. |
| QA-04 · Yasal eşik hesabı | 2035 için 100.000 t toplanan ve 60.000 t belgeli geri kazanılabilir miktar. Ayrı belge hesabında 40.000 t referans ve 34.000 t değerlendirme bertarafı. | HE-60 %60, HE-15 %15. Ek uygunluk ve belge şartları saklı. |
| QA-05 · Biyokurutma | 100 t giriş, %50 KM. 5 t KM bozunur, %25 nemli ürün, başka çıkış ve su ilavesi yok. | Ürün 60 t, ürün suyu 15 t, net ayrılan su 35 t. |
| QA-06 · Kompost | 100 t ve %40 KM; KM’de %75 UKM; UKM’nin yarısı bozunur ve ürün %50 nemli. Başka kuru katı çıkışı yok. | 25 t ürün KM, 50 t yaş ürün. |
| QA-07 · Metan ve sızıntı | 1.000 t, 100 Nm³ CH₄/t, k 0,1/yıl ve ilk yıl; ayrı örnekte P=100 mm, R=0,2, ΔS=10 mm, E=20 mm, A=10.000 m². | 9.516,26 Nm³ CH₄ ve 500 m³ sızıntı suyu. |
| QA-08 · Havuz | Başlangıç 100 m³, dönemler +160 ve −80 m³. | En yüksek stok 260 m³, son stok 180 m³. |
| QA-09 · ATY sınırı | 2.500 kcal/kg, %35 nem ve 50 ppm PCB değerleri. | ATY ürününün üç ölçümü de ilgili katı eşitsizliği sağlamaz. |

## 7. Örnek Projeksiyon.xlsx bağımsız denetimi

Çalışma kitabındaki nüfus yöntemleri, ana yıllık atık akımı ve ardışık ünite bağlantıları incelendi. Fiziksel birimler üzerinden yeniden hesaplanan değerler, Excel'de kayıtlı sonuçla karşılaştırıldı. Dosyanın belediyeleri ve proje kabulleri örnek veri olarak kullanıldı.

| 2026 kontrolü | Bağımsız işlem | Excel sonucu |
|---|---|---:|
| İLBANK nüfusu | 2015–2025 nüfusları ve Excel'in iki ondalıklı oranıyla altı ilçenin bağımsız projeksiyonu | 259.735 kişi, `T17` |
| Kişi başı atık | 2014'te 0,880 kg/kişi-gün. Her yıl önceki değere %0,68 ve üç ondalığa yuvarlama. 2025 değeri 0,946. | 0,952 kg/kişi-gün, `B17` |
| Bulanık | 43.369 × 0,952 × 365 / 1.000. Sonuç ilçe bazında tam tona yuvarlanır. | 15.070 t/yıl, `AH17` |
| Altı ilçenin toplamı | 15.070 + 7.549 + 2.064 + 6.835 + 54.807 + 3.928 | 90.253 t/yıl, `AY17` |
| Mekanik ayırmaya giren | 90.253 × (1−0,15), örnek projeye ait ayrılan payla | 76.715,05 t/yıl, `FL17` |
| Düzenli depolamaya giden | 24.468 + 13.122,05 + 6.875 + 3.820 + 4.278 | 52.563,05 t/yıl, `HS17` |
| Gaz ve su beslemesi | Depolanan tonaj aynı yılda iki modüle kaynak olur. | `5-Depo Gazı Oluşumu!B4` ve `7-Sızıntı Suyu Hesabı!B6` 52.563,05 t/yıl |

Projeksiyon sonuç hücreleri `3-Atık Projeksiyonu` sayfasındadır. 2025–2062 arasındaki **38 yılın** toplam nüfusu, kişi başı atığı ve yıllık tonajı bağımsız hesapla eşleşti. 2035 satırında 320.156 kişi, 1,014 kg/kişi-gün ve 118.493 t/yıl bulunuyor. Dosyanın ilk mekanik ayırma kesintisi, %15 belge hükmü veya %60 kapasite şartının kanıtı olarak kullanılmaz.

| Bulgu | Etkisi |
|---|---|
| Ambalaj alt grubu, `EU17:EX17` | Ana bileşimde kâğıt/karton %7,71, plastik %8,55, cam %2,91, metal %0,73 ve toplam %19,90. İlk üç alt grupta toplam atık yüzdeleri 17.960 t ambalaj alt toplamına uygulanmış. Metal 14.516 t ile fark kapatıyor. Aynı paylar toplam atıkta veya %19,90'a bölünerek ambalaj alt toplamında uygulanırsa metal yaklaşık 659 t/yıl. Geri dönüşüm/geri kazanım dağılımı bu paydaya duyarlı. |
| Örnek sabitleri ve yıl bağlantısı | Ana atık tablosu 365 günü sabit kullanıyor. Örneğin `AX17` B16'ya bağlı. İlgili nüfus hücresi boş olduğundan 2026 ana altı ilçe toplamını etkilemiyor. Ek alan doldurulursa yanlış yılın kişi başı değeri kullanılabilir. |
| Yaz, kış ve ortalama dosya zinciri | `3-Ortalama-Atık Projeksiyonu-2!C10` 9/3 ay ağırlığı kuruyor ve kopuk referans içeriyor. Ana yıllık seri çalışıyor. Projede yıllık ortalama karakterizasyon kabul edilebilir. 9/3 örnek kullanım süresidir. |
| Ana denge ve biyogaz zinciri | `3-Atık Projeksiyonu!HV17` ve `10-Biyogaz Enerji!B2` içinde `#REF!` var. Biyogaz sayfasındaki 120 katsayısı kırık besleme girdisine uygulanıyor. Bu sayfanın sonucu bağımsız tasarım kanıtı olarak kullanılamaz. |
| Depo gazı | `4-Gaz Oluşum Katsayısı!O3` değeri `(1,868×200)×(0,014×32,5+0,28)×(1−10^(−0,09)) = 51,396` ampirik gaz katsayısıdır. 2026'da gömülen 52.563,05 t ile 2027'de 2.701.530 m³/yıl model gazı bağımsız yeniden üretildi. `10^(−k×t)` biçimindeki 0,09 onluk tabanlıdır. Eşdeğer doğal üs sabiti `0,09×ln(10) ≈ 0,2072/yıl`. Excel'deki katsayılar ve hacim bazı saha tasarımı öncesinde belgelenmelidir. |
| Depo gazından elektrik | 2027 örneği 2.701.530 × %70 toplama × %55 CH₄ × 10 kWh/m³ × %41 elektrik verimi yaklaşık 4.264 MWh/yıl brüt elektrik ve 8.000 saat için 0,53 MW çalışma gücüdür. `9-Ortalama-LFG Enerji!M3:O3` ile eşleşir. Bu oranlar örnek kabulleridir. |
| Sızıntı suyu | `7-Sızıntı Suyu Hesabı` yıllık gömme kütlesini 12'ye bölüyor. 2026 satırında 52.563,05/12 → 4.380 t/ay, %3,4 → 149 ve %24 düşüm → 36, fark 113 m³/ay olarak yeniden hesaplandı. Katsayıların saha dayanağı ayrı doğrulanmalıdır. Ayrı `Leachate` sayfasında açık/örtülü alan ve yağış ayrımı var. Proje havuzu işletme kotu ve taşkın hesabı bu sabitlere bağlanmadan, saha su bilançosu üzerinden tasarlanır. |

**Denetim kapsamı.** 54 sayfa doğrudan kopuk başvuru ve kayıtlı Excel hata türleri için tarandı. Bu tarama her bir formülün sıfırdan matematiksel onayı anlamına gelmez. Ana yıllık nüfus ve tonaj ile seçilen ünite hesapları bağımsız karşılaştırıldı. Biyogaz, alternatif mevsim senaryoları ve kopuk denge bağlantıları kaynak veri gelmeden tamamen doğrulanamaz. [Örnek Projeksiyon.xlsx](https://chatgpt.com/library?file_id=libfile_363d05c65cf4819190ea716a7a729393&account_id=personal)

## 8. Muş veri serisi ve proje hesaplarının ayrıntılı denetimi

**25 Kasım 2026**

### Muş kişi başı belediye atığı artışı

Gönderilen dosyanın `Sheet0!C5:D18` alanı Muş-49 için 2001–2024 arasındaki 14 gözlemi içerir. Hesap, 2014'teki **0,88 kg/kişi-gün** ile 2024'teki **0,94 kg/kişi-gün** değerlerini kullanıyor. On yıllık fark **0,06 kg/kişi-gün**, 2014'e göre toplam artış **%6,8182**. Dosya bunu %6,8'e yuvarlayıp 10'a bölüyor. Sonuç `I16` hücresinde **%0,68/yıl**, `J16` hücresinde **1,0068** çarpanı olarak kayıtlı. Bu, başlangıç değerine göre toplam yüzdelik farkın yıllara bölünmesiyle elde edilen aritmetik yıllık orandır. Aynı iki gözlemi geometrik olarak birbirine bağlayan bileşik yıllık oran `(0,94/0,88)^(1/10)−1`, yaklaşık **%0,66176**'dır. [Muş MEDAS dosyası](https://chatgpt.com/library?file_id=libfile_8206c08e131c81918a2caf616e089718&account_id=personal)

Örnek projeksiyon `3-Atık Projeksiyonu!B5:B53` alanında 0,88'den başlayıp %0,68'i her yıl bileşik uygular ve sonucu her adımda üç ondalığa yuvarlar. 2024 satırı 0,940 ile gözleme denk geliyor. Ara yıllar projeksiyon değeridir. Örneğin **2022 gözlemi 0,97**, örnek dosyanın 2022 sonucu **0,928**. Girdi serisinde ölçüm ve tahmin yılı ayrı kayıt edilir. %0,68, Muş'ta kişi başı belediye atığı için kullanılan proje kabulüdür. Yıllık toplam atık tonajı, nüfus ve hizmet kapsamı da değiştiği için farklı oranda büyüyebilir. İLBANK teknik şartnamesi veri ve projeksiyon yöntemlerinin birlikte değerlendirilmesini öngörür. [İLBANK Katı Atık Tesisleri Proje Teknik Şartnamesi, s. 5–6](https://www.ilbank.gov.tr/storage/uploads/files/kati_atik_tesisleri_proje_teknik_sartnamesi_1660053317.pdf#page=5)

| Yıl | Örnek Excel kişi başı, kg/kişi-gün | Örnek Excel toplamı, t/yıl | 2024 gözleminden %0,66176 bileşik duyarlılık, t/yıl |
|---|---:|---:|---:|
| 2026 | 0,952 | 90.253 | 90.297 |
| 2035 | 1,014 | 118.493 | 118.112 |
| 2062 | 1,217 | 274.814 | 272.725 |

Duyarlılık hesabında örneğin ilçe nüfusları, 365 gün ve ilçe başına ton yuvarlaması kullanıldı. Ara yıllardaki kişi başı değer tam hassasiyetle taşındı. Bu tablo, iki artış yönteminin ve yuvarlama düzeninin etkisini gösterir. Muş için kabul edilen %0,68 oranı proje kaydına işlenmeden önce yeniden seçilmez veya sessizce değiştirilmez.

### Ana hesap zincirinde doğrulananlar ve bulunan hatalar

| Alan ve hücre | Denetim sonucu | Mevzuat veya uygulama karşılığı |
|---|---|---|
| İlçe nüfus yöntemleri ve `1-Karşılaştırma` | 2025–2062 ana tabloda kullanılan İLBANK serisi yeniden üretildi. Örneğin 2026 toplamı 259.735, 2035 toplamı 320.156 kişi. İLBANK artış sınırlamasının örnek dosyadaki ara yuvarlaması belgelendi. Aritmetik, geometrik ve bileşik senaryoların sonuçları ayrı duruyor. UNDP başlıklı oranlar elle girilmiş. | İLBANK s. 5–6 uygun yöntem kıyası ve yerel kapsamı gerektirir. 2015 ve 2025 başlangıç değerlerinin idari sınırları ile proje hizmet nüfusu eşleşmesi için orijinal nüfus kayıtları gerekir. [İLBANK şartnamesi](https://www.ilbank.gov.tr/storage/uploads/files/kati_atik_tesisleri_proje_teknik_sartnamesi_1660053317.pdf#page=5) |
| Atık projeksiyonu, `B17`, `AY17`, `AY26`, `AX17` | Ana altı ilçe için kişi × kg/kişi-gün × gün ÷ 1.000 doğru. Yıllık tonaj ve kişi başı seri 38 yıl boyunca yeniden üretildi. 2026 için 90.253, 2035 için 118.493 t/yıl. 365 sabiti artık yılları karşılamıyor. Örneğin 2028 `AY19` 365 günle 95.789 t/yıl. Aynı nüfus, kişi başı değer ve ilçe başına yuvarlamayla 366 gün kullanılırsa 96.051 t/yıl. `AX17` 2026 için önceki yılın `B16` değerini kullanıyor. Şu an ilgili ilçe hücresi boş olduğu için toplam değişmiyor. | Aynı yıla ve coğrafyaya ait nüfus ile kişi başı gösterge eşleşir. Tam takvim yılı hesabında 365/366 gün uygulanır. Gerçek kantar tonajı farklı bir veri türüdür. Muş'un 2023 il çevre raporunun kapsamı 2026/2035 girdilerini kanıtlamaz. [Muş İl Çevre Durum Raporu, 2023, C.1 ve Çizelge 20](https://webdosya.csb.gov.tr/db/ced/icerikler/mus_-cdr2023-20240702131743.pdf) |
| Karakterizasyon, `2-Karakterizasyon!X3:X21` | 18 bileşenin toplamı %100. Yıllık ortalamadan kompozisyon gruplarına geçiş matematiksel olarak kapanıyor. Bu alanda grup oranları girilmiş değer; numune bazında brüt/dara, mevsim, günlük araç ve standart sapma kanıtı dosyada doğrulanamadı. | Tek ortalama fizibilite girdisi olabilir. 2024/8 kapsamındaki bir saha kampanyasının doğrulaması için yaz/kış numune ve Ek-2/Ek-3 kayıtları gerekir. Muş'un 2023 il raporu kendi döneminde kompozisyon verisi bulunmadığını belirtir. [Bakanlık 2024/8 Kılavuzu, §2.6 ve Ekler](https://webdosya.csb.gov.tr/db/cygm/icerikler/gng2024-8at-kkarakter-zasyonuklvz-20241219090945.pdf) · [Muş İl Çevre Durum Raporu, C.1](https://webdosya.csb.gov.tr/db/ced/icerikler/mus_-cdr2023-20240702131743.pdf) |
| Ambalaj dağılımı, `2-Kompozisyon!B2:C5`, `3-Atık Projeksiyonu!EP17,EU17:EX17` | **Payda hatası.** Ana atık payları %7,71 kâğıt-karton, %8,55 plastik, %2,91 cam, %0,73 metal. Ambalaj toplamı %19,90. Formül ilk üç ana atık yüzdesini ambalaj alt toplamı 17.960 tona uyguluyor. Metal kalan fark olarak **14.516 t** çıkıyor. Ambalaj içi payla `17.960×(0,0073/0,199)` yaklaşık **659 t**. Normalize paylar `2-Kompozisyon!C2:C5` alanında zaten hesaplanmış. | Yuvarlamadan önce her alt bileşen aynı toplam atık paydasına bağlanır. Bir alt toplam dağıtılacaksa ilgili alt grubun toplamı kullanılır. Tartım ve kütle dengesi aynı akım sınırında kapatılır. |
| Karışık atık ve mekanik ayırma, `FG17:FL17`, `GQ17:GQ53` | 2026'da 90.253 × %15 = 13.537,95 t ve mekanik giriş 76.715,05 t. 2035 `FH26` %18. Ara mekanik kütle kontrolü `GQ16:GQ53` kapanıyor (maksimum fark `1,5×10⁻¹¹` t). Model azaltımı tamamen geri dönüştürülebilir/geri kazanılabilir gruptan mahsup ediyor (`FT17=FF17−FI17`). Bu seçim ayrı toplama ve verim kanıtına dayanmalıdır. | %15 ve %18 bu dosyanın yıllık azaltım kabulleridir. M02 nitelikli sıfır atık belgesindeki %15 için karşılaştırılabilir referans ve değerlendirme dönemi bertaraf miktarı gerekir. Mekanik ayırmanın kendi kabul ve bakiye bilgileri lisans kapsamına dayanır. [Sıfır Atık Yönetmeliği, Ek-4](https://webdosya.csb.gov.tr/db/istanbul/icerikler/sifir-atik-yonetmel-g-_2021-20251106135947.pdf) |
| ATY, `GR17`, `GS17`, `HL17` | 24.468 t aynı bakiye kaydından ATY girişine ve düzenli depolama girişine bağlanıyor. `GS17` toplamı da girişle aynı. Bu zincirde kabul edilen atık, gerçek ATY ürünü ve tesisten depolamaya giden ret farklı miktarlarla izlenmiyor. Bu satır ATY geri kazanımını ölçemez. | M10 kapsamında uygun kod, alıcı tesis ve Ek-3 kalite analizi ile belirlenmiş ürün akımı gerekir. Bağlı kabul, ürün ve bakiye tonajları çift sayımı önleyecek şekilde kurulur. [ATY Tebliği değişikliği ve ekleri](https://www.resmigazete.gov.tr/eskiler/2017/04/20170413-4.htm) |
| Kompost, `GC17,HE17:HK17`, `HO17,HP17` | 19.097,95 t besleme, %80 kabul/ön işlem sonrası 15.278 t kompostlaştırmaya giriyor. %27 ayrışma kaybı, %45 kompost atığı, %28 ürün kabulleriyle 4.125 + 6.875 + 4.278 t elde ediliyor. `HK17` aritmetik olarak kapanıyor. `HO17` 3.820 t hesabı %20 ön işlem reddidir, başlık işleme alınacak miktarı gösteriyor. `HJ17` ile hesaplanan 4.278 t ürünün tamamı `HP17` üzerinden depolamaya eklenmiş. Piyasaya arz rotası bununla aynı anda gerçekleşemez. | Kompost Tebliği md. 5 kaynakta ayrı toplama ve ön işleme ilişkin esasları verir. Md. 11–13 proses takibi ve ürün uygunluğunu gerektirir. Sabit kayıp ve ürün yüzdeleri için besleme, proses, KM, nem, eleme ve analiz verisi gerekir. 2024 gübre mevzuatı değişikliği Ek-1 kompost satırını değiştirmedi. [Kompost Tebliği](https://webdosya.csb.gov.tr/db/cygm/icerikler/tbl-29286kompost-20201001155023.pdf) · [2024 gübre mevzuatı değişikliği](https://sanliurfa.tarimorman.gov.tr/Sayfalar/Detay.aspx?Liste=Duyuru&OgeId=491) |
| Biyometanizasyon, `10-Biyogaz Enerji!B2:G2` | `B2` kırık referanstır. 120 m³/t ve 2 katsayısı üzerinden gaz ve güç tablosu hesaplanamaz. Katsayıların hammadde, uçucu kuru madde, metan oranı ve motor bazları belgelenmemiş. | M09 md. 11–13 kapsamına uygun besleme kabulü, biyogaz kullanımı, fermente ürün yönetimi ve ürün sınıfına bağlı kontrol gerekir. Tasarım için saha veya pilot verisiyle BMP/özgül verim, gaz kompozisyonu, verim ve net elektrik ayrı belirlenir. [Biyometanizasyon ve Fermente Ürün Tebliği](https://webdosya.csb.gov.tr/db/cygm/icerikler/tbl-29498mabbfuy-20200923173058.pdf) |
| Düzenli depolama ve genel denge, `HS17,HT17,HX16:HX53,HV16:HV53` | 2026 52.563,05 t/yıl toplama işlemi matematiksel olarak doğru. 0,8 t/m³ proje yoğunluğu kabul edilirse 65.704 m³ olur. `HT` başlığı kütle/hacim ayrımını belirtmiyor. Günlük/ara örtü ve projedeki net lot kapasitesi bu sonuçla tek başına doğrulanamaz. `HX16` 2025 tahmini 51.051,6 t ile birikimi başlatıyor. `HV16:HV53` 38 yıl boyunca bozuk. `HV17` ayrıca 2026 satırında 2015 sanayi ambalaj hücresi `Endüstriyel Atık!D8` kullanıyor. | Depo sınıfı, kabul kodları, gerçek gömme geçmişi, sıkışmış yoğunluk ve onaylı geometrik lot hacmi ile yıllık tüketim ve doluş yılı ayrı hesaplanır. Projeksiyon tonajının birikime eklenmesi saha geçmişi kanıtı değildir. [Düzenli Depolama Yönetmeliği, md. 9, 11, 16 ve 17](https://webdosya.csb.gov.tr/db/cygm/icerikler/yon-27533duzenl-depolama20210319-20210322144246.pdf) |
| 2035 geri kazanım, `AY26,HS26,FH26` | Toplanan belediye atığı olarak kabul edilen giriş 118.493 t/yıl ise %60 eşiğine karşılık gelen miktar 71.095,8 t/yıl. Excel, 66.744,26 t/yıl depolama veriyor. Aradaki 51.748,74 t/yıl (%43,67) sayısal farkta proses kayıpları ve kazanım statüsü kanıtlanmamış akımlar var. Bu yüzden dosyadan 2035 kapasite şartının sağlandığı sonucu çıkmıyor. | M01, 2035 yılında toplanan belediye atığını payda alır. Nihai kazanıma ulaşabilecek kapasite, akım ve çalışma saatleri esas alınır. Aynı fraksiyon ara işlemlerde tekrar sayılmaz. [Düzenli Depolama Yönetmeliği, Geçici Madde 1/1](https://webdosya.csb.gov.tr/db/cygm/icerikler/yon-27533duzenl-depolama20210319-20210322144246.pdf) |
| Depo gazı, `4-Gaz Oluşum Katsayısı!O3`, `5-Depo Gazı Oluşumu!B4,CC6` | Model 2027 için **2.701.530 m³/yıl** değerini yeniden üretiyor. İlk gömme kohortu 2026. Depolama kümülatifi ise 2025 tahminini içeriyor. İşletme başlangıcı ve varsa eski atık kohortları iki hesapta tutarlı tanımlanmalı. Toplam gömme tonajının tamamı aynı gaz eğrisine giriyor. Gömülen fraksiyonların ayrışabilir karbonu, saha şartları ve birimler belgelenmemiş. | Md. 8 toplama ve ekonomik kullanıma, uygun değilse meşaleye ilişkin hüküm verir. Model katsayıları için sahaya uygun veriler ve K04 kaynakları gerekir. İlk yıl sıfır proje başlangıcı ve bozunma zamanlamasının sonucudur. [Düzenli Depolama Yönetmeliği, md. 8](https://webdosya.csb.gov.tr/db/cygm/icerikler/yon-27533duzenl-depolama20210319-20210322144246.pdf) · [Bakanlık denetim rehberi](https://webdosya.csb.gov.tr/db/ced/menu/duzenli-depolama-shalari-denetimi-icin-rehber-kitap_20180208010557.pdf) |
| Depo gazından elektrik, `9-Ortalama-LFG Enerji!H3,M3:O3,P2` | 2027 modeli 4.264 MWh/yıl ve 8.000 saat ile 0,53 MW hesaplıyor. `H3` yıllık hacim, başlık m³/saat. `O3` ve `P2` güç, başlık MWh. `M3` “net” yazıyor, santral öz tüketimi düşülmemiş. %70 yakalama, %55 CH₄, 10 kWh/m³ ve %41 verim varsayımlardır. | Saatlik debi, yıllık hacim, ısıl enerji, brüt/net elektrik ve güç ayrı birimle raporlanır. Motoru çalıştırılabilir gaz, meşale ve kayıplar ayrı akıma bağlanır. |
| Sızıntı suyu, `7-Sızıntı Suyu Hesabı!H6,S6,BD6:BO6,BP6:CA6,CC6,CD6` | **Pik ve ortalama karışıyor.** `S6` 122,8 mm/24 saatlik 100 yıl tekerrürlü olay girdisiyle 129,8 m³/gün veriyor ve ortalama olarak etiketleniyor. Yıllık 2.026 m³, dosyada 360 güne bölünüp 5,63 m³/gün oluyor. Aynı yıllık miktar 365 günle 5,55 m³/gün. Aylık formüllerde `Q6` havuz alanı hem tam katsayıyla hem de ayrı %20 teriminde sayılıyor. `P6` kapalı alanı sıfır kabul edilirse bu ikinci havuz katkısı yuvarlanmış ayların toplamında **40 m³/yıl**. Yağış, aktif lot ve havuz verileri sahadan doğrulanmalı. | M06 md. 7 ve 16 ile meteoroloji ve atık su içeriği dikkate alınır. Günlük pik ve aylık ortalama ayrı hesaplanır. Yağış doğrudan havuza veya hücreye tek sefer atanır. Dengeleme havuzu için giriş, çıkış, stok, işletme kotu ve tasarım yağışı gerekir. [Düzenli Depolama Yönetmeliği](https://webdosya.csb.gov.tr/db/cygm/icerikler/yon-27533duzenl-depolama20210319-20210322144246.pdf) · [İLBANK şartnamesi, s. 9–11](https://www.ilbank.gov.tr/storage/uploads/files/kati_atik_tesisleri_proje_teknik_sartnamesi_1660053317.pdf#page=9) |
| Mekanik ayırma suyu, `8-Mknk Ayr Sızıntı Suy!B10:D10` | `76.715,05×0,21/365=44,14` sayısı yeniden üretildi. %21, atık nemi olarak alınmış. Atıktaki suyun tamamı tesis sızıntı suyu olarak çıkmayabilir. Yıkama suyu, ürünle taşınan nem ve arıtma bağlantısı eksik. | Yaş kütle/kuru madde/su dengesi ve saha debisi kullanılır. M09 md. 10/10 temiz yağmur suyunun yıkama ve diğer atıksulardan ayrılmasını düzenler. [M09 md. 10](https://webdosya.csb.gov.tr/db/cygm/icerikler/tbl-29498mabbfuy-20200923173058.pdf) |
| Eski mevsim, sanayi ve lot sayfaları | `1-Kışlık-Atık Projeksiyonu-2!A11` 2021, bağlandığı nüfus sayfasının yılı 2025. `3-Ortalama-Atık Projeksiyonu-2!C10` 9/3 ay varsayımı ve kırık referans içeriyor. `Leachate!A5` 2019 ve `B5` 2026 gömme satırına bağlı. `Leachate!J5` en çok 3. lot verirken komşu hesaplarda 4. lot dalı var. Otel ve sanayi alt tablolarındaki sabit büyüme güncel Muş verileriyle teyit edilmedi. | Senaryo kimliği, veri kaynağı, yıl ve hizmet sınırı aktarım öncesi korunur. Mevsim süresi projeye özgü seçilir. Yeni lotlar izinli alan/hacim ve işletmeye alma takvimi üzerinden yönlendirilir. |
| ÇED, izin lisansı, MET ve ürün uygunluğu | Excel'deki ton/yıl ile yıllık ortalama t/gün değerleri sayısal projeksiyonlar. Geri kazanım/biyobozunur işleme için Ek-1 12(c) ve Ek-2 5(e) eşik incelemesini yapabilmek için tesis faaliyet türü ve tasarım/izin kapasitesi gerekir. Ürün kalitesi, SYD/MET ve çevre lisansı hesabı için ayrıca belge ve ölçüm gerekir. | ÇED eşikleri ve proses uygunluk kontrolleri mevzuat kütüphanesindeki M08–M15 hükümleriyle ilişkilendirilir. [05.03.2026 ÇED değişikliği](https://www.resmigazete.gov.tr/eskiler/2026/03/20260305-3.htm) |
| Grafik bağlantıları | Dosyada 41 grafik nesnesi var. Örneğin ikinci yazlık depo gazı grafiğinin bir serisi ilk yazlık senaryoya, alternatif ortalama gaz grafiğinin bir serisi ana gaz sayfasına bakıyor. Grafik görünür bir sonuç gösterse dahi yıl ve senaryo kaynakları kontrol edilir. | Çıktı grafikleri aynı senaryonun doğrulanmış hesaplarından üretilir. |

### Tüm sayfaların yeniden hesaplama taraması

Kaynak dosya 54 sayfa, 18 görünür ve 36 gizli. **129.508 formül hücresi** sayıldı. Kaydedilmiş sonuçlarda **64.762 hata hücresi** var. Bunların 55.619'u `#REF!`, 9.143'ü `#DIV/0!`. İki görünür sayfada 188 hata, 22 gizli sayfada 64.574 hata var. Formül metinlerinde doğrudan `#REF!` içeren 7.647 hücre belirlendi. Geçici çalışma kopyası Calc ile yeniden hesaplandı. Hata hücresi sayısı aynı kaldı. Her iki hesapta da sayısal sonuç üreten 64.427 formül hücresinde karşılaştırma toleransı içinde fark yoktu. Bu sayım, yanlış yıl, yanlış payda ve saha dayanağı eksikleri açısından yukarıdaki mühendislik testleriyle birlikte değerlendirilir.

| No | Sayfa | Görünüm | Formül | Kaydedilmiş hata | Yeniden hesaplama hatası | İlk doğrudan kırık başvuru |
|---:|---|---|---:|---:|---:|---|
| 1 | 1-Nufüs-Aritmetik Artış | Açık | 529 | 0 | 0 | – |
| 2 | 1-Nufüs-Geometrik Artış | Açık | 549 | 0 | 0 | – |
| 3 | 1-Nufüs-Bileşik Faiz | Açık | 528 | 0 | 0 | – |
| 4 | 1-Nufüs-İller Bankası | Açık | 1.846 | 0 | 0 | – |
| 5 | 1-Nüfus-Yüksek-UNDP | Açık | 579 | 0 | 0 | – |
| 6 | 1-Nüfus-Orta-UNDP | Açık | 579 | 0 | 0 | – |
| 7 | 1-Nüfus-Düşük-UNDP | Açık | 579 | 0 | 0 | – |
| 8 | 1-Karşılaştırma | Açık | 467 | 0 | 0 | – |
| 9 | 2-Karakterizasyon | Açık | 22 | 0 | 0 | – |
| 10 | 2-Kompozisyon | Açık | 25 | 0 | 0 | – |
| 11 | Endüstriyel Atık | Gizli | 298 | 0 | 0 | – |
| 12 | OtelPansiyon Kapasitesi | Gizli | 45 | 0 | 0 | – |
| 13 | OtelPansiyon Projeksiyonu | Gizli | 115 | 0 | 0 | – |
| 14 | Orduzu Alanı | Gizli | 104 | 0 | 0 | – |
| 15 | 1-Kışlık-İller Bankası-2005 | Gizli | 3.359 | 2.207 | 2.207 | – |
| 16 | 1-Kışlık-Atık Projeksiyonu-2 | Gizli | 9.742 | 765 | 765 | HJ11 |
| 17 | 2-Yazlık-Atık Projeksiyonu-1 | Gizli | 9.700 | 9.297 | 9.297 | C3 |
| 18 | 2-Yazlık-Atık Projeksiyonu-2 | Gizli | 9.741 | 9.335 | 9.335 | C3 |
| 19 | 3-Atık Projeksiyonu | Açık | 9.534 | 117 | 117 | AF3 |
| 20 | 3-Ortalama-Atık Projeksiyonu-2 | Gizli | 10.356 | 9.082 | 9.082 | C10 |
| 21 | 1-Kışlık-Gaz Oluşum Katsayısı | Gizli | 1.776 | 0 | 0 | – |
| 22 | 1-Kışlık-Depo Gazı Oluşumu-1 | Gizli | 5.402 | 5.145 | 5.145 | B4 |
| 23 | 1-Kışlık-Depo Gazı Grafiği-1 | Gizli | 0 | 0 | 0 | – |
| 24 | 1-Kışlık-Depo Gazı Oluşumu-2 | Gizli | 4.914 | 4.577 | 4.577 | – |
| 25 | 1-Kışlık-Depo Gazı Grafiği-2 | Gizli | 0 | 0 | 0 | – |
| 26 | 2-Yazlık-Gaz Oluşum Katsayısı | Gizli | 1.778 | 0 | 0 | – |
| 27 | Orduzu Depo Gazı Oluşumu | Gizli | 3.268 | 0 | 0 | – |
| 28 | Orduzu Grafiği | Gizli | 0 | 0 | 0 | – |
| 29 | 2-Yazlık-Depo Gazı Oluşumu-1 | Gizli | 4.908 | 4.577 | 4.577 | – |
| 30 | 2-Yazlık-Depo Gazı Grafiği-1 | Gizli | 0 | 0 | 0 | – |
| 31 | 2-Yazlık-Depo Gazı Oluşumu-2 | Gizli | 4.908 | 4.577 | 4.577 | – |
| 32 | 2-Yazlık-Depo Gazı Grafiği-2 | Gizli | 0 | 0 | 0 | – |
| 33 | 4-Gaz Oluşum Katsayısı | Açık | 1.839 | 0 | 0 | – |
| 34 | 5-Depo Gazı Oluşumu | Açık | 5.809 | 0 | 0 | – |
| 35 | 6-Depo Gazı Grafiği | Açık | 0 | 0 | 0 | – |
| 36 | 3-Ortalama-Depo Gazı Oluşumu-2 | Gizli | 4.905 | 4.458 | 4.458 | – |
| 37 | 3-Ortalama-Depo Gazı Grafiği-2 | Gizli | 0 | 0 | 0 | – |
| 38 | 1-Kışlık-Sızıntı Suyu Hesabı-1 | Gizli | 3.304 | 1.617 | 1.617 | A6 |
| 39 | 1-Kışlık-Sızıntı Suyu Hesabı-2 | Gizli | 3.304 | 1.122 | 1.122 | A6 |
| 40 | 2-Yazlık-Sızıntı Suyu Hesabı-1 | Gizli | 3.304 | 1.584 | 1.584 | – |
| 41 | 2-Yazlık-Sızıntı Suyu Hesab-2 | Gizli | 3.304 | 1.584 | 1.584 | – |
| 42 | Leachate | Gizli | 1.383 | 0 | 0 | – |
| 43 | 7-Sızıntı Suyu Hesabı | Açık | 5.329 | 0 | 0 | – |
| 44 | 3-Ortalama-Sızıntı Suyu Hesabı2 | Gizli | 5.645 | 1.488 | 1.488 | – |
| 45 | 1-Kışlık-Mknk Ayr Sızıntı Suyu | Gizli | 139 | 139 | 139 | B2 |
| 46 | 2-Yazlık-Mknk Ayr Sızıntı Suyu | Gizli | 139 | 99 | 99 | – |
| 47 | 8-Mknk Ayr Sızıntı Suy | Açık | 150 | 0 | 0 | – |
| 48 | 1-Kışlık-LFG Enerji-1 | Gizli | 907 | 586 | 586 | – |
| 49 | 1-Kışlık-LFG Enerji-2 | Gizli | 907 | 586 | 586 | – |
| 50 | 2-Yazlık-LFG Enerji-1 | Gizli | 907 | 586 | 586 | – |
| 51 | 2-Yazlık-LFG Enerji-2 | Gizli | 907 | 586 | 586 | – |
| 52 | 9-Ortalama-LFG Enerji | Açık | 697 | 0 | 0 | – |
| 53 | 10-Biyogaz Enerji | Açık | 85 | 71 | 71 | B2 |
| 54 | 3-Ortalama-LFG Enerji-2 | Gizli | 893 | 577 | 577 | – |

Taranan sayfaların hata sayısı ve dosyadaki sayısal değerlerin yeniden üretilebilirliği kaydedildi. Veri kaynakları, her proje varsayımının sahadaki geçerliliği ve tek tek ürün/izin koşulları ancak ilgili kayıtlarla doğrulanabilir. Açık mevzuat belgeleri arasında 2024/8 imzalı genelge ve Excel ekleri, 2018/15 Ek-1, TÜİK depo gazı katsayılarının sayısal satırları ve güncel ürün ve izin eklerinin bazı bölümleri var. İki kaynak çalışma kitabının dosya bütünlüğü kontrol edildi. [Örnek projeksiyon dosyası](https://chatgpt.com/library?file_id=libfile_363d05c65cf4819190ea716a7a729393&account_id=personal)


## 9. Excel ana akışının eksiksiz alan eşleştirmesi

**26.11.2026 · Referans:** Örnek Projeksiyon.xlsx, 3-Atık Projeksiyonu, satır 1–14 başlık ve kabul alanları, 16–53 yıllık hesaplar. XML içerik taramasında dolu hücreler A–IX (258 sütun) sınırında bulunmuştur. Satır 57 FL/FN ara kontrolü kırık referanslıdır. Başlık aralıkları aşağıdaki 19 grupta boşluk ve çakışma olmadan kapsanmıştır. Bu eşleştirme, aynı işlevi taşıyan sonuçların programda görünmesini tanımlar; boş ilçe kolonlarını veya eski kırık referansları çoğaltmayı gerektirmez.

| Sütunlar | Programdaki açılabilir ekran grubu | Her yıl izlenen hesap ve kaynak |
|---|---|---|
| A:B | Yıl ve özgül atık | Takvim günü; referans veri yılı; kg/kişi-gün; yıllık artış oranı, yöntem ve kaynak. PRJ-06, PRJ-07. |
| C:T | Nüfus | Her ilçe/belediye/hizmet bölgesi ve toplam; yedi nüfus senaryosu ve seçili yöntem. PRJ-01–05. |
| U:AG | Nüfus oranı | Her bölgenin toplam hizmet nüfusundaki payı; toplam %100 kontrolü; boş bölge sayısı dinamik. |
| AH:AY | Toplam atık | İlçe bazında kg/kişi-gün, t/gün, t/yıl, varsa kantar alternatifi, hizmet kapsamı ve toplam. PRJ-08–09. |
| AZ:BR | Yanabilen atık | Karakterizasyon grup payı; tüm ilçe tonajları; grubun alt bileşenleri ve toplam. KAR-03. |
| BS:CK | Bakiye | Grup payı; yanmayanlar ve elek altı, ilçe tonajları, toplam; uygun rota. KAR-03/KD-03. |
| CL:DD | Özel/tehlikeli ve elektronik | Ayrı bileşenler, ilçe payı ve tonajı, kod/kabul/harici lisanslı alıcı; toplam. KAR-03/KD-03. |
| DE:DW | Organik | Mutfak, park-bahçe; ilçe ve toplam; yaş kütle/KM ve hedefler. KAR-03. |
| DX:EY | Ambalaj ve geri kazanılabilir fraksiyon | Toplam atık payı, ilçe tonajı, kâğıt-karton/tetrapak, plastik türleri, cam, metal; her alt grubun doğru grup içi ve toplam atık payı; ayrı toplam. KAR-03/AK-01. |
| EZ:FF | Kompozisyon özeti | Beş ana grup; kâğıt/plastik ve cam/metal ara toplamları; geri kazanılabilir potansiyel ayrı; nihai kazanım ayrı. |
| FG:FK | Kaynakta ayrı toplama/azaltım | Toplam, kullanıcının ayrı toplama varsayımı, bileşenlere ayrılmış fiilî ve potansiyel toplama, artık karışık giriş, kalan akımlar, mutlak ve yüzde denge. HE-15 yalnız kendi referans bertaraf dönemine göre. |
| FL:GQ | Mekanik ayırma | Toplam giriş; grup başına yaş t/yıl ve t/işletme günü; ürün/ret/saflık/yakalama, seçilen hedef ve kabul kapasitesi; organiğin kompost, biyometanizasyon, depolama veya diğer kabul rotaları; fiziksel denge ve hedef göstergeleri ayrı. MA-01–02/KD-01–03. |
| GR:GS | ATY | Gerçek girdi, ret, su/kurutma, ATY ürün, uygunluk analizi, stok, lisanslı alıcı/sevk ve bakiye. ATY-H01–02; eski hücrede giren miktar ürüne eşit kabul edilemez. |
| GT:HC | Biyometanizasyon | Örnekte başlık ve üç oran var, yıllık giriş/çıkış zinciri boş. Yeni akışta uygun besleme, ön işlem, KM/UKM, gaz, metan, fermente sıvı/katı, ret, stok/harici hedef ve enerji BM-01–05. Oranlar belgelenene kadar kullanılmaz. |
| HD:HK | Kompost | Ön işlem giriş, ret ve işlenen miktar; su/KM, ayrışan UKM, buhar/atık su, eleme üstü, ürün, ürünün uygunluğu ve alıcısı; kontrol. KO-01–05; yaş kütle sadeleştirmesi test senaryosu. |
| HL:HX | Düzenli depolama | Her kaynaktan kabul edilen net miktar, organik, ret, uygun olmayan ürün, yanabilir fraksiyon ve diğer akımların gerçek rotaları; gazın organik kaynağı ayrı gösterilir. HS yaş gömme t/yıl, HT hacim m³/yıl, HU projesiz karşılaştırma, HV tüm sınırın dengesi, HW t/gün, HX kümülatif. Ayrıca lot/örtü, kalan izinli hacim, lot ömrü DD-01–04. |
| HY:IR | Toplama ve taşıma | İlçe bazında tonaj, araç kapasitesi, vardiya ve sefer, kullanılabilirlik; gerekli araç sayısı, toplam sefer, yıkama sayısı/debisi. TR-01–02. |
| IS:IV | Mekanik tesis, taşıt ve yıkama | Mekanik girişten türeyen seferler, yıkama suyu m³/gün, m³/ay, m³/yıl; temiz su girişi ve suyun akıbeti. |
| IW:IX | Nem ve mekanik proses suyu | Atığın taşıdığı su kütlesi, ürün/retle kalan nem, buhar, yıkama, gerçekten serbest kalan su/atıksu, arıtma rotası. KD-01 ve su dengesi; nem oranı doğrudan atıksu miktarı değildir. |

### 9.1 Karakterizasyonun 18 bileşeninin tamamı

Örnek dosyanın 2-Karakterizasyon!W3:X20 yıllık ortalaması esas alınmıştır. Bir başka projenin karakterizasyon değeri veya Türkiye ortalaması olarak kullanılamaz. 2024/8 Kılavuzu Ek-2/Ek-3 ile resmî bileşen ve numune kayıtları eşleştirilir; ortalama fizibilite modu ile mevzuat kampanyası onayı ayrı kalır.

| Bileşen | Muş örnek oranı (%) | Grup |
|---|---:|---|
| Mutfak atıkları | 35,70 | Organik |
| Kâğıt-karton | 5,82 | Kâğıt-karton |
| Tetrapak | 1,89 | Kâğıt-karton (örnek grup eşleştirmesi) |
| Plastik poşet | 2,53 | Plastik |
| PET | 1,83 | Plastik |
| Diğer plastik | 4,19 | Plastik |
| Cam | 2,91 | Cam |
| Metal | 0,73 | Metal |
| Çocuk bezi ve ped | 0,15 | Yanabilen |
| Tekstil | 4,95 | Yanabilen |
| Ahşap | 0,00 | Yanabilen |
| Kauçuk ve deri | 3,64 | Yanabilen |
| Atık elektrikli ve elektronik eşya | 0,00 | Özel/elektronik |
| Park ve bahçe | 0,00 | Organik |
| Tehlikeli atık | 0,00 | Özel/tehlikeli |
| Diğer yanmayan | 27,11 | Bakiye |
| Diğer yanabilen | 8,55 | Yanabilen |
| Diğer (10 mm elek altı) | 0,00 | Bakiye |
| **Toplam** | **100,00** | |

Her bileşen için kütle, kaynakta ayrı yakalanan kütle, karışık kütle, mekanik ayırma sonrası her akım ve nihai hedef tutulur. Grup eşleştirmesi bir lisans/geri kazanım uygunluğu kararı değildir. Tam ayrıntı kaybolmadan grup toplamı gösterilir.

### 9.2 Bağlı çalışma sayfaları ve ek proses tabloları

| Örnek Excel alanı | Programdaki yıllık akış ve alt görünüm |
|---|---|
| 1-Nufüs-Aritmetik Artış, 1-Nufüs-Geometrik Artış, 1-Nufüs-Bileşik Faiz, 1-Nufüs-İller Bankası; 1-Nüfus-Yüksek/Orta/Düşük-UNDP, 1-Karşılaştırma | Tarihsel tüm gözlemler, hesap dönemi, artış yöntemi, her senaryonun ilçe ve toplam sonuçları, seçilen ana seri; grafik. PRJ-01–08. UNDP başlıklı seri kullanıcı senaryosu olarak belgelenir. |
| 2-Karakterizasyon, 2-Kompozisyon | 18 kategori, ham tartım, dönem, normalize alt grup payı, ilçelere ve yıllara dağılım. KAR-01–04, AK-01. |
| 4-Gaz Oluşum Katsayısı | Tür/kompozisyon, gömme yılı, model, sıcaklık/iklim ve bozunma parametreleri, yıllık oluşum katsayısı ve birim. DG-01; projeye özgü formül ve katsayı kaydı. |
| 5-Depo Gazı Oluşumu, 6-Depo Gazı Grafiği | Gömme kohortlarının m³/Nm³ veya metan kütlesi bazında yıl×kohort matrisi; toplam oluşum, toplanan, meşale, motor, kayıp; seçili yıl/yıl aralığı grafiği. DG-01–05. |
| 7-Sızıntı Suyu Hesabı | Bütün yıllar, 12 ay; aktif/kapalı lot ve ayrı havuz alanları, yağış, ET/akış/depolama, atıktan su, yıkama, evsel atıksu, diğer gerçek bağlı proses suları, arıtma; günlük ortalama/pik, tank/havuz maksimum işletme hacmi ve kapasite. SS hesapları; 100 yıl 24 saat olayı ayrı senaryo. |
| 8-Mknk Ayr Sızıntı Suy | Mekanik giriş ve nem, ürün/ret suyu, yıkama suyu, buhar ve serbest sızıntı; arıtma hattına gerçekten gelen su. |
| 9-Ortalama-LFG Enerji | Yıllık/saatlik gaz ve CH₄, yakalama, AID, motor kullanılabilirliği, brüt elektrik, iç tüketim, net elektrik, ısı, yıllık MWh ve kW/MW. DG-02–05. |
| 10-Biyogaz Enerji | İlgili biyometanizasyon beslemesinden yıllık/saatlik gaz ve metan, brüt/net elektrik ve ısı; güç. BM-01–05. Kırık B2 referansı yerine izlenebilir ünite kaydı. |
| Gizli sanayi, otel/pansiyon, Orduzu, yaz/kış/alternatif ortalama, gaz, enerji, lot/sızıntı tabloları | Kaynak, ilave yük, eski saha, dönem ve alternatif tesis olarak ayrı senaryo; 54 sayfanın tamamı denetim envanterinde. Devre dışı veya eski hesaplar bağımsız seçilebilir ve kaynak yılı/kapsamı düzeltilmeden etkin ana akıma eklenmez. Uygunluk, veri yokluğu ve kırık referans uyarısı korunur. |
| Dosyada bağımsız tamamlanmamış modüller | Biyokurutma, harici lisanslı tesisler, detaylı lot hacmi/örtü ömrü, sızıntı suyu arıtma, KM/su/enerji dengeleri, CAPEX/OPEX, NBD, izin ve mevzuat denetimi. Bunlar da yıllık satırdan açılır; mevcut dosyada olmayan girdi gerektiğinde eksik veri olarak istenir. |

### 9.3 Dağılım ve taşıma için ilave formül kayıtları (onay adayı)

| Kimlik | Hesap | Kaynak, birim ve koşul |
|---|---|---|
| AK-01 | `p_(k\|g)=p_k/Σ_(j∈g)p_j`; `M_k=M_toplam×p_k=M_grup×p_(k\|g)`. | KAR-03 ile aynı kütle grubu; Örnek Excel 2-Kompozisyon!B2:C5 payda düzeltmesi; proje matematiği, boyutsuz oran, t/yıl, grup toplamı >0. 26.11.2026. |
| AK-02 | `S_k=M_k×η_ayrı,k`, `M_karışık,k=M_k−S_k`. `0≤η≤1`; ayrı toplama miktarı her bileşenin kendi mevcudunu aşamaz. | KD-03/KAR-03 matematiksel denge; yalnız aynı atık kapsamı. Ayrı toplanan kütle, kazanılan ürün ve HE-15 belge oranı farklı alanlar. 26.11.2026. |
| AK-03 | `D_b=Σ(M_nihai kabul)+Σ(M_net tanımlı proses kaybı)+ΔS+M_bekleyen`; `Δ=M_sınır giriş−D_b`. | KD-01, fiziki sınır net kütle; t/dönem; ek su/katkı dâhilse ayrıca giriş gösterilir, kayıp maddesi ölçüm/teknik gerekçe ile tanımlıdır. Ara üniteler bir daha toplanmaz; bekleyen akım bertaraf veya kazanım sayılmaz. 26.11.2026. |
| AK-04 | Yıllık hedef kapasite kıyasındaki açığı `max(0,0.60×M_toplanan,2035−M_belgeli geri kazanılabilir,2035)` [t/yıl] ayrı göster; verime, kompost beslemesine veya başka fiziksel akıma otomatik aktarılmaz. | M01 Geçici Md.1/1; proje uygulama hesabı, HE-60 kapsam koşulları. M_belgeli eksikse açık hesaplanamadı. 26.11.2026. |
| TR-01 | `sefer=ceil(M_tasarım,gün/C_yük)`; `araç=ceil(sefer/(n_sefer,araç×a_filo))`. | M_tasarım,gün t/gün, C_yük t/sefer, n_sefer,araç sefer/araç-gün, a_filo kullanılabilirlik oranı 0<a≤1. Kullanılabilirlik veya vardiya etkisi ikinci kez uygulanmaz. Taşıma ve pik yük için onaylı çalışma takvimi/güzergâh ve gerçek yük. Birim/proje hesabı; araç sayılarına tamsayı yukarı yuvarlama. Excel HY:IS alanları 14/7 ve 0,5 kabullerini kullanıyor; 0,5'in anlamı ve uygunluğu belgelenmeden uygulanmaz. 26.11.2026. |
| TR-02 | `Q_yıkama,dönem=N_yıkama,dönem×V_yıkama`; `Q_arıtma=Q_yıkama−Q_geri kazanım−Q_kayıp−ΔS` (tüm su akımları aynı sınırda tanımlanır). | m³/yıkama, m³/dönem; su ölçümü veya belgeli mühendislik kabulü. Excel IT:IV sayıları, 40 böleni ve araç yıkama sıklığı netleşmeden tesis ihtiyacı değildir. K01 ve KD-01; 26.11.2026. |

### 9.4 2025–2062 yıllarının bütününde ilave denetim: rotasız ve negatif kütle

38 yıllık ana tabloda (3-Atık Projeksiyonu!16:53) hücre değerleri tekrar okunarak `AY−FI−HS−HH` hesaplandı. Bu, örnek FI'nin gerçekten kaynakta ayrı bir son akım ve HH'nin net proses kaybı olduğu kabulü altında bile nihai adresi gösterilmeyen kütleyi açığa çıkarır. FI için de nihai geri kazanım belgesi gösterilmemiştir. HQ yanabilir miktarı HS'nin SUM(HL:HP) aralığında **yoktur**; GM karışık geri kazanılabilir bakiye de bir nihai alıcıya bağlanmıyor. Dolayısıyla mekanik iç kontrol GQ sıfıra yakın olsa bile genel proje dengesi kapanmıyor.

| Yıl | Toplam AY (t/yıl) | FI (t/yıl) | HS (t/yıl) | HH (t/yıl) | Nihai adresi açık AY−FI−HS−HH (t/yıl) |
|---:|---:|---:|---:|---:|---:|
| 2025 | 87.656 | 13.148,40 | 51.051,60 | 4.007 | 19.449 |
| 2026 | 90.253 | 13.537,95 | 52.563,05 | 4.125 | 20.027 |
| 2028 | 95.789 | 14.368,35 | 55.611,65 | 4.554 | 21.255 |
| 2035 | 118.493 | 21.328,74 | 66.744,26 | 7.681 | 22.739 |
| 2062 | 274.814 | 54.962,80 | 154.322,20 | 18.289 | 47.240 |

38 yılın tamamında açık pozitif kütle bulunuyor (19.449–47.240 t/yıl); GM + GK + GO ile karşılaştırıldığında fark −1,6 ile +1,8 ton arasında, yuvarlama farklarıyla uyumludur. 2038–2062 arasındaki **25 yılda FT<0**: 2038'de −129,20 t/yıl, 2062'de −276,80 t/yıl. Çünkü tüm atığın %20'si ayrı toplama olarak alınırken mevcut geri kazanılabilir ambalaj payı %19,90'dır. FT'yi sessizce sıfıra çekmek uygun değildir. Ayrı toplamanın fraksiyon payları gerçek girdilere göre düzenlenmeli, ulaşılamayan hedef ayrıca gösterilmelidir. GQ'nun kapanması negatif akımı veya kayıp rotayı kabul edilebilir yapmaz.

### 9.5 Bağımsız 2026 denge örneği (yalnız sınama senaryosu)

Aşağıdaki örnek Muş girdilerindeki 90.253 t/yıl ve yıllık ortalama karakterizasyonla, ara yuvarlamasız olarak hesaplandı. FI'nin örnekteki %15 ayrı toplama kabulü, dört geri kazanılabilir alt grubun içinde oranlı dağıtıldı; 19.097,95 t kompost rotası referans satırındaki değer ile **sabit sınama girdisi** olarak seçildi. %80 ön işlem, %27/45/28 kompost yaş kütle dağılımı ve tüm kompost ürününü depolamaya yönlendirme sadece referans davranışını karşılaştırmak içindir; teknik uygunluğu veya gerçek proje rotası onaylanmış değildir. 0,5 vb. belgesiz taşıma katsayıları, geri kazanım sertifikası ve gerçek nihai alıcı varsayılmadı. Miktarlar hesap içinde tam hassasiyette, burada 3 ondalıkla gösterilir.

| Akım | Formül | 2026 t/yıl |
|---|---|---:|
| Toplam | Örnek AY17 | 90.253,000 |
| Organik | toplam × 0,357 | 32.220,321 |
| Bakiye | toplam × 0,2711 | 24.467,588 |
| Yanabilen | toplam × 0,1729 | 15.604,744 |
| Ambalaj ve geri kazanılabilir | toplam × 0,199 | 17.960,347 |
| Kaynakta ayrı toplanan; nihai alıcı kanıtı yok | toplam × 0,15 | 13.537,950 |
| Karışık MA girişi | toplam − ayrı | 76.715,050 |
| Karışık girişte ambalaj/geri kazanılabilir | 17.960,347 − 13.537,95 | 4.422,397 |
| Kompost ön işlem girişi | Referans ayrım girdisi | 19.097,950 |
| Organik doğrudan depolama | 32.220,321 − 19.097,95 | 13.122,371 |
| Kompostlaştırmaya alınan | 19.097,95 × 0,80 | 15.278,360 |
| Ön işlem reddi | giriş − kompostlaştırmaya alınan | 3.819,590 |
| Ayrışma/net proses kaybı | 15.278,36 × 0,27 | 4.125,157 |
| Eleme/kompost atığı | 15.278,36 × 0,45 | 6.875,262 |
| Kompost ürün akımı | 15.278,36 × 0,28 | 4.277,941 |
| Depolama rotası (referans davranış, koşullu) | Bakiye + doğrudan organik + ön işlem reddi + kompost atığı + ürün | 52.562,752 |
| Açık: yanabilen | Alıcı veya işleme rotası doğrulanmadı | 15.604,744 |
| Açık: karışık geri kazanılabilir | Alıcı veya işleme rotası doğrulanmadı | 4.422,397 |
| **Toplam sınır hesabı** | ayrı toplama + depolama rotası + net kayıp + iki açık akım | **90.253,000** |
| **Aritmetik denge farkı** | giriş − toplam sınır hesabı | **0,000** |

Ayrı toplama akımı nihai kazanım olarak doğrulanmış değildir; bekleyen iki akım toplamı 20.027,1407 t/yıl. Depolama rotasına varsayımsal atanan bakiye ATY'ye aynı zamanda atanmadı; kompost ürününün depolama kabul koşulları ayrıca değerlendirilir. 52.562,7521 t/yıl sonucunun orijinal HS17 (52.563,05) ile küçük farkı ara yuvarlamadan kaynaklanır. 2026 örneği matematiksel olarak kapanır; nihai alıcı ve süreç uygunluğu sağlanmış değildir.

| Ambalaj alt grubu | Toplam içindeki pay (%) | Mevcut t/yıl | Ayrı toplanan (sınama) | MA'da kalan |
|---|---:|---:|---:|---:|
| Kâğıt-karton/tetrapak | 7,71 | 6.958,506 | 5.245,105 | 1.713,401 |
| Plastik | 8,55 | 7.716,632 | 5.816,556 | 1.900,075 |
| Cam | 2,91 | 2.626,362 | 1.979,670 | 646,692 |
| Metal | 0,73 | 658,847 | 496,618 | 162,229 |
| **Toplam** | **19,90** | **17.960,347** | **13.537,950** | **4.422,397** |

Bağımsız kontrol: 259.735×0,952×365/1.000 = 90.252,7178 t/yıl. Örnek ilçe ara yuvarlamalarıyla 90.253 t/yıl. Yeni hesapta izlenebilir hassasiyet ve gösterim ayırımı gerekir. 2035'te özgün seride 118.493 t/yıl için 71.095,8 t/yıl hedef kapasite kıyası gösterilir; Excel'in hedefi tutturmak için GC'yi GF−GK−GM üzerinden değiştirmesi fiziksel verim olarak kabul edilmez. Tasarım değişikliği yalnız gerekçeli senaryoda kullanıcı kararı ve kapasiteyle yapılır.

### 9.6 Yeni uçtan uca kabul testleri

| No | Sınama | Zorunlu sonuç |
|---|---|---|
| QA-10 | 258 Excel sütununun 19 grubu, tüm 38 yıllar | Kapsama matrisi eksiksiz; her alan hesap/girdi/ara kontrol/uygulanmaz olarak sınıflandırılır. |
| QA-11 | 2026 hesap tablosu §9.5 ve dört ambalaj alt grubu | Kütle farkı 0; açık akımlar 20.027,1407 t/yıl; ayrı toplama kazanım iddiasına otomatik dönüşmez. |
| QA-12 | 2038 örneği: %20 ayrı toplama, yalnız %19,90 uygun grup | Negatif FT reddedilir; ulaşılamayan hedef gösterilir. Girdi sessizce değiştirilmez. |
| QA-13 | Kompost kapalı; 19.097,95 t/yıl karşılığı başka kabul rotası yok | 19.097,95 t/yıl bekleyen; eski kompost ürün/ret/kayıp sıfırlanır; genel kütle dengesi kapanır. |
| QA-14 | Bakiye aynı anda ATY giriş ve depo nihai girdi | Aynı atomik kaynak akımı için mükerrer yönlendirme hatası. ATY ürünü yalnız alıcı/kalite ve gerçek ürün kapasitesiyle yazılır. |
| QA-15 | Gaz kohortları ve depolama başlangıcı farklı | 2025 tahmini ile 2026 ilk gaz kohortu çakışması uyarısı; geçmiş gömme/bozunma eğrisi girilmeden saha gaz sonucu onaylanmaz. |
| QA-16 | 2026 referans sızıntı suyu, P6=0 sınama kabulü | Eski yuvarlanmış aylık hesapların 40 m³/yıl çift havuz katkısı çıkarıldığında 2.026−40=1.986 m³/yıl, 365 gün ile 5,4411 m³/gün. Bu yalnız kusur yalıtım testi; gerçek tasarım için tüm aylık su dengesi, pik ve havuz işletme verisi gerekli. |
| QA-17 | 2027 Excel gaz ve enerji değerleri | 4.264 MWh/yıl ÷ 8.000 saat = 0,533 MW brüt ortalama çalışma gücü; net elektrik için öz tüketim eksik. Katsayılar proje kanıtı olmadan onaylanmaz. |
| QA-18 | 2028 artık yılı, ortalama ve mevsim alternatifleri | Doğru 366 gün; dönemlerin kapsama toplamı 366. Ortalamada bir dönem yeterli, mevsim istatistiği saha mevzuat kaydından ayrı. |

Bu bölümdeki ilave formüller ve kabul testleri **NETEN onayına sunulan adaydır**. Asıl Excel dosyası değiştirilmemiştir. Kütle dengesi sınaması gerçek tesis performansı, ürün kalitesi veya mevzuat uygunluğu yerine geçmez. Resmî kaynak kütüphanesi A01–A06 ile tam metnine erişilemeyen Ulusal Atık Yönetim Stratejisi ve Planı kayıtları, önceki açık durumlarını korur. Uygulama kodlaması bu belgeler tamamlanıp formüller onaylandıktan sonra başlar.
