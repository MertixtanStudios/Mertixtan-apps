# Hesap e-postalarını Resend ile geri getirme

Bu klasör, sitenin hesap servisine (`/opt/mertixtan/hesap/hesap.py`) doğrulama kodu ve
şifre sıfırlama maillerini Resend üzerinden gönderme yeteneği ekler.

| Dosya | Ne işe yarar |
|---|---|
| `eposta_kod.py` | Kod üretir, saklar (açık değil, özet olarak), doğrular ve maili Resend ile arka planda gönderir. Sınırlar ve test modu burada. |
| `resend_dene.py` | Ayarı gösterir ya da **sadece senin verdiğin adrese** bir deneme maili gönderir. |
| `anahtar-ekle.sh` | Resend anahtarını sunucuda sen yazarsın (ekranda görünmez). Önce deneme maili gönderir, başarısızsa hiçbir şeyi değiştirmez. |
| `paylas-hazirla.sh` | hesap.py'nin anahtarları maskelenmiş kopyasını ve sayfayı tek zip yapar (hiçbir şeyi değiştirmez). |
| `kur.sh` | Soru sormadan yedekler, kopyada test eder, canlıya alır; `geri-al` ile döner. MCP aracı bunu çalıştırır. |
| `resend.conf.ornek` | Ayar dosyasının örneği. |
| `test/` | 17 test. Sunucuda da çalışır. |

İki aşama var:

- **Aşama A (şimdi):** modülü ayrı bir klasöre kur, anahtarı gir, kendi adresine deneme maili al.
  Canlı siteye ve hesap.py'ye **hiç dokunmaz.**
- **Aşama B (hesap.py görülünce):** hesap.py'ye "kod iste", "şifremi unuttum" ve "kayıtta kod" uçlarını
  bağlamak, giriş penceresine alanları eklemek. Bunun için hesap.py'nin maskeli kopyası gerekiyor
  (A5. adım hazırlar).

Komutlar sunucuda `root` olarak çalıştırılır.

---

## En kısa yol: tek satır

Sunucuda root olarak (dosyaları bu herkese açık depodan indirir, sonra `kur.sh kur` ve `anahtar-ekle.sh` çalışır):

```bash
bash -c 'set -e; U=https://raw.githubusercontent.com/MertixtanStudios/Mertixtan-apps/hesap-resend/hesap-resend; D=/root/hesap-resend; rm -rf $D; mkdir -p $D/test; for f in eposta_kod.py resend_dene.py anahtar-ekle.sh paylas-hazirla.sh kur.sh resend.conf.ornek KURULUM.md test/test_eposta_kod.py; do curl -fsSL "$U/$f" -o $D/$f || { echo "İndirilemedi: $f"; exit 1; }; done; bash $D/kur.sh kur && bash /opt/mertixtan/posta/anahtar-ekle.sh'
```

Geri almak (son kurulumdan önceki hale döner):

```bash
bash /opt/mertixtan/posta/kur.sh geri-al $(ls -1 /root/yedekler | grep -- '-posta$' | tail -1)
```

## Tek komutla kurulum (MCP aracı ya da elle)

`kur.sh` soru sormaz; aynı sırayı kendisi yürütür ve her adımı doğrular:
yedek → yedeğin yedeği (sha256 ile karşılaştırılır) → `/opt/mertixtan/posta-yeni` kopyasına kurulum →
kopyada 17 test → canlıya alma → canlıda modül kontrolü. Bir adım başarısız olursa canlıya almaz;
canlı kontrol başarısız olursa kendiliğinden eski haline döner. Son satır `SONUC=TAMAM` ya da `SONUC=HATA`.

```bash
bash /root/hesap-resend/kur.sh durum          # hiçbir şey değiştirmez
bash /root/hesap-resend/kur.sh kur            # çıktıda YEDEK=... satırını not et
bash /opt/mertixtan/posta/kur.sh geri-al ZAMAN   # YEDEK= ile verilen zamana döner
```

Elle kalan tek adım anahtar girmektir: `bash /opt/mertixtan/posta/anahtar-ekle.sh` (A4).
Aşağıdaki A0–A3 adımları, `kur.sh`'nin yaptığının elle yapılışıdır.

## Aşama A

### A0. Dosyayı sunucuya yükle

`hesap-resend.zip` dosyasını telefona indir ve SFTP ile sunucuya `/root/hesap-resend.zip` olarak yükle
(telefondaki SSH uygulamasının SFTP bölümüyle ya da bilgisayardan `scp hesap-resend.zip root@SUNUCU_IP:/root/`).

```bash
rm -rf /root/hesap-resend && mkdir /root/hesap-resend
cd /root/hesap-resend && python3 -m zipfile -e /root/hesap-resend.zip . && ls
```

### A1. Yedek ve yedeğin yedeği (web klasörünün dışında)

```bash
T=$(date +%Y%m%d-%H%M)
mkdir -p /root/yedekler/$T /root/yedekler-ikinci
tar czf /root/yedekler/$T/opt-mertixtan.tgz -C /opt mertixtan
tar czf /root/yedekler/$T/site.tgz -C /var/www mertixtan
[ -d /etc/mertixtan ] && tar czf /root/yedekler/$T/etc-mertixtan.tgz -C /etc mertixtan
cd /root/yedekler/$T && sha256sum *.tgz > SHA256SUMS
cp -a /root/yedekler/$T /root/yedekler-ikinci/
cd /root/yedekler-ikinci/$T && sha256sum -c SHA256SUMS
chmod -R go-rwx /root/yedekler /root/yedekler-ikinci
echo "Yedek klasörü: $T"
```

Her satır `OK` demeli. Demiyorsa dur.

### A2. Kopyaya kur ve test et

```bash
rm -rf /opt/mertixtan/posta-yeni
mkdir -p /opt/mertixtan/posta-yeni
cp -a /root/hesap-resend/. /opt/mertixtan/posta-yeni/
cd /tmp && python3 -m unittest discover -s /opt/mertixtan/posta-yeni/test 2>&1 | tail -3
```

Son satır `OK` olmalı (yaklaşık 4 saniye sürer, bu testler mail göndermez).

### A3. Canlıya al (sadece yeni klasör, başka hiçbir şey değişmez)

```bash
[ -d /opt/mertixtan/posta ] && mv /opt/mertixtan/posta /root/yedekler/$T/posta-eski
mv /opt/mertixtan/posta-yeni /opt/mertixtan/posta
chown -R root:mertixtan /opt/mertixtan/posta
chmod 750 /opt/mertixtan/posta && chmod 640 /opt/mertixtan/posta/*.py && chmod 750 /opt/mertixtan/posta/*.sh
```

### A4. Anahtarı gir ve kendine deneme maili al

```bash
bash /opt/mertixtan/posta/anahtar-ekle.sh
```

- Eski kurulumdaki anahtarı bulursa "kullanayım mı" diye sorar. Bulamazsa anahtarı ister:
  Resend'de **API Keys** bölümünde **Sending access** yetkili, sadece `mertixtanstudios.com`
  alan adına izinli bir anahtar oluşturup buraya yapıştırırsın. Yazarken görünmez.
- Sonra deneme mailinin gideceği adresi sorar: **kendi adresini** yaz.
- `TAMAM` görürsen gelen kutunda `[DENEME] MertixtanStudios Resend bağlantısı çalışıyor` maili olmalı.
- Ayar dosyası test modunda başlar (`TEST_ALICI` = senin adresin). Aşama B'de kayıt ve şifre
  sıfırlamayı denerken başka kimseye mail gitmez. Denemeler bitince bu satırı boşaltırız.

Ayarı istediğin zaman göndermeden görmek için:

```bash
runuser -u mertixtan -- python3 /opt/mertixtan/posta/resend_dene.py --kontrol
```

### A5. hesap.py'nin maskeli kopyasını hazırla

```bash
bash /opt/mertixtan/posta/paylas-hazirla.sh
```

Sonunda `/root/paylas/paylas.zip` oluşur. İçinde anahtarları `***` ile kapatılmış hesap.py, sitenin
herkese açık sayfası ve servis bilgisi var. Komutun gösterdiği satırlarda gerçek bir şifre ya da anahtar
değeri görürsen gönderme, sadece satır numarasını söyle. Yoksa dosyayı SFTP ile telefona indirip
sohbete ekle.

### A geri alma

Aşama A canlı siteye dokunmadığı için geri almak sadece silmektir:

```bash
rm -rf /opt/mertixtan/posta /var/lib/mertixtan-posta /root/paylas
rm -f /etc/mertixtan/resend.conf
```

---

## Aşama B (hesap.py görüldükten sonra kesinleşecek)

Plan şu, ayrıntılar hesap.py'nin yapısına göre yazılacak:

1. hesap.py'ye 3 küçük ekleme:
   - `POST /api/hesap/kod_iste` `{eposta, amac: "kayit"|"sifre"}` → her zaman aynı cevap
     (adresin kayıtlı olup olmadığı anlaşılmaz).
   - `POST /api/hesap/sifre_sifirla` `{eposta, kod, yeni_sifre}` → kod doğruysa şifre hesap.py'nin
     kendi yöntemiyle değişir.
   - `kayit` ucu e-posta ile kayıtta `kod` da ister.
2. Giriş penceresine "Şifremi unuttum" ve kayıtta "Kodu gönder" alanı.
3. nginx'te sınırlı uç listesine `kod_iste|sifre_sifirla` eklenir.
4. Aynı sırayla: yedek → yedeğin yedeği → kopya servis ayrı portta (canlı veritabanının kopyasıyla)
   denenir → canlıya alınır. Geri alma: yedekten hesap.py ve index.html geri konur, servis yeniden başlar.
