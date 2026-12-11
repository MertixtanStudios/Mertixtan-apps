#!/bin/bash
# Mertixtan MCP sunucusu kurulum betigi.
#
#   bash kur.sh            kurar ya da gunceller (yedek alir, nginx'i dener, sorun olursa geri alir)
#   bash kur.sh durum      calisiyor mu, adres disaridan aciliyor mu
#   bash kur.sh kapat      MCP'yi durdurur (Claude hicbir sey yapamaz), dosyalar kalir
#   bash kur.sh ac         tekrar baslatir
#   bash kur.sh tani       sorun bulmak icin bilgi dokumu (sifre/jeton yazdirmaz)
#   bash kur.sh kaldir     nginx satirini ve servisi kaldirir; yedekler ve ayarlar kalir
#
# Son satir her zaman SONUC=TAMAM ya da SONUC=HATA olur.
set -uo pipefail

KAYNAK="$(cd "$(dirname "$0")" && pwd)"
UYG=/opt/mertixtan-mcp
ETC=/etc/mertixtan-mcp
AYAR=$ETC/ayarlar.conf
SERVIS=mertixtan-mcp
SNIPPET=/etc/nginx/snippets/mertixtan-mcp.conf
INCLUDE="include $SNIPPET;"
KURYEDEK=/var/backups/mertixtan-mcp-kurulum
PORT=8765
ADRES=https://mertixtanstudios.com

bitir() { echo; echo "SONUC=$1"; exit "$2"; }
hata() { echo; echo "HATA: $*"; bitir HATA 1; }
adim() { echo; echo "== $* =="; }

[ "$(id -u)" = 0 ] || hata "root olarak calistir (basina sudo koy)"

ayar_oku() { grep -m1 "^MCP_$1=" "$AYAR" 2>/dev/null | cut -d= -f2- | tr -d '"'"'" ; }

nginx_dosyasi_bul() {
  # mertixtanstudios.com'u sunan server blogunu iceren dosyayi bulur (443 tercih edilir)
  local f
  for f in $(grep -lsE "server_name[^;]*mertixtanstudios\.com" /etc/nginx/sites-enabled/* /etc/nginx/conf.d/*.conf 2>/dev/null); do
    readlink -f "$f"
  done | sort -u | head -5
}

include_ekle() {
  # $1 = nginx dosyasi. include satirini uygun server bloguna ekler. Cikti: EKLENDI / ZATEN_VAR / BULUNAMADI
  python3 -I - "$1" "$INCLUDE" <<'PY'
import re, sys
yol, satir = sys.argv[1], sys.argv[2]
metin = open(yol, encoding="utf-8").read()
if satir in metin:
    print("ZATEN_VAR"); sys.exit(0)
# server bloklarini bul
bloklar, i = [], 0
for m in re.finditer(r"(?m)^[ \t]*server\s*\{", metin):
    bas = m.end(); derinlik = 1; j = bas
    while j < len(metin) and derinlik:
        if metin[j] == "{": derinlik += 1
        elif metin[j] == "}": derinlik -= 1
        j += 1
    bloklar.append((m.start(), bas, j))
def puan(b):
    govde = metin[b[1]:b[2]]
    if not re.search(r"server_name[^;]*\bmertixtanstudios\.com", govde): return -1
    p = 0
    if re.search(r"listen[^;]*443", govde): p += 10
    if re.search(r"return\s+30[18]", govde): p -= 5
    if re.search(r"\b(root|proxy_pass)\b", govde): p += 3
    return p
uygun = sorted((b for b in bloklar if puan(b) >= 0), key=puan, reverse=True)
if not uygun:
    print("BULUNAMADI"); sys.exit(0)
b = uygun[0]
govde = metin[b[1]:b[2]]
m = re.search(r"(?m)^([ \t]*)server_name[^;]*;[^\n]*\n", govde)
if m:
    ek = m.group(1) + satir + "  # Claude MCP\n"
    konum = b[1] + m.end()
else:
    ek = "\n    " + satir + "  # Claude MCP\n"
    konum = b[1]
yeni = metin[:konum] + ek + metin[konum:]
open(yol, "w", encoding="utf-8").write(yeni)
print("EKLENDI")
PY
}

include_sil() {
  local f
  for f in $(grep -lsF "$INCLUDE" /etc/nginx/sites-enabled/* /etc/nginx/conf.d/*.conf 2>/dev/null); do
    f="$(readlink -f "$f")"
    sed -i "\|$SNIPPET|d" "$f"
    echo "nginx satiri silindi: $f"
  done
}

disari_kontrol() {
  local url
  url="$(ayar_oku SITE_URL)"; url="${url:-$ADRES}"
  echo "Disaridan kontrol: $url"
  local m
  m="$(curl -s --max-time 15 "$url/.well-known/oauth-protected-resource" || true)"
  if echo "$m" | grep -q '"resource"'; then echo "  giris bilgisi adresi: TAMAM"; else echo "  giris bilgisi adresi: YANIT YOK ($m)" | head -c 300; echo; return 1; fi
  local kod
  kod="$(curl -s -o /dev/null -w '%{http_code}' --max-time 15 -X POST -H 'Content-Type: application/json' -d '{}' "$url/mcp" || true)"
  if [ "$kod" = 401 ]; then echo "  /mcp adresi: TAMAM (giris istiyor, olmasi gereken bu)"; else echo "  /mcp adresi: beklenmeyen yanit $kod"; return 1; fi
}

kur() {
  local T; T="$(date +%Y%m%d-%H%M%S)"
  adim "1/8 On kontroller"
  for k in python3 nginx systemctl curl tar; do command -v $k >/dev/null || hata "$k bulunamadi"; done
  python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else 1)' || hata "Python 3.12 ya da ustu gerekli"
  for f in mertixtan_mcp.py mertixtan-mcp.service nginx-mcp.conf ayarlar.conf.ornek; do
    [ -f "$KAYNAK/$f" ] || hata "pakette $f yok"
  done
  python3 -I -m py_compile "$KAYNAK/mertixtan_mcp.py" || hata "mertixtan_mcp.py bozuk"
  if ss -ltn "sport = :$PORT" 2>/dev/null | grep -q LISTEN && ! systemctl is-active -q $SERVIS; then
    hata "$PORT portu baska bir program tarafindan kullaniliyor"
  fi
  echo "tamam"

  adim "2/8 Yedek (nginx ayarlari ve varsa eski MCP kurulumu)"
  mkdir -p "$KURYEDEK/$T" && chmod 700 "$KURYEDEK"
  tar czf "$KURYEDEK/$T/nginx.tgz" -C /etc nginx || hata "nginx yedegi alinamadi"
  [ -d "$UYG" ] && tar czf "$KURYEDEK/$T/mcp-uygulama.tgz" -C /opt mertixtan-mcp
  [ -d "$ETC" ] && tar czf "$KURYEDEK/$T/mcp-ayar.tgz" -C /etc mertixtan-mcp
  ( cd "$KURYEDEK/$T" && sha256sum ./*.tgz > SHA256SUMS )
  mkdir -p "$KURYEDEK-kopya" && cp -a "$KURYEDEK/$T" "$KURYEDEK-kopya/" && chmod 700 "$KURYEDEK-kopya"
  ( cd "$KURYEDEK-kopya/$T" && sha256sum -c --quiet SHA256SUMS ) || hata "yedek kopyasi dogrulanamadi"
  echo "yedek: $KURYEDEK/$T (kopyasi: $KURYEDEK-kopya/$T)"

  adim "3/8 Dosyalar"
  install -d -m 755 "$UYG"
  install -m 644 "$KAYNAK/mertixtan_mcp.py" "$UYG/mertixtan_mcp.py"
  for f in kur.sh KURULUM.md ayarlar.conf.ornek nginx-mcp.conf mertixtan-mcp.service; do
    [ -f "$KAYNAK/$f" ] && install -m 644 "$KAYNAK/$f" "$UYG/$f"
  done
  install -d -m 700 "$ETC"
  if [ ! -f "$AYAR" ]; then
    install -m 600 "$KAYNAK/ayarlar.conf.ornek" "$AYAR"
    echo "ayar dosyasi olusturuldu: $AYAR"
  else
    echo "mevcut ayar dosyasi korundu: $AYAR"
  fi
  SITE_DIR="$(ayar_oku SITE_DIR)"; SITE_DIR="${SITE_DIR:-/var/www/mertixtan}"
  [ -d "$SITE_DIR" ] || hata "site klasoru yok: $SITE_DIR (ayar dosyasinda MCP_SITE_DIR'i duzelt)"
  install -d -m 700 /var/lib/mertixtan-mcp /var/backups/mertixtan /var/backups/mertixtan-kopya
  install -d -m 755 /var/lib/nexora-mcp
  id nexora >/dev/null 2>&1 && chown nexora:nexora /var/lib/nexora-mcp
  sed "s|/var/www/mertixtan |$SITE_DIR |" "$KAYNAK/mertixtan-mcp.service" > /etc/systemd/system/$SERVIS.service

  adim "4/8 GitHub okuma jetonu"
  if [ -n "${GT:-}" ]; then
    umask 077; printf '%s\n' "$GT" > "$ETC/github.token"; chmod 600 "$ETC/github.token"; umask 022
    echo "jeton kaydedildi: $ETC/github.token"
  elif [ -f "$ETC/github.token" ]; then
    echo "mevcut jeton korundu"
  else
    echo "NEXORA kodu ozel depoda (gizli-kaynak). Claude'un onu cekebilmesi icin salt okunur bir GitHub jetonu gerekir."
    echo "Simdi yapistirabilirsin; yoksa Enter'a bas, sonra da eklenebilir (Resend gibi acik depodaki isler jetonsuz calisir)."
    GT=""; read -rsp "GitHub jetonu (bos = gec): " GT </dev/tty || true; echo
    if [ -n "$GT" ]; then
      umask 077; printf '%s\n' "$GT" > "$ETC/github.token"; chmod 600 "$ETC/github.token"; umask 022
      echo "jeton kaydedildi"
    else
      echo "jeton eklenmedi"
    fi
  fi
  unset GT

  adim "5/8 Baglanti sifresi"
  if [ -f "$ETC/sifre.hash" ]; then
    echo "mevcut sifre korundu (degistirmek icin: python3 $UYG/mertixtan_mcp.py sifre-belirle)"
  else
    echo "Claude'u baglarken tarayicida bu sifre sorulacak. En az 12 karakter, baska yerde kullanmadigin bir sifre sec."
    python3 -I "$UYG/mertixtan_mcp.py" sifre-belirle --ayarlar "$AYAR" </dev/tty || hata "sifre belirlenemedi"
  fi

  adim "6/8 Servis"
  python3 -I "$UYG/mertixtan_mcp.py" denetle --ayarlar "$AYAR" || hata "ayarlarda sorun var (yukarida yaziyor)"
  systemctl daemon-reload
  systemctl enable $SERVIS >/dev/null 2>&1
  systemctl restart $SERVIS
  local i ok=0
  for i in $(seq 1 15); do
    if curl -s --max-time 2 "http://127.0.0.1:$PORT/mcp-saglik" | grep -q calisiyor; then ok=1; break; fi
    sleep 1
  done
  [ $ok = 1 ] || { journalctl -u $SERVIS -n 20 --no-pager; hata "servis baslamadi (yukaridaki kayitlara bak)"; }
  echo "servis calisiyor"

  adim "7/8 nginx"
  install -d /etc/nginx/snippets
  install -m 644 "$KAYNAK/nginx-mcp.conf" "$SNIPPET"
  local dosyalar f sonuc="BULUNAMADI" secilen=""
  dosyalar="$(nginx_dosyasi_bul)"
  [ -n "$dosyalar" ] || hata "mertixtanstudios.com'u sunan nginx dosyasi bulunamadi; talimattaki elle ekleme adimini uygula"
  for f in $dosyalar; do
    cp -a "$f" "$f.mcp-oncesi-$T"
    sonuc="$(include_ekle "$f")"
    if [ "$sonuc" = EKLENDI ] || [ "$sonuc" = ZATEN_VAR ]; then secilen="$f"; break; fi
    rm -f "$f.mcp-oncesi-$T"
  done
  [ -n "$secilen" ] || hata "uygun server blogu bulunamadi; talimattaki elle ekleme adimini uygula"
  echo "nginx dosyasi: $secilen ($sonuc)"
  if nginx -t 2>/tmp/mcp-nginx-test.txt; then
    systemctl reload nginx
    echo "nginx denendi ve yeniden yuklendi"
    mv "$secilen.mcp-oncesi-$T" "$KURYEDEK/$T/" 2>/dev/null || true
  else
    cat /tmp/mcp-nginx-test.txt
    [ -f "$secilen.mcp-oncesi-$T" ] && mv "$secilen.mcp-oncesi-$T" "$secilen"
    rm -f "$SNIPPET"
    nginx -t >/dev/null 2>&1 && echo "nginx eski haline dondu, site etkilenmedi"
    hata "nginx yeni ayari kabul etmedi; geri alindi"
  fi

  adim "8/8 Disaridan deneme"
  sleep 1
  if disari_kontrol; then
    echo
    echo "KURULUM TAMAM. Simdi Claude'da baglayiciyi ekle:"
    echo "  Ayarlar > Baglayicilar (Connectors) > Ozel baglayici ekle"
    echo "  Ad: Mertixtan Site"
    echo "  Adres: $(ayar_oku SITE_URL)/mcp"
    echo "  Sonra Baglan'a bas, acilan sayfada az once belirledigin sifreyi gir."
    bitir TAMAM 0
  else
    echo
    echo "Servis ve nginx tamam ama adres disaridan acilmadi. Cloudflare kullaniyorsan talimattaki Cloudflare notuna bak."
    echo "Geri almak istersen: bash $UYG/kur.sh kaldir"
    bitir HATA 1
  fi
}

durum() {
  echo "servis: $(systemctl is-active $SERVIS 2>/dev/null)"
  echo "acilista baslar: $(systemctl is-enabled $SERVIS 2>/dev/null)"
  curl -s --max-time 3 "http://127.0.0.1:$PORT/mcp-saglik"; echo
  grep -lsF "$INCLUDE" /etc/nginx/sites-enabled/* /etc/nginx/conf.d/*.conf | sed 's/^/nginx satiri: /'
  disari_kontrol || true
  echo "son kayitlar:"; journalctl -u $SERVIS -n 10 --no-pager 2>/dev/null | tail -10
  bitir TAMAM 0
}

kapat() {
  systemctl disable --now $SERVIS && echo "MCP durduruldu. Claude simdi hicbir araci kullanamaz. Acmak icin: bash $UYG/kur.sh ac"
  bitir TAMAM 0
}

ac() {
  systemctl enable --now $SERVIS && echo "MCP calisiyor."
  bitir TAMAM 0
}

kaldir() {
  local T; T="$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$KURYEDEK/$T" && tar czf "$KURYEDEK/$T/nginx.tgz" -C /etc nginx
  include_sil
  rm -f "$SNIPPET"
  if nginx -t 2>/dev/null; then systemctl reload nginx; echo "nginx yeniden yuklendi"; else
    tar xzf "$KURYEDEK/$T/nginx.tgz" -C /etc; hata "nginx denemesi basarisiz, nginx ayarlari geri kondu"
  fi
  systemctl disable --now $SERVIS 2>/dev/null
  rm -f /etc/systemd/system/$SERVIS.service && systemctl daemon-reload
  echo "MCP kaldirildi. Sitenin yedekleri (/var/backups/mertixtan*) ve ayarlar ($ETC) duruyor."
  echo "Hepsini silmek istersen: rm -rf $UYG $ETC /var/lib/mertixtan-mcp"
  bitir TAMAM 0
}

tani() {
  # Sorun bulmak icin: sifre, jeton ya da anahtar yazdirmaz.
  echo "--- surum ve servis"
  grep -m1 '^SURUM' "$UYG/mertixtan_mcp.py" 2>/dev/null
  systemctl is-active $SERVIS; systemctl is-enabled $SERVIS 2>/dev/null
  systemctl status $SERVIS --no-pager -n 0 2>/dev/null | sed -n '1,6p'
  echo "--- sifre dosyasi: $( [ -f "$ETC/sifre.hash" ] && echo var || echo YOK )"
  echo "--- ayarlar"
  grep -E '^MCP_(SITE_URL|SITE_DIR|LISTEN_PORT)=' "$AYAR" 2>/dev/null
  echo "--- icerden"
  curl -s --max-time 3 "http://127.0.0.1:$PORT/mcp-saglik"; echo
  local url; url="$(ayar_oku SITE_URL)"; url="${url:-$ADRES}"
  echo "--- disaridan ($url)"
  for y in /.well-known/oauth-protected-resource/mcp /.well-known/oauth-authorization-server /mcp-saglik; do
    printf '%s -> ' "$y"; curl -s -o /dev/null -w '%{http_code} %{content_type}\n' --max-time 10 "$url$y"
  done
  printf 'POST /mcp -> '; curl -s -o /dev/null -w '%{http_code}\n' --max-time 10 -X POST -H 'Content-Type: application/json' -d '{}' "$url/mcp"
  printf 'POST /mcp-auth/token -> '; curl -s --max-time 10 -X POST -d 'grant_type=x' "$url/mcp-auth/token" | head -c 120; echo
  curl -sI --max-time 10 "$url/mcp-saglik" | grep -iE '^(server|cf-ray|cf-mitigated):' | tr -d '\r'
  echo "--- nginx"
  nginx -t 2>&1 | tail -1
  grep -lsF "$INCLUDE" /etc/nginx/sites-enabled/* /etc/nginx/conf.d/*.conf | sed 's/^/satir var: /'
  echo "--- son kayitlar"
  journalctl -u $SERVIS -n 25 --no-pager -o cat 2>/dev/null | sed -E 's/(mx_[a-z]_)[A-Za-z0-9_-]+/\1***/g'
  bitir TAMAM 0
}

case "${1:-kur}" in
  kur) kur ;;
  durum) durum ;;
  kapat) kapat ;;
  ac) ac ;;
  kaldir) kaldir ;;
  tani) tani ;;
  *) echo "Kullanim: bash $0 [kur|durum|tani|kapat|ac|kaldir]"; bitir HATA 2 ;;
esac
