# Mertixtan Combo MOS 1.2

[Android APK](https://raw.githubusercontent.com/MertixtanStudios/Mertixtan-apps/combo-mos-1-2/Mertixtan-Combo-MOS-1.2.apk) · [Windows EXE](https://raw.githubusercontent.com/MertixtanStudios/Mertixtan-apps/combo-mos-1-2/Mertixtan-Combo-MOS-1.2.exe)

Android 10 ve üstünde ana ekran, hızlı not, metin ve HTML dosyaları, cihaz bilgileri ve Freefall hızlı komutları Android bileşenleriyle çalışır. Linux araçları için güncel ve etkin Android System WebView gerekir. Freefall simgesinden **Linux’ta Freefall 0.3.0** seçeneğiyle Python sürümüne geçebilirsin.

Windows 10/11 x64 için kendi penceresinde açılan taşınabilir sürüm. [Microsoft Edge WebView2 Runtime](https://developer.microsoft.com/microsoft-edge/webview2/) gerekir. Uygulama başlangıçta harici tarayıcı açmaz. DeskDive 0.4.1 Windows kullanıcı klasörüne çıkarılır. Açma komutu onay ister. EXE kod imzası taşımaz.

## Oturumlar

Linux, uygulama içindeki x86 sanal makinesinde çalışır. İlk açılış biraz sürebilir. Kapatmadan önce kaydet düğmesine basıp kaydın tamamlanmasını bekle. Uygulama verilerini silersen yerel kayıtlar da silinir. Eski EXE’nin tarayıcı oturumundaki dosyalarını geçişten önce dışa aktar. Windows sürümünün yeni profili bu eski verileri otomatik olarak almaz.

Windows ve Android-x86 sanal makineleri için kendi uyumlu, 32 bit BIOS disk imajını seç. Bu paketlere Windows, Android-x86 veya macOS kurulum imajı eklenmedi. Windows bilgisayarda Combo MOS çalıştırmak için disk imajı gerekmez.

## Bileşenler

[Freefall 0.3.0](https://github.com/walidboulanouar/freefall/releases/tag/v0.3.0) komut planlama ve ayrıştırma modülleri Linux içinde çalışır. Android hızlı komutları yerel bir uyarlamadır. Freefall işlemleri Combo MOS araçlarıyla sınırlıdır. Sistemdeki diğer uygulamaların tamamını yönetmez. Linux konuğunun ağ aktarımı kapalıdır. İsteğe bağlı çevrimiçi model ve ses tanıma hizmetleri internet kullanabilir.

Bağımlılık ve kaynak bildirimleri uygulamadaki **Sistem hakkında → Lisanslar ve kaynaklar** bölümündedir. SHA256SUMS indirme bütünlük kontrolü için, kur.py ise yalnızca site yöneticisinin indirme kartını güncellemesi içindir.
