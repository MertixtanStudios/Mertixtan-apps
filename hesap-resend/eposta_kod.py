"""
MertixtanStudios hesap e-postaları (Resend ile).

Bu dosya tek başına çalışır, sadece Python'un kendi kütüphanelerini kullanır.
hesap.py bunu içe aktarıp iki işlevini çağırır:

    from eposta_kod import KodServisi
    KOD = KodServisi()                       # ayarları /etc/mertixtan/resend.conf'tan okur

    KOD.kod_iste(eposta, "kayit", ip, hesap_var=False)
    KOD.kod_iste(eposta, "sifre", ip, hesap_var=True, ad="Deniz")
    KOD.kod_dogrula(eposta, "kayit", "123456")   # True / False

Güvenlik kuralları:
- kod_iste her durumda AYNI cevabı döndürür ve hemen döner. Mail arka planda gider.
  Böylece cevaba ya da süreye bakarak "bu e-posta kayıtlı mı" anlaşılamaz.
- Kodlar veritabanında açık durmaz (HMAC özeti tutulur), 10 dakika geçerlidir,
  en fazla 5 yanlış denemeye izin verilir, kullanılınca silinir.
- Adres, IP ve genel gönderim için sınırlar vardır (ayarlardan değişir).
- API anahtarı ve kodlar asla günlüğe yazılmaz; adresler maskelenir.
"""

import hashlib
import hmac
import json
import logging
import os
import queue
import re
import secrets
import sqlite3
import threading
import time
import urllib.error
import urllib.request
import uuid

SURUM = "1.0.0"
VARSAYILAN_AYAR = "/etc/mertixtan/resend.conf"

VARSAYILANLAR = {
    "RESEND_API_KEY": "",
    "RESEND_API_URL": "https://api.resend.com/emails",
    "MAIL_FROM": "MertixtanStudios <noreply@mertixtanstudios.com>",
    "REPLY_TO": "",
    "SITE_URL": "https://mertixtanstudios.com",
    "KOD_DB": "/var/lib/mertixtan-posta/kodlar.db",
    # Doluysa SADECE bu adreslere mail gider (virgülle). Canlı denemede kendi adresini yaz.
    "TEST_ALICI": "",
    "KOD_GECERLILIK_DK": "10",
    "KOD_MAX_DENEME": "5",
    "ADRES_BEKLEME_SN": "60",      # aynı adrese iki kod arasında en az bu kadar
    "ADRES_15DK_SINIR": "3",
    "ADRES_GUN_SINIR": "8",
    "IP_SAAT_SINIR": "10",
    "GENEL_SAAT_SINIR": "60",
    "GENEL_GUN_SINIR": "90",       # Resend ücretsiz planı günde 100 mail
    "ZAMAN_ASIMI_SN": "15",
}

AMACLAR = ("kayit", "sifre", "giris")
GENEL_CEVAP = {
    "tamam": True,
    "mesaj": "Bu adres için uygunsa birkaç dakika içinde bir kod gelecek. "
             "Gelen kutunu ve gereksiz klasörünü kontrol et.",
}
EPOSTA_RE = re.compile(r"^[^@\s<>\"',;]{1,64}@[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,63}$")

gunluk = logging.getLogger("eposta_kod")


def ayarlari_oku(yol=None):
    ayar = dict(VARSAYILANLAR)
    yol = yol or os.environ.get("MERTIXTAN_RESEND_AYAR", VARSAYILAN_AYAR)
    if os.path.exists(yol):
        with open(yol, encoding="utf-8") as f:
            for satir in f:
                satir = satir.strip()
                if not satir or satir.startswith("#") or "=" not in satir:
                    continue
                k, v = satir.split("=", 1)
                v = v.strip()
                if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
                    v = v[1:-1]
                ayar[k.strip()] = v
    return ayar


def eposta_duzelt(eposta):
    e = (eposta or "").strip().lower()
    if len(e) > 254 or not EPOSTA_RE.match(e):
        return None
    return e


def maskele(eposta):
    try:
        ad, alan = eposta.split("@", 1)
        return (ad[:1] + "***@" + alan) if ad else "***@" + alan
    except Exception:
        return "***"


def _html_kac(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;").replace("'", "&#39;"))


# ---------------------------------------------------------------------------
# Mail şablonları (16 Kasım'a kadar gönderilenlerle aynı görünüm)
# ---------------------------------------------------------------------------

METINLER = {
    "kayit": {
        "konu": "{kod} — E-posta doğrulama kodun | MertixtanStudios",
        "baslik": "Hoş geldin{ad_virgul}",
        "giris": "Hesabını oluşturmayı tamamlamak için aşağıdaki kodu gir.",
        "alt": "Bu isteği sen yapmadıysan bu e-postayı yok sayabilirsin, hesap açılmaz.",
    },
    "sifre": {
        "konu": "{kod} — Şifre sıfırlama kodun | MertixtanStudios",
        "baslik": "Şifreni yenile{ad_virgul}",
        "giris": "Şifre sıfırlama isteğin alındı. Yeni şifre belirlemek için aşağıdaki kodu gir.",
        "alt": "Bu isteği sen yapmadıysan hesabın güvende, bu e-postayı yok sayabilirsin.",
    },
    "giris": {
        "konu": "{kod} — Giriş doğrulama kodun | MertixtanStudios",
        "baslik": "Giriş doğrulaması{ad_virgul}",
        "giris": "Hesabına giriş yapılmak isteniyor. Devam etmek için aşağıdaki kodu gir.",
        "alt": "Bu girişi sen yapmadıysan kodu kimseyle paylaşma ve şifreni değiştir.",
    },
}


def _kabuk(site, baslik, govde_html, alt):
    site = _html_kac(site)
    return f"""<!DOCTYPE html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#0a0612">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#0a0612;padding:34px 14px"><tr><td align="center">
<table role="presentation" width="560" cellpadding="0" cellspacing="0" style="max-width:560px;width:100%;background:#14101f;border:1px solid #2d2450;border-radius:20px;overflow:hidden;font-family:'Segoe UI',Arial,sans-serif">
<tr><td style="height:4px;line-height:4px;background:linear-gradient(90deg,#a855f7,#6366f1,#3b82f6,#ec4899);font-size:0">&nbsp;</td></tr>
<tr><td align="center" style="padding:34px 40px 6px"><img src="{site}/icons/icon-192.png" width="66" height="66" alt="MertixtanStudios" style="display:block;border-radius:18px"></td></tr>
<tr><td align="center" style="padding:10px 40px 0"><div style="font-size:20px;font-weight:700;color:#ffffff;letter-spacing:.3px">Mertixtan<span style="color:#c084fc">Studios</span></div></td></tr>
<tr><td style="padding:30px 44px 8px"><h1 style="margin:0;font-size:24px;font-weight:700;color:#ffffff">{_html_kac(baslik)}</h1>{govde_html}</td></tr>
<tr><td style="padding:22px 40px 30px"><div style="border-top:1px solid #241d3d;padding-top:18px;font-size:12px;line-height:1.6;color:#6f6890">{_html_kac(alt)}</div></td></tr>
<tr><td style="background:#0d0a16;border-top:1px solid #241d3d;padding:20px 40px;font-size:12px;color:#6f6890">© MertixtanStudios · <a href="{site}" style="color:#a78bfa;text-decoration:none">mertixtanstudios.com</a></td></tr>
</table>
<div style="font-size:11px;color:#554e75;margin-top:16px">Bu otomatik bir e-postadır, yanıtlama.</div>
</td></tr></table></body></html>"""


def kod_maili(kod, amac, ad=None, dakika=10, site="https://mertixtanstudios.com"):
    m = METINLER[amac]
    ad_virgul = f", {ad}" if ad else ""
    baslik = m["baslik"].format(ad_virgul=ad_virgul)
    govde = (f'<p style="margin:14px 0 0;font-size:14px;line-height:1.65;color:#b6b0cf">{_html_kac(m["giris"])}</p>'
             f'</td></tr><tr><td align="center" style="padding:26px 40px 8px">'
             f'<div style="display:inline-block;background:#0d0a16;border:1px solid #a855f7;border-radius:16px;padding:20px 40px;'
             f'font-size:36px;font-weight:700;letter-spacing:11px;color:#e9d5ff">{_html_kac(kod)}</div>'
             f'<p style="margin:14px 0 0;font-size:12.5px;color:#8b85a8">Bu kod <strong style="color:#c9c2e6">{dakika} dakika</strong> geçerlidir. Kimseyle paylaşma.</p>')
    metin = (f"{baslik}\n\n{m['giris']}\n\nKodun: {kod}\n{dakika} dakika geçerlidir. Kimseyle paylaşma.\n\n"
             f"{m['alt']}\n\nMertixtanStudios")
    return {"subject": m["konu"].format(kod=kod), "html": _kabuk(site, baslik, govde, m["alt"]), "text": metin}


def zaten_var_maili(site="https://mertixtanstudios.com"):
    """Kayıt kodu istenen adreste zaten hesap varsa: kod yerine bu bilgi gider (sadece adresin sahibi görür)."""
    baslik = "Bu adresle zaten bir hesabın var"
    giris = ("Bu e-posta adresiyle yeni bir hesap açılmak istendi, ama zaten bir hesabın var. "
             "Giriş yapabilirsin. Şifreni hatırlamıyorsan giriş ekranındaki \"Şifremi unuttum\" ile yenileyebilirsin.")
    alt = "Bu isteği sen yapmadıysan bir şey yapmana gerek yok, hesabın değişmedi."
    govde = f'<p style="margin:14px 0 0;font-size:14px;line-height:1.65;color:#b6b0cf">{_html_kac(giris)}</p>'
    return {"subject": "Bu adresle zaten bir hesabın var | MertixtanStudios",
            "html": _kabuk(site, baslik, govde, alt),
            "text": f"{baslik}\n\n{giris}\n\n{alt}\n\nMertixtanStudios"}


# ---------------------------------------------------------------------------
# Resend'e gönderim
# ---------------------------------------------------------------------------

class GonderimHatasi(Exception):
    pass


def resend_gonder(ayar, kime, mail, idem=None):
    """Tek bir maili Resend API ile gönderir. Başarılıysa Resend kimliğini döndürür."""
    anahtar = ayar.get("RESEND_API_KEY", "")
    if not anahtar.startswith("re_"):
        raise GonderimHatasi("RESEND_API_KEY ayarlı değil")
    govde = {"from": ayar["MAIL_FROM"], "to": [kime], "subject": mail["subject"],
             "html": mail["html"], "text": mail["text"]}
    if ayar.get("REPLY_TO"):
        govde["reply_to"] = ayar["REPLY_TO"]
    istek = urllib.request.Request(
        ayar["RESEND_API_URL"], data=json.dumps(govde).encode("utf-8"), method="POST",
        headers={"Authorization": "Bearer " + anahtar, "Content-Type": "application/json",
                 "User-Agent": "mertixtan-hesap/" + SURUM,
                 "Idempotency-Key": idem or str(uuid.uuid4())})
    try:
        with urllib.request.urlopen(istek, timeout=float(ayar["ZAMAN_ASIMI_SN"])) as c:
            veri = json.loads(c.read().decode("utf-8") or "{}")
            return veri.get("id", "")
    except urllib.error.HTTPError as e:
        try:
            ayrinti = json.loads(e.read().decode("utf-8")).get("message", "")
        except Exception:
            ayrinti = ""
        hata = GonderimHatasi(f"Resend {e.code}: {ayrinti}"[:300])
        hata.kod = e.code
        raise hata
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        hata = GonderimHatasi(f"Resend'e ulaşılamadı: {e}"[:300])
        hata.kod = 0
        raise hata


# ---------------------------------------------------------------------------
# Kod servisi
# ---------------------------------------------------------------------------

class KodServisi:
    def __init__(self, ayar_yolu=None, ayar=None, gonderici=None, arka_plan=True):
        self.ayar = ayar if ayar is not None else ayarlari_oku(ayar_yolu)
        self._gonder = gonderici or resend_gonder
        self._kilit = threading.Lock()
        self._db = self._db_ac(self.ayar["KOD_DB"])
        self._sir = self._sir_al()
        self._ip_kayit = {}
        self._kuyruk = queue.Queue(maxsize=500)
        self.arka_plan = arka_plan
        if arka_plan:
            threading.Thread(target=self._isci, name="eposta-kod", daemon=True).start()

    # --- veritabanı -------------------------------------------------------
    def _db_ac(self, yol):
        if yol != ":memory:":
            os.makedirs(os.path.dirname(yol) or ".", exist_ok=True)
        db = sqlite3.connect(yol, check_same_thread=False, timeout=10)
        db.execute("PRAGMA journal_mode=WAL") if yol != ":memory:" else None
        db.executescript("""
            CREATE TABLE IF NOT EXISTS ayar (ad TEXT PRIMARY KEY, deger TEXT);
            CREATE TABLE IF NOT EXISTS kodlar (
                eposta TEXT, amac TEXT, ozet TEXT, bitis REAL, deneme INTEGER DEFAULT 0,
                PRIMARY KEY (eposta, amac));
            CREATE TABLE IF NOT EXISTS gonderimler (eposta TEXT, zaman REAL);
            CREATE INDEX IF NOT EXISTS gonderim_e ON gonderimler (eposta, zaman);
            CREATE INDEX IF NOT EXISTS gonderim_z ON gonderimler (zaman);
        """)
        db.commit()
        return db

    def _sir_al(self):
        with self._kilit:
            r = self._db.execute("SELECT deger FROM ayar WHERE ad='sir'").fetchone()
            if r:
                return bytes.fromhex(r[0])
            sir = secrets.token_bytes(32)
            self._db.execute("INSERT INTO ayar VALUES ('sir', ?)", (sir.hex(),))
            self._db.commit()
            return sir

    def _ozet(self, eposta, amac, kod):
        return hmac.new(self._sir, f"{amac}|{eposta}|{kod}".encode(), hashlib.sha256).hexdigest()

    # --- sınırlar ---------------------------------------------------------
    def _sinir_asildi_mi(self, eposta, ip, simdi):
        a = self.ayar
        db = self._db
        db.execute("DELETE FROM gonderimler WHERE zaman < ?", (simdi - 86400,))
        son = db.execute("SELECT MAX(zaman) FROM gonderimler WHERE eposta=?", (eposta,)).fetchone()[0]
        if son and simdi - son < float(a["ADRES_BEKLEME_SN"]):
            return "adres_bekleme"
        if db.execute("SELECT COUNT(*) FROM gonderimler WHERE eposta=? AND zaman>?",
                      (eposta, simdi - 900)).fetchone()[0] >= int(a["ADRES_15DK_SINIR"]):
            return "adres_15dk"
        if db.execute("SELECT COUNT(*) FROM gonderimler WHERE eposta=?",
                      (eposta,)).fetchone()[0] >= int(a["ADRES_GUN_SINIR"]):
            return "adres_gun"
        if db.execute("SELECT COUNT(*) FROM gonderimler WHERE zaman>?",
                      (simdi - 3600,)).fetchone()[0] >= int(a["GENEL_SAAT_SINIR"]):
            return "genel_saat"
        if db.execute("SELECT COUNT(*) FROM gonderimler").fetchone()[0] >= int(a["GENEL_GUN_SINIR"]):
            return "genel_gun"
        if ip:
            liste = [t for t in self._ip_kayit.get(ip, []) if simdi - t < 3600]
            self._ip_kayit[ip] = liste
            if len(liste) >= int(a["IP_SAAT_SINIR"]):
                return "ip_saat"
            if len(self._ip_kayit) > 5000:   # bellek şişmesin
                for k in list(self._ip_kayit)[:1000]:
                    self._ip_kayit.pop(k, None)
        return None

    # --- dışa açık işlevler -------------------------------------------------
    def kod_iste(self, eposta, amac, ip=None, hesap_var=False, ad=None):
        """
        amac = "kayit": hesap_var False ise kod gider; True ise "zaten hesabın var" bilgisi gider.
        amac = "sifre" ya da "giris": sadece hesap_var True ise kod gider.
        Dönüş her zaman GENEL_CEVAP (ya da geçersiz adres için tamam=False).
        """
        if amac not in AMACLAR:
            raise ValueError("bilinmeyen amac")
        e = eposta_duzelt(eposta)
        if not e:
            return {"tamam": False, "hata": "Geçerli bir e-posta adresi yaz."}
        simdi = time.time()
        with self._kilit:
            neden = self._sinir_asildi_mi(e, ip, simdi)
            if neden:
                gunluk.warning("kod istegi sinirda: %s %s (%s)", maskele(e), amac, neden)
                return dict(GENEL_CEVAP)
            # Sınır sayacı her uygun istekte artar (hesap olsun olmasın), böylece sayaçtan da bilgi sızmaz.
            self._db.execute("INSERT INTO gonderimler VALUES (?, ?)", (e, simdi))
            if ip:
                self._ip_kayit.setdefault(ip, []).append(simdi)
            mail = None
            if amac == "kayit" and hesap_var:
                mail = zaten_var_maili(self.ayar["SITE_URL"])
            elif (amac == "kayit") or hesap_var:
                kod = f"{secrets.randbelow(1000000):06d}"
                dakika = int(self.ayar["KOD_GECERLILIK_DK"])
                self._db.execute("INSERT OR REPLACE INTO kodlar VALUES (?, ?, ?, ?, 0)",
                                 (e, amac, self._ozet(e, amac, kod), simdi + dakika * 60))
                mail = kod_maili(kod, amac, ad, dakika, self.ayar["SITE_URL"])
            self._db.commit()
        if mail:
            self._kuyruga_al(e, amac, mail)
        return dict(GENEL_CEVAP)

    def kod_dogrula(self, eposta, amac, kod):
        """Kod doğruysa True döner ve kodu siler (bir kez kullanılır)."""
        e = eposta_duzelt(eposta)
        kod = re.sub(r"\D", "", str(kod or ""))
        if not e or len(kod) != 6 or amac not in AMACLAR:
            return False
        with self._kilit:
            r = self._db.execute("SELECT ozet, bitis, deneme FROM kodlar WHERE eposta=? AND amac=?",
                                 (e, amac)).fetchone()
            if not r:
                return False
            ozet, bitis, deneme = r
            if time.time() > bitis or deneme >= int(self.ayar["KOD_MAX_DENEME"]):
                self._db.execute("DELETE FROM kodlar WHERE eposta=? AND amac=?", (e, amac))
                self._db.commit()
                return False
            if hmac.compare_digest(ozet, self._ozet(e, amac, kod)):
                self._db.execute("DELETE FROM kodlar WHERE eposta=? AND amac=?", (e, amac))
                self._db.commit()
                return True
            self._db.execute("UPDATE kodlar SET deneme=deneme+1 WHERE eposta=? AND amac=?", (e, amac))
            self._db.commit()
            return False

    def temizle(self):
        with self._kilit:
            simdi = time.time()
            self._db.execute("DELETE FROM kodlar WHERE bitis < ?", (simdi,))
            self._db.execute("DELETE FROM gonderimler WHERE zaman < ?", (simdi - 86400,))
            self._db.commit()

    # --- arka plan gönderimi ----------------------------------------------
    def _izinli_alici(self, e):
        test = [x.strip().lower() for x in self.ayar.get("TEST_ALICI", "").split(",") if x.strip()]
        return not test or e in test

    def _kuyruga_al(self, e, amac, mail):
        if not self._izinli_alici(e):
            gunluk.info("test modu: %s icin %s maili gonderilmedi", maskele(e), amac)
            return
        is_ = (e, amac, mail, str(uuid.uuid4()))
        if not self.arka_plan:
            self._tek_gonder(*is_)
            return
        try:
            self._kuyruk.put_nowait(is_)
        except queue.Full:
            gunluk.error("posta kuyrugu dolu, %s icin mail atlandi", maskele(e))

    def _tek_gonder(self, e, amac, mail, idem):
        bekle = (0, 2, 6, 15)
        for i, sn in enumerate(bekle):
            if sn:
                time.sleep(sn)
            try:
                kimlik = self._gonder(self.ayar, e, mail, idem)
                gunluk.info("mail gitti: %s %s resend=%s", maskele(e), amac, kimlik)
                return True
            except GonderimHatasi as h:
                kod = getattr(h, "kod", 0)
                tekrar = kod in (0, 429) or kod >= 500
                gunluk.error("mail gitmedi (%d/%d): %s %s: %s", i + 1, len(bekle), maskele(e), amac, h)
                if not tekrar:
                    return False
            except Exception as h:  # beklenmeyen hata servisi durdurmasın
                gunluk.exception("mail gonderiminde beklenmeyen hata: %s", type(h).__name__)
                return False
        return False

    def _isci(self):
        while True:
            is_ = self._kuyruk.get()
            try:
                self._tek_gonder(*is_)
            finally:
                self._kuyruk.task_done()
