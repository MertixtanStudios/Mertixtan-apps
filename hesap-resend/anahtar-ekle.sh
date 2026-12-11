#!/bin/bash
# Resend API anahtarını SUNUCUDA sen girersin: ekranda görünmez, sohbete ya da kimseye yazılmaz.
# Önce SADECE senin verdiğin adrese bir deneme maili gönderir.
# Deneme başarısızsa mevcut ayara HİÇ dokunmaz.
#
#   bash /opt/mertixtan/posta/anahtar-ekle.sh        (root olarak)
set -euo pipefail
DIZIN="$(cd "$(dirname "$0")" && pwd)"
AYAR=/etc/mertixtan/resend.conf
KULLANICI=mertixtan

[ "$(id -u)" = 0 ] || { echo "Root olarak çalıştır."; exit 1; }
id "$KULLANICI" >/dev/null 2>&1 || { echo "$KULLANICI kullanıcısı yok. Hiçbir şey değiştirilmedi."; exit 1; }

KEY=""
ESKI=/srv/mertixtan/mertixtan.env
if [ -r "$ESKI" ] && grep -q '^SMTP_PASS=re_' "$ESKI"; then
  read -r -p "Eski kurulumda bir Resend anahtarı buldum. Onu kullanayım mı? [E/h]: " C
  case "${C:-E}" in [Ee]*) KEY="$(grep '^SMTP_PASS=' "$ESKI" | tail -1 | cut -d= -f2-)";; esac
fi
if [ -z "$KEY" ]; then
  read -r -s -p "Resend API anahtarı (re_ ile başlar, yazarken görünmez): " KEY; echo
fi
KEY="${KEY//[[:space:]]/}"
case "$KEY" in re_*) ;; *) echo "Anahtar re_ ile başlamıyor. Hiçbir şey değiştirilmedi."; exit 1;; esac

read -r -p "Deneme maili hangi adresine gitsin (kendi adresin): " KIME
KIME="${KIME//[[:space:]]/}"
[ -n "$KIME" ] || { echo "Adres boş. Hiçbir şey değiştirilmedi."; exit 1; }

install -d -m 755 /etc/mertixtan
install -d -m 700 -o "$KULLANICI" -g "$KULLANICI" /var/lib/mertixtan-posta

umask 077
GECICI="$(mktemp /etc/mertixtan/.resend.conf.XXXXXX)"
trap 'rm -f "$GECICI"' EXIT
if [ -f "$AYAR" ]; then
  grep -v '^RESEND_API_KEY=' "$AYAR" > "$GECICI" || true
else
  {
    echo "# $(date -u +%F) anahtar-ekle.sh ile oluşturuldu"
    echo "MAIL_FROM=MertixtanStudios <noreply@mertixtanstudios.com>"
    echo "SITE_URL=https://mertixtanstudios.com"
    echo "KOD_DB=/var/lib/mertixtan-posta/kodlar.db"
    echo "# Doluysa SADECE bu adreslere mail gider. Canlı denemeyi bitirince boşalt."
    echo "TEST_ALICI=$KIME"
  } > "$GECICI"
fi
printf 'RESEND_API_KEY=%s\n' "$KEY" >> "$GECICI"
chown "root:$KULLANICI" "$GECICI"; chmod 640 "$GECICI"

echo "Deneme maili gönderiliyor..."
if ! runuser -u "$KULLANICI" -- python3 "$DIZIN/resend_dene.py" --ayar "$GECICI" --kime "$KIME"; then
  echo "Deneme başarısız. Mevcut ayar değiştirilmedi."
  exit 1
fi

[ -f "$AYAR" ] && cp -p "$AYAR" "/root/resend.conf.yedek-$(date +%Y%m%d-%H%M%S)"
mv "$GECICI" "$AYAR"
trap - EXIT
echo "TAMAM: $AYAR yazıldı (root:$KULLANICI, 640). Gelen kutunda [DENEME] mailini gör."
