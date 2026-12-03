# Graplica ürün ve mühendislik incelemesi

3 Aralık 2026 · Karar belgesi · Yerel temel commit `ee393bb` ve yayımlanmamış geliştirmeler

## Yönetim kararı

Graplica için en güçlü ürün fırsatı, bir ürün ekibinin şu soruyu çalıştırılabilir kanıtla yanıtlayabilmesi: “Hangi kullanıcı sorununu seçtik, ürünümüzde nasıl çözdük ve bu sürümü hangi sonuçlara dayanarak teslim ediyoruz?” Lisans bildirimini koruyup yanlış OG başlığında yayını durduran canlı demo, bu yaklaşımın küçük ve çalışan bir örneği. Önümüzdeki yatırım aynı disiplini müşteri geri bildirimine, çalışma durumuna ve sürüm teslimine taşımak olmalı.

İlk kullanıcı olarak birden fazla müşteri projesi yöneten ürün stüdyolarını seçmek bir hipotezdir. Tek kişilik bir geliştiricinin ilk kurulum maliyetine duyarlılığı yüksek olabilir. Bir stüdyo aynı kontrolü ikinci projede uyguladığında yeniden kullanım değerini ölçebiliriz. Kurumsal platform ekipleri ayrı bir pilot kohortu olmalı. Her iki segment için talep ve ödeme isteği henüz ölçülmedi.

## Kapsam ve kanıt standardı

11 rol altı paralel inceleme grubunda temsil edildi. Kaynak kod, testler, paket arşivleri, kurulum yolculuğu, önceki canlı Antigravity deneyi ve upstream'in kendi açıklamaları incelendi. Yerel ana test takımı bu incelemede 85/85, sözlüksel yönlendirme temel seti 34/34, ayrı tanı seti 7/7 geçti. Aşağıdaki ilave deneylerin bir bölümü bu testlerin ölçmediği durumları inceliyor. Yerel ağaçta henüz commit edilmemiş değişiklikler var; yalnızca commit kimliğini checkout etmek bu sonuçları yeniden üretmeye yetmez.

Karşılaştırma tabanı Jake Schincariol'un **Jakeschincariol/replica-skill** reposudur. İncelenen upstream README ve dosya ağacı main görünümüdür. İlk incelemede upstream için değişmez bir commit kimliği doğrulanmadı ve Claude Code ile Antigravity arasında eşleştirilmiş uçtan uca koşu yapılmadı. Yerel örneklerdeki kanıtlar Graplica'ya aittir. Önerilen performans ve dönüşüm eşikleri hedef niteliğindedir.

## Rakibin güçlü olduğu yerler

| Kullanıcı görevi | Replica'nın belgelenen teklifi | Graplica'nın bugünkü kanıtı | Karar |
|---|---|---|---|
| Kurup ilk görevi başlatma | Claude Code marketplace kurulumu, beceri klasörlerini kopyalama ve tek beceriyi sohbet metni olarak kullanma | Antigravity eklentisi ve CLI çalıştı. Canlı testte MCP görünürlüğü için eklenti kaydı gerekti. | Temiz makinede ilk başarı süresini ölç. Tek arşivden çalışan demo sun. |
| Rakibi inceleyip özgün MVP üretme | 11 aşama, temiz oda yaklaşımı, kullanıcı yorumları, tasarım, test ve yayın | 11 beceri ve ayrıca 5 aşamalı Fast-Track var. Örnek proje çıktıları ile beyan edilen bazı durumlar uyuşmuyor. | Görev tabanlı örnek ve gerçekten çalışan bir dikey dilim üret. |
| Marka, renk, mağaza ve özellik kontrolü | Altı standart kütüphane Python aracı; marka sweep, kontrast, parity, görsel fark, yorum ve mağaza denetimi dahil | Aynı araç ailelerine ek olarak ortak CLI ve beş MCP aracı, somut Antigravity kanca entegrasyonu bulunuyor. | Ortak mirasa açık kredi ver. README'deki “Legacy/Unhardened” gibi genel rakip etiketlerini ölçülebilir görevlerle değiştir. |
| Bilinçli marka atfını koruyarak yayın | Upstream README temiz marka taraması ve yayın öncesi kontrol tarif ediyor. Eşdeğer ince izin mekanizması bu incelemede karşılıklı çalıştırılmadı. | Lisans ve geçiş başlığı onaylandı. OG başlığı kancada durdu. Tek alan düzeltilince aynı komut geçti. | En güçlü kamuya açık demo. Sürüm ve çalıştırma koşullarını yanında göster. |
| Ekip içinde kanıtla teslim | Upstream'in araştırma ve çıktı dosyaları aşamalar arasında aktarılıyor. | Durum dosyası, JSON çıktılar ve audit kaydı var. Yorumdan kabul testine kesintisiz bağlantı henüz yok. | Doğrudan ürün yatırımı bu bağlantıya yapılmalı. |

Kaynaklar: [upstream proje ve README](https://github.com/Jakeschincariol/replica-skill), [yerel CLI](../scripts/graplica.py), [canlı kabul kaydı](../CHANGELOG.md).

## Uzman bulguları ve kabul koşulları

**1. AI/ML ve üretken AI.** İki cümleli İngilizce örnekte araç mobil yavaşlık temasını buldu, rapora masaüstünde yavaşlık olmadığını söyleyen cümleyi kanıt olarak taşıdı. Bir olumlu ücret/destek yorumu şikâyet temalarına girdi. Türkçe mobil yavaşlık ve donma örneği tema alamadı. Temayı seçen eşleşmenin başlangıç ve bitiş konumlarını koruyun. Olumlu deneyim, sorun, istek ve belirsiz görüşü ayrı etiketleyin. Otomatik önerinin yanında kaynak cümleyi ve belirsizliği gösterin. İki bağımsız değerlendiriciyle etiketlenmiş, geliştirmeden ayrı EN/TR sette hedef dil başına makro F1 ≥0,85 ve iddiasını destekleyen alıntı oranı ≥%95. Başlangıçta en kritik 20 kararı insan da incelesin. [İncelenen yorum analizi](../skills/graplica-entrepreneur/reviews.py)

**2. Google ürünleri ve PM/TPM.** Full modda müşteri şikâyetinden farklılaşma aşaması sekizinci sırada, geliştirme ve testten sonra. Fast-Track bunu ikinci sıraya alıyor. Kullanıcı sorununu en erken aşamada bir hipotez olarak yazıp ilk dikey dilimi ona göre seçebilmek gerekir. Ayrı bir deneyde zorunlu bir özellik kapsam dışında bırakılıp düşük önemdeki özellik tamamlanınca parity %100, tamamlanan zorunlu sayısı 0/0 çıktı. Hesap kendi tanımlı kapsamına uyuyor; paket teslim kararı için kapsam dışı kritik özellikler ve yeni farklılaştırıcının test sonucu ayrıca gösterilmeli. Google-first iddiasını iki sentetik müşteri hesabı olan bir rezervasyon örneğinde sınayın: iki eşzamanlı istekte bir rezervasyon, tekrar gönderimde aynı sonuç, müşteriler arasında veri ayrımı. CI'da emülatör üzerinde koşabilmeli. [Aşamalar](../scripts/graplica.py) · [Puanlama](../skills/graplica-diff/parity.py)

**3. AppSec ve SecOps.** Audit kaydı komutun ilk 120 karakterini, tarayıcı eşleşen satırın ilk 160 karakterini alıyor. Dosya adı filtreleri sıradan bir dosyadaki özel değeri tanımlayamaz. Varsayılan denetim kaydında komut ailesi, karar, neden kodu ve koordinatlar yeterli. İçeriğin paylaşılması kullanıcı seçimi olmalı. MCP araçları istemciden aldıkları dosya yollarını yerel sürecin yetkileriyle okuyor; ekip kullanımı için çalışma alanı kökü politikası tanımlayın. Kabul koşulu: sentetik özel alan içeren bir örnekte karar korunur, özel değer CLI, MCP ve audit çıktılarında yer almaz; tanımlanmış alan dışı istek veri içermeyen hata döndürür. Kancanın kapsadığı ajan komutları ile CI yayın yolunu belgelerde ayırın ve ikisinde de aynı kontrolü çalıştırın. [Kanca](../hooks/pre_deploy_guard.py) · [MCP](../scripts/graplica_mcp.py) · [Tarayıcı](../skills/graplica-brand/sweep.py)

**4. Teknik yazım ve DevRel.** Paket README'si “bundled showcase” olarak örnek komutlar veriyor. Pakette examples klasörü yok. Paketlenmiş değerlendirme betiğinin veri kümesi de yok. Bugünkü arşiv testi örneği checkout'tan kopyalayarak farklı bir özelliği, paketlenmiş araçların harici çalışma alanında işlemesini doğruluyor. Bunları iki ayrı kabul testine dönüştürün. Ayrıca vitrin projesindeki dört tamamlanmış aşamanın yalnızca recon aşaması güncel dosya kapısından geçiyor; reviews.csv, fixes.md, build-log.md ve brand.md eksik. Kabul: kullanıcının yalnızca indirdiği arşiv ve Python ile demoyu tamamlaması; örnekteki her tamamlanmış durumun yeniden doğrulanması. [Paketleme](../scripts/graplica.py) · [Arşiv testi](../tests/smoke_bundle.py) · [Örnek durum](../examples/scheduling-app/graplica/state.json)

**5. Ajan, sistem istemi ve platform dönüşümü.** Temel setteki 22 pozitifin 10'u hedef becerinin adını açıkça söylüyor. 12 negatifin tamamı aday beceriler puanlanmadan bağlam filtresinde eleniyor. Ayrı seçilmiş beş yeni Türkçe görevde yerel yönlendirici 0/5 verdi; bu küçük örnek gerçek Antigravity başarım oranını ölçmez. “Do not use graplica-deploy” ile başlayan alakasız istem beceri adının varlığı nedeniyle deploy seçebiliyor. Alt ajan QA kararı ile diff rehberinde açık S2 hata ölçütü de aynı değil. Bir karar sözleşmesi oluşturun: hazır, engelli veya eksik kanıt. Dil ve beceri adı içermeyen istemleri ayırın, doğrudan çağrıyı anlamsal seçime karıştırmayın. Canlı istemci seçimlerini ayrı raporlayın. İlk yeni MCP adayı, yorum önerisinin hangi kaynağa ve kabul testine dayandığını salt okunur sorgulamak. [Yönlendirici](../scripts/eval_triggers.py) · [QA ajanı](../agents/graplica-qa.md) · [Fark incelemesi](../skills/graplica-diff/SKILL.md)

**6. SEO, ASO ve GEO.** Mağaza denetimi karakter sayıyor. 40 adet üç baytlık karakter içeren 120 baytlık iOS anahtar sözcüğü hata üretmedi. Apple bu yerelleştirilebilir alanı zorunlu tutuyor ve 100 bayt sınırı veriyor. Alan bazlı doğrulamada 100 ve 101 bayt sınır örneklerini, eksik alanı ve farklı alfabeleri test edin. Launch aşaması yalnızca landing.md ile tamamlanabiliyorken beceri daha fazla çıktı öngörüyor. Web ve mobil teslim profillerini ayırın. Web profilinde üretilmiş HTML, canonical, indeksleme yönergesi, sitemap ve görünen fiyatla yapılandırılmış veri tutarlılığını doğrulayın. Google Search kendi AI özellikleri dahil llms.txt kullanmadığını açıklıyor; dosyayı araçlara yardımcı proje özeti olarak konumlandırın. [Mağaza denetimi](../skills/graplica-launch/listing.py) · [Apple alan kuralları](https://developer.apple.com/help/app-store-connect/reference/app-information/platform-version-information) · [Google kılavuzu](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)

**7. DevOps ve release engineering.** Normal CI üç işletim sistemi ve dört Python sürümü tanımlıyor. Etiket iş akışı Linux/Python 3.12'de tekrar test ediyor, etiketlenen SHA için matris sonuçlarını yayın koşulu olarak aramıyor. Aynı yerel kaynak iki geçici dizinde paketlendiğinde ZIP ve tar.gz özetleri iki formatta da değişti. Paketin kendisini güncelleyen işlem de mevcut hedefi yeni kopya hazır olmadan kaldırıyor. Önce geçici dizinde üret, gerekli içerikleri doğrula, eski sürümü geri alabilecek biçimde değiştir. Arşiv giriş sırası, tarih ve izinleri sabitle, SHA-256 içerik listesini yayımla. Kabul: kesilen yükseltmede eski paket çalışır; aynı SHA iki temiz derlemede format başına aynı özeti verir; yayımlanan SHA matristen geçmiştir. [Paketleyici](../scripts/graplica.py) · [CI](../.github/workflows/ci.yml) · [Release](../.github/workflows/release.yml)

**8. Fikri mülkiyet ve gizlilik.** LICENSE orijinal yazar ve Graplica katkıları için ayrı atıf içeriyor. Aynı açıklığı kullanıcı projesinin font, ikon, görsel ve alıntılarında sağlayın. Lisans özet sayımı hangi varlığın hangi yayımlanmış dosyaya girdiğini göstermez. Mevcut graplica/.gitignore varsa durum başlatıcısı araştırma görsellerine ilişkin kuralları eklemiyor. Yorumlardaki kişisel veriyi ayıklamak insan talimatına dayanıyor. Üç sentetik üçüncü taraf varlığını kaynak, izin kapsamı, bildirim ve teslim edilen dosyayla ilişkilendiren örnek hazırlayın. Mevcut ignore kuralları korunmalı ve zaten takip edilen dosyalar açıkça bildirilmelidir. Paylaşılabilir rapor için kısa onaylı alıntı ve gözden geçirilmiş bağlantı kullanın. [Lisans](../LICENSE) · [Durum başlatma](../scripts/graplica.py) · [Yorum rehberi](../skills/graplica-entrepreneur/SKILL.md)

**9. Performans ve SRE.** İkinci state init ilerlemeyi geri alabiliyor. İki ajanın okuma, değişiklik ve yazma işlemleri için ortak çakışma denetimi görünmüyor. Tekrar başlatma var olan durumu korumalı; kasıtlı sıfırlama ayrı işlem olmalı. Atomik dosya değişimi ile eski sürüme yazmayı reddeden sürüm denetimi birlikte gerekli. Tarama tarafında yerel sıcak dosya sisteminde 1.000 dosya, 50.000 satır ve bir desende yedi ayrı CLI koşusunun medyanı 218 ms, aralığı 200–294 ms. Üretim p95'i henüz bilinmiyor. Tarayıcı tüm bulguları bellekte toplarken kanca en çok üç örnek gösteriyor. Sayı ile örnekleri ayırın, taranan/atlanan/okunamayan dosyaları raporlayın. 1k/10k/50k dosyada 30 tekrarlı duvar saati ve tepe bellek ölçümü yapın. Artımlı tarama için tam taramayla karar eşitliğini ön koşul yapın. [Durum yönetimi](../scripts/graplica.py) · [Tarama döngüsü](../skills/graplica-brand/sweep.py)

**10. Erişilebilirlik ve i18n.** Eksik öğeli kontrast çifti ile CLI “0 pairs, 0 failing AA” deyip başarı kodu verdi. Yapısal hata 2, ölçülmüş ihlal 1, geçerli ve boş olmayan başarılı ölçüm 0 dönmeli. Örnek Playwright testi axe bağımlılığını kullanıyor ama becerinin kurulum adımları bu bağımlılığı kapsamıyor. Analiz akışın son ekranında, çift gönderimin tek kayıt oluşturduğunun doğrulanması ise yorum satırında kalıyor. Başlangıç, hatalı giriş, odak geri dönüşü ve başarı durumlarında klavye yolculuğunu çalıştırın. Türkçe uzun metin, Arapça yön değişimi ve 320 CSS pikselde uygun yeniden akış için ekran bazlı kanıt üretin. Otomatik kontrast ve tarayıcı sonuçlarının yanına manuel kontrol kapsamını yazın. [Kontrast](../skills/graplica-design/contrast.py) · [Örnek test](../skills/graplica-test/e2e.example.spec.ts) · [W3C yeniden akış açıklaması](https://www.w3.org/WAI/WCAG22/Understanding/reflow.html)

**11. LinkedIn Ads ve B2B büyüme.** İlk yorum iyi bir keşif görüşmesinin başlangıcı: teknik kullanıcı hangi durumda aracı devre dışı bırakmak zorunda kalacağını soruyor. Tek yorum talep veya ödeme kanıtı sağlamaz. Aynı kısa vaka için iki mesaj deneyin: teknik liderlere “hangi komut neden durdu?”, stüdyolara “müşteri atfını koruyarak teslimi nasıl kanıtlarsın?”. Başarıyı izlenme veya yıldızdan önce bağımsız kurulum, ilk doğrulanmış karar ve ikinci gerçek projede kullanım üzerinden izleyin. Gönüllü pilotlarda ham müşteri kodu veya dosya yolu istemeden sonuç ve süre alın. Önerilen ilk eşik 10 ekibin 8'inin demoyu yardımsız bitirmesi, medyan ilk başarı süresinin 5 dakika altında olması ve 30 günde en az 3 ekibin ikinci projede kullanması. Son eşik gelmeden ücretli reklamı ölçeklemeyin.

## Ürün tasarımı: kullanıcı sorunundan sürüme kadar tek örnek

1. İki bağımsız kullanıcının rezervasyon saat dilimini yanlış anladığını gösteren **sentetik** yorumlar sağlayın. Kaynak satırlarını ve analiz aracının seçtiği metin aralığını saklayın. Bir karşı örnek de olsun: arayüzün kolay olduğunu söyleyen bir yorum.
2. PM, hipotezi “onaydan önce iki tarafın yerel saatini göstermek yanlış rezervasyonu azaltır” diye yazar. Kanıt gücü ve belirsizlik görünür kalır. Ürün kararı için insan onayı ile sadece araştırma önerisini ayırın.
3. Ajan özgün çözümü geliştirir. Özellik kimliği, değişen dosya, iki saat dilimli test ve ekran durumları birbirine bağlanır. Tekrarlanan istem veya eşzamanlı ajan çalışması yapılan işi silmez.
4. Paketleme sırasında marka istisnası, zorunlu çıktılar, erişilebilirlik, kapsam dışı zorunlu özellikler ve geliştirilen özgün özelliğin testi birlikte raporlanır. Eksik kanıt sonuçta açıkça görünür.
5. Bir gün sonra tasarım veya test değiştiğinde yalnız etkilenen kanıtlar “yeniden doğrulanmalı” durumuna gelir. Basit başlangıç için göreli yollar, içerik özetleri ve sürümlenmiş küçük JSON dosyaları yeterli. Yerel çalışma korunur; ekip paneli ihtiyacı kullanımdan sonra değerlendirilir.
6. “Yanlış rezervasyonlar azaldı” ancak kullanıcı deneyi sonucu varsa yazılabilir. Akış testinin geçmesi, ürün hipotezinin doğrulanması ve sahadaki ticari sonuç üç ayrı alan olarak saklanır.

## Rakiple karşılaştırma deneyi

- Önceden ilan edilmiş üç görev kullanın: kasıtlı marka atfıyla yayın, iki dilli yorumdan bir farklılaştırıcı ve test üretme, yarıda kesilmiş rezervasyon projesini tamamlayıp teslim etme.
- Her iki sürümü değişmez commit'e sabitleyin. Aynı sentetik kaynaklar, başlangıç dosyaları, süre ve müdahale bütçesi kullanılsın. Ortak Python araçlarını aynı makinede, yerel ev sahibi deneyimini ayrı kolda değerlendirin.
- Aynı modeli iki istemcide seçebilmek mümkünse eşleştirin. Mümkün değilse sonuçları “plugin + istemci + model” bileşimi olarak etiketleyin. Manuel müdahaleyi ve aracın sağlanmadığı durumları açıkça kaydedin.
- Başlangıç pilotunda görev başına en az beş tekrar ve rastgele sıra. İki değerlendirici ürün adını görmeden teslim edilen çıktıya baksın. Ölçütler: tamamlanan görev, yanlış izin/yanlış engelleme, kaynakla desteklenen karar, tamamlanma süresi, insan müdahale sayısı ve erişilebildiğinde model maliyeti.
- Başarı oranında pay/payda, sürelerde medyan ve aralık yayımlayın. Küçük pilotta “genel üstünlük” ilan etmeyin. Önceden belirlenmiş kritik koşul: gerekli kanıtı eksik olan ürün otomatik yayına hazır gösterilemez. Graplica başarısız olduğu senaryoları da karşılaştırma sayfasında tutun.
- İkinci aşamada kurum dışından en az iki ekibin bağımsız çalışma sonucunu aynı formatta yayımlamasını isteyin. Rakip kaynak kodunu veya kullanıcı müşteri verilerini test paketine eklemeyin.

## Önerilen uygulama sırası

| Dönem | İş ve sorumlu | Çıkış ölçütü |
|---|---|---|
| Gün 1–10 | SRE + AI + a11y + DevRel: state init, kanıt alıntısı, boş kontrast, arşiv demosu; ASO için bayt sınırı | Her hatanın önce başarısız olan regresyon testi var; eski proje ilerlemesi korunuyor; temiz arşiv yolculuğu bağımsız geçiyor; örnek durum gerçekten doğrulanıyor. |
| Gün 11–30 | PM + Google entegrasyonu + QA + güvenlik: rezervasyon dikey dilimi, tek QA kararı, alan ve günlükleme sınırları | Sentetik bir sorun ve karşı örnekten geliştirme kararına ve test sonucuna kadar iz sürülüyor. İkinci ekip yalnız çıktı dosyalarını kullanarak kararı açıklayabiliyor. |
| Gün 31–60 | Release + SRE + IP: kesintiye dayanıklı yükseltme, aynı SHA için doğrulama, kapsam ve kaynak bildirimi; karşılaştırma pilotu | Eski kurulum kesintide korunuyor; özetler yeniden üretilebiliyor; pilotun tüm koşuları, sürümleri ve sonuçları yayıma hazır. |
| Gün 61–90 | PM + growth + DevRel: 10 tasarım ortağı, ikinci proje kullanımı, rakiple kör değerlendirme, sonuçlara göre mesaj ve fiyat hipotezi | 8/10 aktivasyon ve ≥3 ikinci proje hedeflerine göre devam/düzelt/durdur kararı. Sonuçları destekleyen görevler için ölçülü karşılaştırma yayımlanıyor. |

Süreler kapasite varsayımı içeren planlama aralıklarıdır. İlk on günlük dilim tek bağımsız sürüm olabilir. Tekrarlı kullanım görülmezse pazarlama harcamasından önce ilk görev ve müşteri segmenti yeniden seçilmeli. Kaynak alıntısının doğruluğu veya çalışma durumu güvenilirliği sağlanmamışsa otonom yayın ve otomatik ürün kararı ertelenmeli.

## Uygulama durumu

- **Faz 1 tamamlandı.** İlerleme koruma, alıntı seçimi, kontrast doğrulaması, mağaza alan sınırı ve arşiv demosu yerel testlerden geçti.
- **Faz 2 sürüyor.** Yorum-karar-test bağlantısı, ortak QA kararı ve isteğe bağlı MCP çalışma alanı sınırı uygulandı. Yerel SQLite örneğinde kalıcı rezervasyon, çakışan istekler, yeniden deneme ve iki sentetik hesabın ayrımı HTTP üzerinden doğrulandı. Firestore emülatörü 1.19.8 üzerinde aynı HTTP senaryoları geçti. Uygulama yeniden başladıktan sonra her takımın tek kayıt ve doğru makbuza sahip olduğu doğrudan depodan doğrulandı. Kimliksiz doğrudan okuma 403 döndürdü. Bağımsız ekip kabulü açık.
- **Faz 3 kısmen tamamlandı.** Yerel tekrarlanabilir arşiv ve kapsam raporu doğrulandı. Yerel kanca performans ölçümü tamamlandı. Paketlenen varlıklar, kaynak atıfları ve uzaktan yüklenen rozetler README envanterine eklendi. Ortak araçların kontrollü CLI pilotu tamamlandı. GitHub Actions üzerinde Python 3.10–3.13 ile Ubuntu, macOS ve Windows kombinasyonlarının 12’si de geçti. Firestore kabul işiyle birlikte sonuç 13/13. Windows üzerinde Antigravity rezervasyon pilotu 5/5 geçti. Replica istemci koşusu atlandığı için eşleştirilmiş karşılaştırma açık. [72cb82c için CI sonuçları](https://github.com/yonetici/graplica/actions/runs/47066903148)
- **Faz 4 açık.** Tasarım ortaklarıyla pilot, ikinci projede kullanım ve karşılaştırmanın bağımsız tekrarı saha çalışması gerektiriyor.

## Windows rezervasyon pilotu

Katılımcının paylaştığı `trial.py score` çıktısında Antigravity için `edited: true` ve `passed: 5` görüldü. Aynı slot için iki ayrı isteğin çakışması, aynı anahtarla tekrar, eşzamanlı tekrar, yeni süreçte kaydın okunması ve kiracı izolasyonu kontrollerinin her biri `true` döndü. [Ortak kabul testi](../tests/client_trial/judge.py)

Antigravity teslim notunda `graplica-backend` ve `graplica-test` becerilerinin kullanıldığı, istemci modelinin “Gemini 4 Neon (Medium)” olarak göründüğü ve kendi yazdığı 11 regresyon testinin 2,609 saniyede geçtiği bildirildi. Toplam görev süresi kaydedilmedi. Claude Code/Replica koşusu katılımcının tercihiyle atlandı. Çıktıdaki `edited: false` ve `passed: 0` başlangıç dosyasının ölçümüdür. Bu pilotun örneklem büyüklüğü tek istemcide bir teslimdir.

## Ortak CLI araçlarında kontrollü pilot

3 Aralık 2026 tarihinde Replica'nın `77c9436fb3d18c3d58169efb8caf4fe906b0dc51` sürümü ile Graplica çalışma ağacındaki Python araçları aynı makinede çalıştırıldı. Her eşleşme için yeni geçici dizin, aynı sentetik girdiler, aynı Python yorumlayıcısı ve 15 saniye süre sınırı kullanıldı. Altı senaryonun her biri ürün başına beş kez sabit tohumla karıştırılmış sırada yürütüldü. Tablodaki sayılar kabul ölçütünü karşılayan koşu sayısını ve milisaniye cinsinden medyan süreyi (en küçük–en büyük) gösterir. Süreye Python sürecinin başlangıcı dahildir.

| Senaryo | Graplica | Replica |
| --- | --- | --- |
| `clean` | 5/5 · 73.9 (68.5–77.9) | 5/5 · 64.9 (61.4–66.6) |
| `og-only` | 5/5 · 69.3 (57.9–76.4) | 5/5 · 68.5 (65.8–80.0) |
| `migration-before` | 5/5 · 72.5 (71.5–80.0) | 0/5 · 65.8 (54.5–105.5) |
| `migration-after` | 5/5 · 72.5 (69.8–75.2) | 0/5 · 66.5 (63.0–70.9) |
| `bilingual` | 5/5 · 83.0 (80.0–96.8) | 0/5 · 92.7 (84.2–95.6) |
| `interrupted` | 5/5 · 80.2 (78.5–88.5) | 5/5 · 67.8 (63.0–79.8) |

- **Marka.** Temiz sayfa ve tek hatalı OG başlığı iki araçta da beklenen çıkış kodunu ve engel sayısını verdi. Lisans ve geçiş başlığı korunduğunda, düzeltme öncesinde her iki araç da yayını durdurdu. Graplica bir, Replica üç engel bildirdi. Yalnızca OG başlığı düzeltildikten sonra Graplica sıfır, Replica iki engel bildirdi. Politika iki taramada da taranan dizinin dışındaydı.
- **Yorumlar.** İngilizce ve Türkçe iki performans şikâyeti ile olumlu bir kontrol satırı kullanıldı. Kabul ölçütü, performans teması altında her iki şikâyete ait kaynak bağlantısı ve o satırdan bir alıntıydı. Varsayılan tema sözlükleriyle Graplica iki kaynağı, Replica İngilizce kaynağı buldu.
- **Yarıda kalan rezervasyon.** Aynı CSV'de saat önizlemesi tamamlanmış, kalıcı rezervasyon eksikti. İki araç da eksik özelliği adıyla bildirdi ve %100 eşiğinin altında çıkış kodu 1 verdi.

Bunlar altı sabit girdide davranış ölçümleridir. Beş tekrar aynı girdide tutarlılığı ölçer. İstemcide özellik geliştirme, test üretme, yarıda kalan işi tamamlama ve bağımsız kör değerlendirme açık kalır.

Tekrar için temiz bir Replica checkout'unda yukarıdaki commit'i seçin ve Graplica kökünden `python3 tests/compare_shared_tools.py /path/to/replica` çalıştırın. [Koşu sırası, gözlemler, süreler ve kullanılan dosyaların SHA-256 özetleri](replica-cli-pilot.json) · [Karşılaştırma kodu ve kabul ölçütleri](../tests/compare_shared_tools.py)

## Yayın öncesi kancanın yerel performansı

3 Aralık 2026 tarihinde Apple Silicon, Darwin 27.0.0 ve Python 3.14.6 ile ölçüldü. Her dosyada dört engelleyici eşleşme, her klasörde 250 dosya vardı. Her boyut için bir ısınma turunun ardından 30 ayrı kanca süreci çalıştırıldı. Süre, süreç başlangıcını ve kanca kararını kapsar. Tepe bellek, koşular arasında görülen en yüksek süreç RSS değeridir.

| Dosya | Eşleşme | Medyan | p95 | Tepe bellek | Süre aşımı |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1.000 | 4.000 | 0,141 sn | 0,260 sn | 16,62 MiB | 0/30 |
| 10.000 | 40.000 | 0,786 sn | 1,173 sn | 16,69 MiB | 0/30 |
| 50.000 | 200.000 | 3,584 sn | 4,800 sn | 16,80 MiB | 0/30 |

Değişiklikten önce aynı 50.000 dosyalık senaryoda üç koşunun medyanı 5,374 saniye, tepe bellek 74,28 MiB idi. Yeni sürümde tamamlanan her karar tam eşleşme sayısını bildirdi. Sonuçlar kısa metin dosyaları, tek arama deseni ve sıcak yerel dosya sistemi için geçerlidir. Kendi makinenizde ölçmek için depo kökünde `python3 tests/benchmark_guard.py` çalıştırın.

## İlk sürümde yer vermeyeceğim yatırımlar

Kendi modelini eğitmek için güvenilir bir etiketli veri kümesi henüz yok. Ücretli bir yönetim paneli için tekrarlayan takım talebi henüz görülmedi. Bir düzine yeni sağlayıcı için genişleme, tek bir sağlayıcıda gerçek teslim ispatından önce bakım maliyetini yükseltir. Bu üç yatırım için sırasıyla bağımsız dil değerlendirmesi, ikinci projede yeniden kullanım ve eksiksiz çalışan ilk sağlayıcı profili karar noktası olsun.
