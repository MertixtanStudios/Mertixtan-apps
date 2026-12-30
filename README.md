# MiMo · Klasik ve 2.0

Mertixtan Studios web arayüzleri için bağımsız güncelleme. Depodaki eski siteyi kurmaz. Ana sayfadaki MiMo girişleri ve #mimo adresi Klasik’i açar. MiMo 2.0, Stüdyo kartından ve ses ayarlarından açılabilir. Mevcut APK ve EXE bağlantıları yerinde kalır. Bu paket web sürümlerini günceller.

## Nasıl kullanılır?

1. Mikrofonla yalnızca yaz, ses dalgasıyla karşılıklı konuş. İlk kullanımda ses işleme yerini seç.
2. **Anlık yazı** uygun tarayıcılarda konuşurken ara sonuçları gösterir. Tarayıcı sağlayıcısı sesi sunucusunda işleyebilir. Destek cihaz, izinler ve ağa bağlıdır.
3. **MiMo sunucusu** kaydı konuşma bitince işler. Varsayılan sessizlik beklemesi 0,85 saniyedir. Çok erken kesilirse 1 veya 1,6 saniyeyi seç. Hızlı seçenek 0,48 saniyedir. Bu değerler yazıya çevirme süresi değildir.
4. Klasik’te “Yanıttan sonra dinle” isteğe bağlıdır ve ses ekranı kapatıldığında sıfırlanır. 2.0 canlı modda Başlat’tan sonra sesli görüşme devam eder. İki web sürümü de arka plana geçtiğinde dinlemeyi keser.
5. Ayarlarda yanıt tarzını, temayı ve son konuşmanın sürelerini görebilirsin. 2.0’ın otomatik ve MiMo sunucusu seçeneklerinde canlı konuşma için ayrıca web araması ve MiMo Türkçe sesi seçilebilir. Sesli yanıtlarda düşünme kapalıdır.
6. Sohbet geçmişinde ara veya sohbeti Markdown olarak indir. 60 sohbetten sonrasını otomatik kırpan kural kaldırıldı. Geçmiş tarayıcıda kalır. Site verileri silinirse kaybolabilir. Kullanılabilir alan, dosya, istek ve model sınırları geçerlidir. Model adı yanıtla birlikte bildirildiğinde görünür.

## Kurulum ve geri alma

Tek dosya olan kur.py, yeni web kaynaklarını ve uyarlama kodunu açık metin olarak içerir. Çalıştırmadan önce güvenilir sürümün SHA-256 özetini kontrol edin. Python 3.9 veya üzeri, Linux, curl ve mevcut MiMo sitesi gerekir. Python paket kurulumu yapılmaz.

    python3 -I -S -X utf8 kur.py

Kurucu yerel siteyi okur. Beklenen JavaScript sürümü, sayfa işaretleri veya kart yapısı değişmişse durur. Özgün uygulama betiklerini yerinde bırakır. Yeni betikleri ayrı adlarla oluşturur. Ardından iki giriş sayfasını, iki servis çalışanını ve ana sayfayı atomik dosya değişimleriyle günceller. HTTPS üzerinden yeni statik dosyaları ve iki hizmetin durumunu kontrol eder. Normal hata veya kontrol başarısızlığında yapılan değişiklikleri geri alır. Sunucu servisini, model ağırlıklarını, sistem yapılandırmasını veya kullanıcı konuşmalarını değiştirmez.

Geri almak için kurucunun ekranda gösterdiği özel yedek dizinindeki kur.py dosyasını --geri ile çalıştırın. Yedekleri internete yüklemeyin. Başka bir güncelleme yapılan dosyalar otomatik ezilmez. Eski bir sekme açıksa yenileyin.

Sitenin kendi özel kopyasında deneme için mutlak yol verin. Bu işlem kopyayı değiştirir ve yanına yedek koyar. Ağ kontrolü kapalıdır.

    python3 -I -S -X utf8 kur.py --test /tam/yol/site-kopyasi

## Kontrol edilenler

Chromium masaüstü ve mobil boyutlar, ara metin ve iptal olayları, sentetik Türkçe sesle MediaRecorder, canlı konuşma kontrolleri, model istekleri, kurulumun tekrarı, sürüm uyuşmazlığı, hata sonrası geri dönüş ve elle geri alma. Gerçek bir telefondaki tarayıcı ses sağlayıcısının hızı ölçülmedi.

Arayüz simgeleri için Lucide lisansı LICENSE.txt içinde ve dağıtılan betikte bulunur.
