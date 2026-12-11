# Mertixtan MCP: Claude'un siteyi senin onayınla güncellemesi

## MCP nedir, kısaca

MCP, Claude'un bir programın araçlarını kullanabilmesini sağlayan bir bağlantı türü. Bu paket sunucuna küçük bir program kurar. Claude bu programa `https://mertixtanstudios.com/mcp` adresinden bağlanır ve aşağıdaki araçları kullanabilir. Claude sunucuya SSH ile girmez, komut satırına erişmez. Sadece bu araçları kullanabilir.

Her canlıya alma senin kuralına göre gider:
1. Önce sitenin yedeği alınır.
2. Yedeğin bir kopyası daha alınır ve iki dosya karşılaştırılır.
3. Değişiklik canlıya değil, yedekten açılan bir kopyaya yapılır.
4. Kopya kontrol edilir.
5. Ancak sen onay verince canlıya alınır.
6. Ana sayfa açılmazsa iş otomatik geri alınır.

Yedekler web klasörünün dışında durur: `/var/backups/mertixtan` ve `/var/backups/mertixtan-kopya`.

## Kurulum (telefondan SSH, tek komut)

1. ConnectBot ile sunucuya root olarak bağlan.
2. Şu satırı yapıştır ve Enter'a bas:

```
mkdir -p /root/mcp-kur && cd /root/mcp-kur && curl -fsSL https://codeload.github.com/MertixtanStudios/Mertixtan-apps/tar.gz/refs/heads/mcp-sunucu | tar xz --strip-components=2 && bash kur.sh
```

3. Betik iki şey sorar:
   - **GitHub jetonu:** NEXORA kodu özel depoda olduğu için gerekir. Varsa yapıştır, yoksa Enter'a bas. Sonra da eklenebilir (aşağıda anlatılıyor).
   - **Bağlantı şifresi:** en az 12 karakter. Claude'u bağlarken tarayıcıda bu şifre sorulur. Başka yerde kullanmadığın bir şifre seç.
4. Betik kendi kendine şunları yapar:
   - nginx ayarlarını yedekler, kopyalar ve karşılaştırır.
   - Servisi kurup başlatır.
   - nginx'e `/mcp` satırını ekler ve `nginx -t` ile dener. Hata çıkarsa nginx'i eski haline döndürür, site etkilenmez.
   - Adresi dışarıdan dener.
5. En sonda `SONUC=TAMAM` yazmalı.

## Claude'a bağlama

1. Claude'da Ayarlar > Bağlayıcılar (Connectors) > Özel bağlayıcı ekle (Add custom connector) adımlarını izle.
2. Ad olarak `Mertixtan Site`, adres olarak `https://mertixtanstudios.com/mcp` yaz.
3. Bağlan'a bas. Açılan Mertixtan sayfasına 3. adımda belirlediğin şifreyi gir.
4. Bağlayıcının araç izinlerinde `canliya_al`, `geri_al`, `nexora_canliya_al`, `nexora_geri_al` ve `kurulum_calistir` için "her seferinde sor" seçeneğini seç. Böylece canlıya dokunan her adımda Claude'un yanında senin onay düğmen çıkar.
5. Deneme: Claude'a "Mertixtan Site ile site durumunu göster" yaz. Site klasörünü ve yedekleri anlatmalı.

## Araçlar ne yapar

**Sadece okur:**
- `site_durumu`, `dosya_listele`, `dosya_oku`: sitenin dosyalarını ve durumunu gösterir.
- `kontrol_et`: hazırlık kopyasını kontrol eder (index.html var mı, bozuk dosya var mı, korunan yerlere dokunulmuş mu).
- `nexora_durum`: NEXORA'nın durumunu gösterir.
- `sunucu_kodu_oku`: `/opt/mertixtan` altındaki kodu okur. Anahtarlar ve şifreler `***` olarak maskelenir. `.env` ve ayar dosyaları hiç açılmaz.

**Sadece yedek ve kopya üzerinde çalışır, canlıya dokunmaz:**
- `yedek_al`: yedek alır ve yedeğin kopyasını alır.
- `hazirlik_baslat`: yedeğin kopyasından çalışma kopyası açar.
- `dosya_yaz`, `dosya_sil`, `paket_yukle`: çalışma kopyasını değiştirir.
- `nexora_hazirla`: yeni NEXORA sürümünü ayrı klasöre kurar. Sonra testlerini çalıştırır ve verinin kopyasıyla ayrı bir portta dener.

**Canlıya dokunur, senin onayınla:**
- `canliya_al`: sadece kontrol edilmiş değişikliği canlıya alır.
- `geri_al`: son canlıya almayı geri alır.
- `nexora_canliya_al`: NEXORA'yı canlıya alır.
- `nexora_geri_al`: NEXORA'yı önceki sürümüne döndürür. İstenirse veriyi de yedekten geri yükler.
- `kurulum_calistir`: sadece ayar dosyasında izin verilen betikleri çalıştırır. Şu an izinli olan tek betik `hesap-resend/kur.sh` ve komutları `durum`, `kur` ve `geri-al`.

## Güvenlik

- **Giriş:** Claude'u bağlamak için şifren gerekir. Şifre sunucuda sadece karma (hash) olarak durur.
- **Oturum süreleri:** giriş jetonları 1 saat, yenileme jetonu 30 gün geçerli.
- **Kimler bağlanabilir:** sadece claude.ai ve claude.com adreslerine giriş verilir.
- **Yanlış şifre:** 5 kez yanlış girilirse giriş 15 dakika kilitlenir.
- **Anahtarlar:** API anahtarları (Resend gibi) MCP ile ya da sohbette hiç girilmez. Sen sunucuda kendin girersin, örneğin Resend için `anahtar-ekle.sh` ile.
- **Korunan yerler:** müşteri verisi site klasöründeyse `/etc/mertixtan-mcp/ayarlar.conf` içinde `MCP_PROTECTED` satırına ekle. Claude oraya hiç dokunamaz.

## Kapatma, oturumları kesme, kaldırma

- **Durdurmak için:** `bash /opt/mertixtan-mcp/kur.sh kapat`. Bundan sonra Claude hiçbir şey yapamaz.
- **Tekrar açmak için:** `bash /opt/mertixtan-mcp/kur.sh ac`.
- **Tüm Claude girişlerini iptal etmek için:** `python3 /opt/mertixtan-mcp/mertixtan_mcp.py oturumlari-kapat --ayarlar /etc/mertixtan-mcp/ayarlar.conf && systemctl restart mertixtan-mcp`.
- **Şifreyi değiştirmek için:** `python3 /opt/mertixtan-mcp/mertixtan_mcp.py sifre-belirle --ayarlar /etc/mertixtan-mcp/ayarlar.conf`.
- **Tamamen kaldırmak için:** `bash /opt/mertixtan-mcp/kur.sh kaldir`. nginx satırı ve servis silinir. nginx önce denenir, sorun olursa geri konur. Yedekler kalır.
- **Durumu görmek için:** `bash /opt/mertixtan-mcp/kur.sh durum`.
- **Sorun bulmak için:** `bash /opt/mertixtan-mcp/kur.sh tani`. Şifre ya da jeton yazdırmaz, çıktıyı Claude'a gönderebilirsin.
- **Güncellemek için:** kurulum komutunu aynen tekrar çalıştır. Şifre, ayarlar ve jeton korunur.

## GitHub jetonunu sonradan eklemek

1. GitHub'da Settings > Developer settings > Fine-grained tokens bölümünde bir jeton oluştur.
2. Depo olarak sadece `gizli-kaynak`, izin olarak sadece Contents: Read seç.
3. Sunucuda şunu çalıştır:

```
read -rsp "Jeton: " GT; echo; umask 077; printf '%s\n' "$GT" > /etc/mertixtan-mcp/github.token; unset GT
```

## Sorun çıkarsa

- **Kurulum adresin dışarıdan açılmadığını söylüyorsa:** Cloudflare'in bot koruması Claude'u engelliyor olabilir. Cloudflare'de `/mcp`, `/mcp-auth/` ve `/.well-known/oauth-` ile başlayan adresler için Bot Fight Mode ya da sorgu sayfası kapatılmalı.
- **Kurulum "nginx dosyası bulunamadı" derse:** sitenin nginx dosyasında `server_name mertixtanstudios.com` satırının altına `include /etc/nginx/snippets/mertixtan-mcp.conf;` ekle. Sonra `nginx -t && systemctl reload nginx` çalıştır.
- **Kayıtlara bakmak için:** `journalctl -u mertixtan-mcp -n 50`.
