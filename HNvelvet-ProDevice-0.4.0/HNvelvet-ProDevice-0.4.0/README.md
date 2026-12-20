# HNvelvet ProDevice 0.4.0 — Business UI preview

Windows / Python 3.10+ / Android Platform Tools (ADB).

1. ZIP dosyasını tamamen çıkarın.
2. Python 3.10 veya üstünü kurun (py launcher dahil).
3. Android platform-tools içindeki adb.exe ve ilgili DLL dosyalarını uygulama klasörüne koyun veya platform-tools klasörünü PATH'e ekleyin.
4. run.bat dosyasını açın. İlk çalıştırmada internet gerekir (PySide6).
5. Telefonda USB hata ayıklamayı açıp bağlantıyı onaylayın.

## Arayüz
Referanstaki üç sütunlu cihaz yönetimi düzeninden esinlenen açık arayüz.
HNvelvet markası ve yüklenen SVG ikonları kullanılır. Apple Business ile bağlantılı değildir.
Bazı menü ikonları geçici olarak aynı SVG'yi kullanır.
Inter fontlarını fonts klasörüne ekleyebilirsiniz; yoksa Segoe UI kullanılır.

## Güç seçenekleri
Yalnızca bağlı ve yetkilendirilmiş cihazda, kullanıcı onayından sonra çalışır.
Yeniden başlat, bootloader, recovery, kapat ve uyku seçenekleri bulunur.
Cihazın izinlerine ve üreticisine göre bazı komutlar desteklenmeyebilir.
Uyku, Android KEYCODE_SLEEP gönderir; güvenli kilit ekranına geçiş cihaz ayarlarına bağlıdır.
Fastboot/recovery işlemleri veri silme işlemi değildir; bu modlarda ek işlem yapılmaz.

## Raporlar
0.3.0 sürümündeki yerel teknik raporlar korunmuştur. RAW TXT, düzenli TXT ve PDF.
Özel uygulama verileri, e-posta içerikleri ve parolalar toplanmaz.
Bu sürüm bir prototiptir; Python sözdizimi kontrol edildi, gerçek cihazda çalıştırılarak test edilmedi.
