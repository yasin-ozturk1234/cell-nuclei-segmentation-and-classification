# Klasik Görüntü İşleme ve U-Net ile Hücre Çekirdeği Segmentasyonu ve Sekans Sınıflandırması

**Yasin Öztürk · Üsküdar Üniversitesi · Görüntü İşleme · 2026–2027 Güz Dönemi**

[Ana çalışma](main.ipynb) · [U-Net eğitimi](UNet_Starter.ipynb) · [Deney ayarları](config.json) · [Segmentasyon sonuçları](sonuclar/segmentasyon/segmentation_summary.csv) · [Sınıflandırma sonuçları](sonuclar/siniflandirma/metrics.csv)

## 1. Proje hakkında

Bir hücre çekirdeğinin şekli ve dokusu, görüntünün hangi mikroskopi kaydından geldiğini ne ölçüde gösterir? Aynı karedeki tüm çekirdeklerin kararları birleştirildiğinde başarı nasıl değişir?

Bu çalışmada [vize projesindeki klasik sayım yöntemi](https://github.com/yasin-ozturk1234/classical-cell-counting-image-processing) ve sıfırdan eğitilen U-Net aynı görüntülere uygulandı. Her yöntemin ürettiği maskelerden öznitelikler çıkarıldı. Sınıflandırma hedefi, Fluo-N2DH-GOWT1 veri kümesindeki iki sekansın kimliğidir. Sekans 01 sınıf 0, sekans 02 sınıf 1 olarak kodlandı.

**Temel bulgu** — U-Net çekirdekleri daha düşük sayım hatasıyla saptadı. Tek çekirdekten sekans tahmininde ise klasik maskelerle daha yüksek D15 dengeli doğruluğu elde edildi.

## 2. Veri seti ve deneysel tasarım

[Cell Tracking Challenge eğitim arşivi](https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip) iki sekansın her birinde 92 adet 1024 × 1024 piksellik görüntü içerir. Rastgele tohum **29030** olarak belirlendi. Yama çıkarımından önce iki sekansa aynı zaman blokları uygulandı.

| Grup | Her sekanstaki kare indeksleri | Toplam kare | Kullanım |
|---|---|---:|---|
| Geliştirme | 043–091 | 98 | Eğitim, öznitelik seçimi ve sınıf merkezleri |
| Doğrulama | 022–037 | 32 | Model, son işlem ve D12 seçimi |
| Test | 000–016 | 34 | Sabitlenmiş tahminlerin değerlendirilmesi |
| Tampon | 017–021 ve 038–042 | 20 | Gruplar arasında zaman aralığı bırakılması |

Piksel uyumu için bilgisayar destekli ST maskeleri, sayım ve iz analizi için TRA işaretleri kullanıldı. Uzmanların çizdiği GT maskeleriyle yalnızca ortak eşleşmeler değerlendirildi. Üç final test karesi vize çalışmasında da yer aldı. Aynı çekirdek farklı karelerde tekrar görülebildiği için gözlemler biyolojik olarak bağımsız kabul edilmedi.

[Kare bölünmesi](envanter/split.csv) · [İz kesişimleri](envanter/tracks.csv) · [Vizeyle kesişim](envanter/midterm_overlap.csv)

## 3. Yöntemler

**A — Klasik yöntem.** Görüntü 1. ve 99. yüzdelikler arasında gerildi. 5 × 5 Gauss filtresi, 50 eşiği ve 5 × 5 morfolojik kapama uygulandı.

**B — U-Net.** 256 × 256 piksellik yamalarla sıfırdan eğitilen ağın olasılık haritasına 0,50 eşik uygulandı. Eğitim 14 epoch sürdü. Ortalama doğrulama ST Dice değerinin 0,9624 olduğu 9. epoch seçildi.

Her iki yöntemde sekiz komşulukla bağlı bileşenler belirlendi ve 20 pikselden küçük nesneler çıkarıldı. Watershed doğrulamada sayım hatasını artırdığı için temel yöntem korundu.

### Öznitelik çıkarımı ve seçim

Her çekirdek için sekizer yoğunluk, şekil ve doku ölçüsü hesaplandı. Doku analizinde 32 gri düzey, bir piksel uzaklık ve dört yönde gri düzey eş oluşum matrisi (GLCM) kullanıldı. Her özniteliğin kare içi ortalaması, standart sapması ve medyanı alınarak 72 kare özelliği oluşturuldu.

Eksik değerlerin tamamlanması, Fisher sıralaması, Cohen d, Spearman korelasyonuna göre seçim ve standartlaştırma için geliştirme kümesi kullanıldı. Sekans kodu, kare numarası, zaman, konum ve nesne kimliği sınıflandırıcıya verilmedi.

### Sınıflandırma deneyleri

| Deney | Birim | Yöntem |
|---|---|---|
| D01–D07 | Çekirdek | Yoğunluk, şekil ve doku grupları ile birleşimleri |
| D08–D10 | Çekirdek | Seçilen ilk 10, 5 ve 3 özellik |
| D11 | Çekirdek | En yüksek Fisher puanlı özellikte tek eşik |
| D12 | Kare | Doğrulamada seçilen D10 tahminlerinin çoğunluk oyu |
| D13–D14 | Kare | 72 istatistiksel özet ve bunlardan seçilen 10 özellik |
| D15 | Çekirdek | Sekiz şekil ölçüsü ve çekirdek içinde normalize edilmiş sekiz doku ölçüsü |
| D16 | Kare | D15 oyları, eşitlikte ortalama merkez uzaklığı |

## 4. Test sonuçları

| Ölçüt | A · Klasik | B · U-Net |
|---|---:|---:|
| Dice (ST) | 0,8512 | 0,9577 |
| IoU (ST) | 0,7419 | 0,9192 |
| Sayım MAE (TRA) | 6,29 | 1,56 |
| Sayım RMSE (TRA) | 8,13 | 1,87 |
| Ortalama işlem süresi (ms/kare) | 54,75 | 86,18 |
| Saptanan test nesnesi | 999 | 844 |
| **D15 dengeli doğruluk** | **%68,90** | **%60,29** |
| D15 F1 | 0,7151 | 0,5800 |
| D12, D13 ve D14 dengeli doğruluk | %100 | %100 |
| D16 dengeli doğruluk | %100 | %94,12 |

Birincil ölçüt D15 dengeli doğruluğudur. A ve B farklı nesneler ürettiğinden D15 sonuçları aynı çekirdeklerin bire bir karşılaştırması olarak yorumlanamaz. Kare kararları ise aynı 34 test karesine dayanır.

Örneğin sekans 02’nin t008 karesinde TRA sayısı 23’tür. U-Net 23 çekirdek buldu, ancak D16’da 12 oy sekans 01’e, 11 oy sekans 02’ye gitti. Klasik yöntem 33 çekirdek bulmasına rağmen kareyi doğru sınıflandırdı.

### Kontroller ve sınırlılıklar

- **Görsel değerlendirme.** İlk on doğrulama karesinde yanıtlar görüntü özellikleri değerlendirilmeden rastgele işaretlendi. İlk kayıt korundu. Beş doğru yanıt görsel ayırt etme becerisini ölçmez. Bu nedenle D12 ile insan başarısı arasında çıkarım yapılamaz. [Kontrol tablosundaki](sonuclar/kontroller/controls.csv) `visual / insan` satırı bu kaydı gösterir.
- **Ön işleme.** Maskeler sabitken B–D07 test dengeli doğruluğu ham görüntüde %62,21, CLAHE sonrasında %56,83 oldu.
- **B1 ve B2.** Sekans 02 testinde yalnız bir GT karesi bulunduğu için B1 skoru üretilmedi. B2’deki 21 ortak çekirdeğin 19’u aynı kareye aittir.
- **B3 ve B4.** Arka plan tek başına %76,47 dengeli doğruluk sağladı. Test izlerinin sekans 01’de %95,7’si, sekans 02’de %65,6’sı geliştirmede de görüldü. Yeni mikroskop kayıtlarına genelleme için bağımsız sekanslar gereklidir.

## 5. Depo yapısı

| Konum | İçerik |
|---|---|
| [envanter/](envanter/) | Başlangıç kayıtları, veri bölünmesi, izler ve vize kesişimi |
| [deneyler/](deneyler/) | [Eğitim günlüğü](deneyler/training.csv), [son işlem](deneyler/post_validation.csv), [kilitli tahminler](deneyler/predictions.csv) ve deney sırasında üretilen envanter |
| [oznitelikler/](oznitelikler/) | [Çekirdekler](oznitelikler/cells.csv), [kareler](oznitelikler/frames.csv) ve [seçim istatistikleri](oznitelikler/selection.csv) |
| [sonuclar/](sonuclar/) | [Segmentasyon](sonuclar/segmentasyon/), [sınıflandırma](sonuclar/siniflandirma/), [kontroller](sonuclar/kontroller/) ve [ek analizler](sonuclar/ek_analizler/) |
| [denetle.py](denetle.py) | Defter, veri bölünmesi, tahmin, oylama ve ölçüm kontrolleri |

## 6. Kurulum ve çalıştırma

### Kayıtlı sonuçları veri seti indirmeden denetleme

Depoyu indirin ve terminali `denetle.py` dosyasının bulunduğu klasörde açın. Python 3.12 ile Windows PowerShell üzerinde aşağıdaki komutları çalıştırın.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install "pandas>=2.2,<3" "nbformat>=5.10,<6"
.\.venv\Scripts\python.exe denetle.py olcum
```

Linux veya macOS üzerinde aynı kontrol için aşağıdaki komutları kullanın.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install "pandas>=2.2,<3" "nbformat>=5.10,<6"
.venv/bin/python denetle.py olcum
```

Denetim, 32 deneyin doğrulama ve test için toplam 64 ölçüm satırını, D16 oylarını ve 328 yöntem–kare kaydını kontrol eder. Son mesaj **Ölçüm ve örnek sayısı kontrolleri geçti.** olmalıdır. Bu işlem U-Net eğitimini çalıştırmaz.

### Deneyleri Google Colab’da yeniden üretme

Tam bağımlılık listesi [requirements.txt](requirements.txt) dosyasındadır. Yerel analiz ortamında `python -m pip install -r requirements.txt` kullanabilirsiniz. Colab’da hazır CUDA ve PyTorch eşleşmesini koruyun. Aynı ortamda iki OpenCV dağıtımı kurmayın.

Analiz oturumunda Python 3.13.18, NumPy 2.4.6, pandas 2.2.3, SciPy 1.16.3, scikit-image 0.25.2, OpenCV 5.1.0, Pillow 13.0.0 ve Matplotlib 3.10.0 kaydedildi. U-Net eğitimi Tesla T4 ve PyTorch 2.14.1+cu130 ile yapıldı. Yerel kurulum için önerilen sürümler ve deneyde kaydedilen sürümler farklı olabilir.

1. [Google Colab](https://colab.research.google.com/) içinde iki defteri ayrı ayrı açın. Her yeni oturumda eğitim arşivini `Fluo-N2DH-GOWT1.zip` adıyla yükleyin. Her aşamada ilk hücredeki ayarları yaptıktan sonra tüm hücreleri sırayla çalıştırın.
2. **Hazırlık.** `main.ipynb` içinde `ASAMA = "hazirlik"` seçin. Yeni bir görsel değerlendirme için sayısal sonuçları incelemeden önce gizli sıradaki kareleri inceleyin ve kendi seçimlerinizi kaydedin. `Hazirlik.zip` dosyasını indirin.
3. **Eğitim.** GPU oturumunda `UNet_Starter.ipynb` içindeki `SON_BES = '27004'` ayarını koruyun. Önce `PILOT = True` çalıştırın. Ardından `PILOT = False` yapıp oturumu yeniden başlatın. Nihai modeli sıfırdan eğitin ve `UNet_final_29030.zip` dosyasını indirin.
4. **Tahmin.** Ana deftere `Hazirlik.zip` ve `UNet_final_29030.zip` yükleyin. `ASAMA = "tahmin"` ile `Kilit.zip` oluşturun. Ayarları, çıktısız kodu ve arşivdeki `commit_1/` içeriğini test ölçümlerinden önce kaydedin.
5. **Ölçüm.** `Kilit.zip` ile `ASAMA = "olcum"` çalıştırın. `COMMIT_1` alanına kendi tahmin kaydınızın tam kimliğini yazın. `Sonuc.zip` içindeki `commit_2/` dosyalarını ikinci kayıtta saklayın.
6. **Rapor.** `Sonuc.zip` ile `ASAMA = "rapor"` kullanın. `COMMIT_1`, `COMMIT_2`, `GITHUB` ve beş adet en fazla 300 karakterlik `YORUMLAR` alanını doldurun. Defterdeki yorumlar ve rastgele seçim açıklamaları burada bildirilen çalışmaya özgüdür. Yeni bir denemede rapor metnini gerçek uygulamanıza göre güncelleyin. `Ozel_Teslim.zip` dosyasını özel olarak saklayın.

Her aşamanın ZIP çıktısını oturum kapanmadan indirin. Aynı aşamayı tekrarlamak için temiz çalışma dizini kullanın. Ana defterin oluşturduğu PDF, özel teslimdeki sayfa düzeninden farklıdır.

## 7. Deney kayıtları ve veri paylaşımı

| Kayıt | İçerik |
|---|---|
| [9632a3c](https://github.com/yasin-ozturk1234/cell-nuclei-segmentation-and-classification/commit/9632a3c2d32fccf8ff5a915937ea29304942d37d) | Kaynak kod, deney ayarları ve test tahminleri |
| [5463fa9](https://github.com/yasin-ozturk1234/cell-nuclei-segmentation-and-classification/commit/5463fa92d17fb4ec01fac3ea641c2b81a23e8cf0) | Test metrikleri ve kontrol sonuçları |

Dosyalar daha sonra konuya göre klasörlere ayrıldı. Deney kayıtlarındaki tahminler ve ölçümler korundu. Başlangıç envanteri ile deney envanteri, bölünme denetimi için ayrı saklanır.

Ham görüntüler, maskeler, gömülü defter çıktıları, eğitim ağırlıkları ve özel rapor bu depoda paylaşılmaz. Görüntüleri [Cell Tracking Challenge](https://celltrackingchallenge.net/2d-datasets/) üzerinden temin edebilirsiniz.

## 8. Kaynaklar ve yapay zekâ kullanımı

Çalışmada ders kapsamında sağlanan U-Net başlangıç kodu, final yönergesi ve vize projesi kullanıldı. U-Net mimarisi için Ronneberger, Fischer ve Brox (2015), doku analizi için Haralick, Shanmugam ve Dinstein (1973) temel alındı.

Kod geliştirme, hata ayıklama, sonuçların yorumlanması ve rapor düzenlemesinde ChatGPT desteği alındı. Model eğitimi Google Colab üzerinde gerçekleştirildi. Deney kayıtları, içerik ve bilimsel değerlendirmelerden çalışmanın yazarı sorumludur.
