# Hücre çekirdeklerinden görüntü sekansını belirleme

**Yasin Öztürk • Üsküdar Üniversitesi • Görüntü İşleme • 2026–2027 güz dönemi**

Bu çalışma aynı iki zaman dizisinde vizedeki Pipeline A’yı ve sıfırdan eğitilen U-Net’i karşılaştırır. Hedef, bir çekirdekten ve bir karenin tüm çekirdeklerinden sekans kimliğini tahmin etmektir. Birincil sonuç A–D15 ve B–D15 çekirdek düzeyi dengeli doğruluğudur. Kod sınıf 0 için 01, sınıf 1 için 02 kullanır.

[Ana çalışma](main.ipynb) · [U-Net eğitimi](UNet_Starter.ipynb) · [Kurulum](#başlarken) · [Deney ayarları](config.json)

## Test sonuçları

| Ölçüt | Pipeline A | U-Net |
|---|---:|---:|
| Dice (ST) | 0,8512 | 0,9577 |
| IoU (ST) | 0,7419 | 0,9192 |
| Sayım MAE (TRA) | 6,29 | 1,56 |
| D15 çekirdek düzeyi dengeli doğruluk | %68,90 | %60,29 |

34 test karesinde U-Net, ST maskeleriyle daha yüksek örtüşme ve TRA sayımlarına göre daha düşük hata sağladı. D15 deneyinde Pipeline A ile bulunan çekirdeklerde sekans tahmini daha başarılıydı. İki yöntem farklı sayıda nesne ürettiği için bu karşılaştırma aynı çekirdekler üzerinde yapılmış eşleştirilmiş bir deney olarak yorumlanamaz.

[Segmentasyon özeti](sonuclar/segmentasyon/segmentation_summary.csv) · [D01–D16 sonuçları](sonuclar/siniflandirma/metrics.csv)

## Depo düzeni

| Klasör | İçerik |
|---|---|
| [envanter](envanter/) | Başlangıç envanteri, kare bölünmesi ve izler |
| [deneyler](deneyler/) | Eğitim günlüğü, doğrulama seçimleri, tahminler ve koşu sırasında üretilen envanter |
| [oznitelikler](oznitelikler/) | Çekirdek ve kare tabloları, doku ölçümleri ve öznitelik seçimi |
| [sonuclar](sonuclar/) | [Segmentasyon](sonuclar/segmentasyon/), [sınıflandırma](sonuclar/siniflandirma/), [kontroller](sonuclar/kontroller/) ve [ek analizler](sonuclar/ek_analizler/) |

Mevcut sonuçları veri setini indirmeden kontrol etmek için bağımlılıkları kurduktan sonra depo kökünde `python denetle.py olcum` çalıştırın. Betik, başlangıçtaki ve deney sırasında üretilen bölünme tablolarını karşılaştırır.

## Deney kayıtları

İki yöntem için D01–D16 doğrulama ve test tahminleri sabitlendi. Bu kayıtta 8.875 çekirdek gözlemi, 328 yöntem–kare kaydı ve 42.720 tahmin satırı bulunur. [İlk kayıt](https://github.com/yasin-ozturk1234/cell-nuclei-segmentation-and-classification/commit/9632a3c2d32fccf8ff5a915937ea29304942d37d) tahminleri içerir. Test ölçümleri [ikinci kayıtta](https://github.com/yasin-ozturk1234/cell-nuclei-segmentation-and-classification/commits/main/) ayrı tutuldu.

Her iki yöntemde D12 için doğrulamada D10 seçildi. Son işlemde temel bağlı bileşen yaklaşımı seçildi. D16 oy eşitliğinde ortalama uzaklığı daha küçük olan sınıfı, ikinci eşitlikte sınıf 0’ı kullanır. Denetim betiğindeki ters karşılaştırma düzeltildi, kaydedilmiş tahminler değişmedi.

U-Net eğitiminde Tesla T4 kullanıldı. Başlangıç ayarları yeniden üretim için korunmuştur. Nihai eğitimde PILOT=False ve tahmin üretiminde ASAMA="tahmin" kullanıldı. Çalışma sürümleri config.json içindedir.

## Başlarken

Bu kaynak paketi çalıştırılabilir iki defteri ve gerçek veri envanterini içerir. Model, kişisel gözlemler, ölçüm çıktıları ve rapor deneyleri yürütürken oluşur. Eğitim ve gözlem öğrenciye aittir. Sonuçlar elde edilmeden performans iddiasında bulunulmaz.

1. [Google Colab](https://colab.research.google.com/) içinde **Dosya → Not defteri yükle** ile bilgisayarınıza çıkardığınız `main.ipynb` dosyasını açın. ZIP dosyasını defter olarak açmayın.
2. Sol dosya paneline [Fluo-N2DH-GOWT1 eğitim ZIP’ini](https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip) olduğu gibi yükleyin. Bilgisayarınızda mevcut arşivi kullanabilirsiniz. Eğitim arşivinin SHA-256 özeti `1a7bd9a7d1d10c4122c7782427b437246fb69cc3322a975485c04e206f64fc2c`. Yarışma test arşivini kullanmayın.
3. İlk kod hücresinde `ASAMA = "hazirlik"` bırakın. Varsa özel gözlem formunun oluşturduğu `gozlem.csv` dosyasını da yükleyin. Yoksa defter iki etiketli geliştirme örneğini ve sırayla on gizli doğrulama karesini gösterir. Seçimlerinizi **sayısal sonuçlara bakmadan** kendiniz yapın. HTML ve defter aynı sırayı kullanır. Bir kez cevaplayın.
4. **Çalışma zamanı → Tümünü çalıştır** ile başlatın. Beklenen toplamlar 98 geliştirme, 32 doğrulama, 34 test ve 20 tampon karesidir. `Hazirlik.zip` dosyasını saklayın. Tarayıcı indirmeyi engellerse Colab dosyalar panelinden indirin. Oturum kapanınca dökümler silinebilir.

### Çalışma ortamı

Google Colab’da önce kurulu paketleri kullanın. GPU hızlandırıcı yalnız eğitimde gereklidir. NumPy, Pandas, SciPy, scikit-image, OpenCV, Pillow, Matplotlib ve Torch içe aktarılmalıdır. Eksik paket varsa yeni hücrede yalnız eksik paketi örneğin `%pip install "scikit-image>=0.24,<0.27"` ile kurun ve gerekirse oturumu yeniden başlatın. Aynı ortamda iki OpenCV dağıtımı kurmayın. Önerilen GPU Tesla T4. Gerçek donanım ve sürümler eğitim ve deney ayarlarına işlenir.

Yerel analiz için Python 3.12 sanal ortamı açın. `python -m pip install -r requirements.txt` ardından `python -m pip install jupyterlab` ve `jupyter lab` kullanın. Aktarılan dosyaları defterle aynı klasöre koyun. U-Net eğitimini ders duyurusu gereği öğrencinin Google Colab oturumunda yürütün.

### U-Net • Pilot ve nihai

1. Hazırlık dosyasını sakladıktan sonra `UNet_Starter.ipynb` defterini Colab’da açın. GPU seçin. İlk kod hücresinde `SON_BES = '27004'`, `PILOT = True`. Seed 29030. İlk denemede 6 geliştirme karesi ve 96 yama, 4 doğrulama karesi ve 64 yama beklenir. En çok 12 epoch çalışır. Dört maske üretilir. İndirme sorununda veri ZIP’ini sol panele yükleyin.
2. Eğitim eğrilerini, iki sekansın örneklerini ve dört maskeyi kontrol edin. Pilot arşivini özel olarak saklayın.
3. Aynı defterde yalnız `PILOT = False` yapın. Çalışma zamanını yeniden başlatın, veri arşivinin erişilebilirliğini kontrol edin ve bütün hücreleri baştan çalıştırın. Pilot ağırlıklarını yüklemeyin. Tek model, 98 geliştirme karesi (1.568 yama), 32 doğrulama karesi (512 yama), en çok 30 epoch, sabır 5. En iyi ortalama doğrulama ST Dice ağırlıkları seçilir.
4. `UNet_final_29030.zip` dosyasını mutlaka indirin. İçinde 164 maske, model, öğrenme günlüğü, doğrulama tablosu, yapılandırma, bölünme ve çıkarım süreleri olmalıdır. Bu arşiv özeldir. Hücre çıktıları GitHub’a gitmemelidir.

### Ana defter • Tahmin, ölçüm ve rapor

Her aşama için ilk hücrede modu ayarlayın ve en baştan tüm hücreleri çalıştırın. **Her satırda veri ZIP’i de gereklidir.** Aynı aşamayı yeniden çalıştırırken temiz dizin kullanın ve daha önceki ZIP’leri koruyun. Oturum değişiminde önceki ZIP’leri tam adlarıyla yeniden yükleyin. Dosyaları açmak veya başka bir klasöre taşımak gerekmez.

| ASAMA | Veri ZIP’i dışındaki girdiler | Beklenen yerel çıktı |
|---|---|---|
| hazirlik | İsteğe bağlı gozlem.csv | Hazirlik.zip |
| tahmin | Hazirlik.zip ve UNet_final_29030.zip | Kilit.zip |
| olcum | Kilit.zip ve ilk Git kimliği | Sonuc.zip ve arşiv içinde On_Inceleme.pdf |
| rapor | Sonuc.zip, iki Git kimliği, depo URL’si ve beş yorum | Ozel_Teslim.zip ve arşiv içinde Rapor.pdf |

Aşağıdaki iki kayıt adımı deneyi yeni bir depoda tekrarlamak içindir. Bu aşamalar arşivlerin özgün dosya düzenini kullanır. Yukarıdaki klasör düzeni iki kayıt tamamlandıktan sonra uygulanır.

**Birinci Git kaydı.** `Kilit.zip` içindeki yalnız `commit_1/` klasörünün içeriğini depo köküne kopyalayın. Bu paketin orijinal, çıktısız iki defterini, README’yi, requirements.txt dosyasını, denetim kodunu ve .gitignore dosyasını aynı kayda ekleyin. Deneyde kod değiştiyse kullanılan güncel kaynakları çıktılarını temizleyerek ekleyin. `predictions.csv`, `config.json`, `split.csv` ve eğitim kaydının bulunduğunu doğrulayın. Henüz test metrikleri bulunmamalıdır. Örnek mesaj “Kaynak kodu, ayarları ve test tahminlerini sabitle”. Gerçek Git kimliğini kopyalayın. İlk ZIP’i değiştirmeyin.

**İkinci Git kaydı.** `ASAMA = "olcum"` ve `COMMIT_1` alanını doldurun. Yeni ölçüm aşaması kilitli dosyaların özetlerini denetler. `Sonuc.zip` içinden yalnız `commit_2/` içeriğini depo köküne ekleyin. `metrics.csv`, `segmentation.csv` ve kontrol dosyalarını doğrulayın. Örnek mesaj “Sabit tahminlerin test ölçümlerini ve kontrol sonuçlarını ekle”. İkinci Git kimliğini alın. Kimliklerin depoya ait olduğu ayrıca elle doğrulanmalıdır. Kod yalnız biçimi ve dosya bütünlüğünü denetler.

**Rapor.** Ön inceleme PDF’sini okuyun. `ASAMA = "rapor"` seçin. `COMMIT_1`, `COMMIT_2`, `GITHUB` ve `YORUMLAR` alanlarını doldurun. Beş soruya kendi örneklerinizi kullanarak en çok 300’er karakter yazın. Gerekirse tartışmayı ekiyle genişletin. Çıktı PDF’sinin şekillerini, sayfa taşmalarını, kaynaklarını ve CSV uyumunu kontrol edin. Özel arşivde `unet/best_model.pth` bulunur. Öğretim elemanına raporu, kaynakları, model dosyasını veya erişim bağlantısını ve tabloları ders duyurusuna göre sunun. Ön inceleme PDF’si teslim raporu değildir.

**Gizlilik.** Veri ZIP’ini, formu, görüntüleri, örnek grafiklerini, maskeleri, raporu, özel arşivleri ve çalıştırılmış defter çıktılarını herkese açık depoya eklemeyin. `git add .` kullanmak yerine dosyaları ayrı seçin. Öğrenci numarası ve yorumlar yalnız özel raporda yer almalıdır. Depo için verilen kod defterlerinin içinde tam öğrenci numarası bulunmaması için rapor modunda numara ayrıca alınır.

## Bilimsel tasarım

- Yöntem A vize teslimindeki 234 hücreli defterin Pipeline A kodunu izler. Yüzdelik 1–99, Gauss 5×5, T=50, bir kare 5×5 kapama, 8 komşuluk ve en az 20 piksel. Yöntem B hocanın v2 U-Net kodudur. Girdi yolu, cihaz ve süre kaydı uyarlandı. Mimari, eğitim döngüsü, kayıp ve seçim koşulu korundu.
- İki yöntemde de doğrulama MAE üzerinde temel ayırma ile h=4 watershed karşılaştırılır. Eşitlikte temel ayar seçilir. Yöntem içinde sekansa göre ayar değiştirilmez. Sınırdaki nesneler korunur. Tahmin süresi disk erişimini dışarıda tutar. Oturum ve cihaz farkı hız yorumuna eklenmelidir.
- ST eğitim hedefi ve tam kare piksel karşılaştırması içindir. TRA pozitif kimlikleri sayım içindir. GT yalnız tanımlı nesnelerde kullanılır. Tüm pikselleri açıklanmış kabul etmiyoruz. İki yöntemin ortak GT nesneleri IoU ≥ 0,50 ile bire bir eşleşir. B1 için sınıf ve grup başına en az iki GT karesi ölçütü bu uygulamanın ön kararıdır. 02’de testte tek GT karesi bulunduğu için B1 yeterli kabul edilmez. B2, B3 ve B4 ayrıdır.
- D01–D11 ve D15 çekirdek, D12–D14 ve D16 kare düzeyindedir. Eksikler, ölçek, sıralama ve sınıf merkezleri geliştirmeden hesaplanır. D12 doğrulama kararına dayanır. D16 yeni model kurmadan D15 uzaklıklarını ve oylarını birleştirir. `pred=-1` karar yok anlamındadır. Her iki yöntemde 16’şar deney, iki değerlendirme grubu ve 64 ana metrik satırı beklenir.
- `envanter/` gerçek arşivden üretilmiş başlangıç kayıtlarıdır. `inventory.csv` yoğunluk aralığı ve yolları, `split.csv` ortak bölünmeyi, `tracks.csv` sekans içi iz kesişimlerini, `midterm_overlap.csv` vizeyle örtüşmeyi verir. CSV’lerde sekans kodlarını metin olarak okuyun. Zaman blokları bağımsız hücre örnekleri garanti etmez.

## Kaynak ve kullanım beyanı

Üsküdar Üniversitesi Görüntü İşleme final yönergesi v5, öğretim elemanının UNet_Starter_v2 defteri, Yasin Öztürk’ün ara sınav teslimi ve Cell Tracking Challenge eğitim verisi kullanılmıştır. Kod ve rapor hazırlığında ChatGPT desteği alınmıştır. Çalışmayı sunan kişi kendi ölçümlerini, yorumlarını ve dersin akademik kullanım koşullarını doğrulamalıdır.

## Otomatik denetim

Proje kökünde `python denetle.py` çıktısız defter yapısını, Python sözdizimini ve başlangıç envanterini denetler. İlk sürümde, ilk kayıt öncesi `python denetle.py tahmin` ile tahmin anahtarlarını ve D16 oylarını kontrol edin. İkinci kayıtta ve güncel sürümde `python denetle.py olcum` ile 64 ölçüm satırını, doğruluk ve dengeli doğruluk hesaplarını yeniden kontrol edin. Komutlar defterleri çalıştırmaz.

## Dosya sözlüğü

| Dosya | İçerik |
|---|---|
| inventory.csv, split.csv, tracks.csv, midterm_overlap.csv | Kaynak kareler, ortak bloklar, iz ve vize kesişimleri |
| config.json, training.csv, post_validation.csv | Sabitler, donanım, zaman, seçilen epoch ve ayırma kararı |
| segmentation.csv, segmentation_summary.csv | ST ile piksel, TRA ile nesne sayısı, ms/kare ve eşleşmeyen nesneler |
| cells.csv, frames.csv | Kare içi nesne anahtarı, konum, 24 özellik, D15 dokusu ve 72 kare ölçüsü |
| selection.csv, d12_choice.csv | Geçerli örnekler, Fisher, Cohen d, sıralama, medyanlar, z ölçeği ve merkezler |
| predictions.csv, metrics.csv | Tahminler, D15 uzaklıkları, D16 oyları, doğrulama ve test ölçümleri |
| controls.csv, visual.csv, boundary.csv, glcm.csv | Ön işleme ve gözlem kontrolleri, ortak GT nesneleri ve doku taraması |

Tanımsız ölçüler NA olarak saklanır. Zaman ve konum alanları yalnız denetim ve eşleştirme içindir. Çekirdekler için aynı sekans ve karede obj pozitif nesne kimliğidir. Kare kararlarında obj sıfırdır.
