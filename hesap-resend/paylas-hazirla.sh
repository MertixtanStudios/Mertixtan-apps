#!/bin/bash
# hesap.py'yi Resend'e bağlamak için gereken dosyaların paylaşılabilir kopyasını hazırlar.
# Hiçbir şeyi DEĞİŞTİRMEZ: sadece okur ve /root/paylas/paylas.zip dosyasını yazar.
# hesap.py içindeki anahtar, şifre ve uzun gizli değerler *** ile maskelenir.
#   bash /root/hesap-resend/paylas-hazirla.sh
set -euo pipefail
HESAP=/opt/mertixtan/hesap/hesap.py
CIKTI=/root/paylas
[ -r "$HESAP" ] || { echo "$HESAP okunamadı."; exit 1; }
rm -rf "$CIKTI"; install -d -m 700 "$CIKTI"

sed -E \
  -e 's/(re_|GOCSPX-|sk-|ghp_|github_pat_|AIza|xox[abp]-)[A-Za-z0-9_-]{6,}/\1***/g' \
  -e 's/[A-Za-z0-9+\/=_-]{40,}/***/g' \
  -e 's/^([[:space:]]*[A-Za-z0-9_]*(SIFRE|PASS|KEY|SECRET|TOKEN|ANAHTAR|GIZLI|PEPPER)[A-Za-z0-9_]*[[:space:]]*=[[:space:]]*)[bBrRuU]{0,2}["\x27].*/\1"***"/I' \
  "$HESAP" > "$CIKTI/hesap-maskeli.py"

cp /var/www/mertixtan/index.html "$CIKTI/index.html"           # zaten herkese açık sayfa
for f in mx.js; do [ -f "/var/www/mertixtan/$f" ] && cp "/var/www/mertixtan/$f" "$CIKTI/"; done
{
  echo "## servisler"; systemctl list-units --type=service --all --no-pager | grep -i -E "mertixtan|hesap" || true
  echo "## hesap servis dosyasi"; for s in $(systemctl list-units --type=service --all --no-legend --plain | awk '{print $1}' | grep -i -E "mertixtan|hesap"); do systemctl cat "$s" --no-pager 2>/dev/null | grep -v -i -E "^Environment=.*(KEY|SECRET|TOKEN|PASS|SIFRE)"; done
  echo "## python"; python3 --version
  echo "## nginx hesap kurallari"; grep -n -A4 "api/hesap" /etc/nginx/snippets/mertixtan_yollar.conf 2>/dev/null || true
} > "$CIKTI/sunucu-bilgi.txt" 2>&1

cd "$CIKTI" && python3 -m zipfile -c paylas.zip hesap-maskeli.py index.html sunucu-bilgi.txt $( [ -f mx.js ] && echo mx.js )
chmod 600 "$CIKTI"/*
echo
echo "Hazır: $CIKTI/paylas.zip"
echo "Göndermeden önce şu satırlara bir bak. Gerçek bir anahtar ya da şifre değeri görürsen dosyayı gönderme,"
echo "bana sadece satır numarasını yaz (değerin kendisini yazma):"
grep -n -i -E "(re_|key|secret|token|sifre|pass)[^\n]{0,40}=" "$CIKTI/hesap-maskeli.py" | grep -v '\*\*\*' | head -20 || true
