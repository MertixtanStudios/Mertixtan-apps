#!/usr/bin/env python3
"""
Resend ayarını sınar. Sunucuda, servisle aynı kullanıcıyla çalıştır:

  sudo -u mertixtan python3 /opt/mertixtan/posta/resend_dene.py --kontrol
  sudo -u mertixtan python3 /opt/mertixtan/posta/resend_dene.py --kime SENIN@ADRESIN

--kontrol hiçbir şey göndermez, sadece ayarı gösterir (anahtar gizli kalır).
--kime verilen TEK adrese bir deneme maili gönderir. Başka kimseye gitmez.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eposta_kod as ek  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--ayar", default=None, help="ayar dosyası (varsayılan /etc/mertixtan/resend.conf)")
    p.add_argument("--kontrol", action="store_true")
    p.add_argument("--kime")
    a = p.parse_args()

    yol = a.ayar or os.environ.get("MERTIXTAN_RESEND_AYAR", ek.VARSAYILAN_AYAR)
    if not os.path.exists(yol):
        print(f"Ayar dosyası yok ya da okunamıyor: {yol}")
        return 2
    ayar = ek.ayarlari_oku(yol)
    anahtar = ayar.get("RESEND_API_KEY", "")
    print(f"Ayar dosyası : {yol}")
    print(f"Anahtar      : {'var (re_ ile başlıyor)' if anahtar.startswith('re_') else 'YOK ya da hatalı'}")
    print(f"Gönderen     : {ayar['MAIL_FROM']}")
    print(f"Test modu    : {('sadece ' + ayar['TEST_ALICI']) if ayar.get('TEST_ALICI') else 'kapalı (herkese gider)'}")
    print(f"Kod deposu   : {ayar['KOD_DB']}")
    if not anahtar.startswith("re_"):
        return 1
    if a.kontrol or not a.kime:
        return 0

    kime = ek.eposta_duzelt(a.kime)
    if not kime:
        print("Geçerli bir adres yaz.")
        return 2
    mail = ek.kod_maili("123456", "kayit", None, 10, ayar["SITE_URL"])
    mail["subject"] = "[DENEME] MertixtanStudios Resend bağlantısı çalışıyor"
    mail["text"] = "Bu bir deneme mailidir. Kod gerçek değildir.\n\n" + mail["text"]
    try:
        kimlik = ek.resend_gonder(ayar, kime, mail)
    except ek.GonderimHatasi as h:
        print(f"GÖNDERİLEMEDİ: {h}")
        return 1
    print(f"GÖNDERİLDİ: {ek.maskele(kime)} (Resend kimliği {kimlik}). Gelen kutunu kontrol et.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
