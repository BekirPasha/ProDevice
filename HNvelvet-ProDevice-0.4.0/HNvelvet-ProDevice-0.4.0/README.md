# HNvelvet ProDevice 0.5.0

Windows masaüstünde çalışan, ADB üzerinden Android cihazlarını yerel olarak görüntülemek ve yönetmek için hazırlanmış bir Python / PySide6 uygulaması.

## Kurulum

1. ZIP dosyasını tamamen çıkarın.
2. Python 3.10 veya üstünü kurun (Windows Python Launcher / `py` komutu etkin olmalıdır).
3. Android Platform Tools içindeki `adb.exe` dosyasını uygulama klasörüne koyun veya Platform Tools klasörünü PATH'e ekleyin.
4. `run.bat` dosyasını çalıştırın. İlk çalıştırmada PySide6 kurulumu için internet gerekir.
5. Telefonda USB hata ayıklamayı etkinleştirin ve Android'in gösterdiği bilgisayar yetkilendirme penceresini onaylayın.

## Arayüz

Üç sütunlu, sade ve açık renkli kurumsal cihaz yönetimi arayüzü kullanır. Yerleşim ve görsel dil Apple Business'tan esinlenmiştir; uygulama Apple ile bağlantılı değildir. ProDevice'in amacı Android aygıtlarını ADB üzerinden yönetmektir.

Inter font ailesi `fonts/` klasörüne eklendiğinde yüklenir. Font bulunamazsa Windows'ta Segoe UI kullanılır.

## SVG ikonları

Arayüz `icons/` klasöründeki SVG kaynaklarını kullanır. Menü ikonları ve güç işlemleri için ayrı dosyalar bulunur. Güç işlemlerinin ikon renkleri:
- Yeniden başlat: mavi
- Kapat: kırmızı
- Uyku: sarı
- Fastboot ve Recovery: siyah

## Cihaz işlemleri

Cihaz listesi düzenli aralıklarla yenilenir. Bağlı cihaz seçildikten sonra cihaz ayrıntıları görüntülenebilir. Güç işlemleri yalnızca bağlı ve ADB tarafından yetkilendirilmiş cihazda, kullanıcı onayı alındıktan sonra gönderilir. Üreticiye ve Android sürümüne göre bazı komutlar desteklenmeyebilir.

Fastboot veya Recovery moduna yeniden başlatma yalnızca mod değişikliği komutudur; bu uygulama bu modlarda ek işlem veya veri silme yapmaz.

## Yerel raporlar

Raporlar RAW TXT, düzenli TXT veya PDF olarak dışa aktarılabilir. İçerik; cihaz/build bilgilerini, temel bellek ve depolama özetini ve kullanıcı tarafından yüklenmiş paket adlarını kapsar.

E-posta içerikleri, mesajlar, kişiler, parolalar, oturum belirteçleri veya uygulamaların özel verileri alınmaz. Raporlar sunucuya gönderilmez; kullanıcının seçtiği yerel dosyaya kaydedilir.

## Durum

Bu sürüm geliştirme sürümüdür. Gerçek Android cihazlarla tüm üretici/Android kombinasyonlarında uçtan uca test edildiği iddia edilmez. Herhangi bir raporu paylaşmadan önce içeriğini kontrol edin.
