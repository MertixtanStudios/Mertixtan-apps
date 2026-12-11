#!/bin/bash
# Resend posta modülünü sunucuya güvenle kurar. Soru sormaz, elle ya da MCP'den çalıştırılabilir.
#
#   bash kur.sh kur              # yedek -> yedeğin yedeği -> kopyaya kur -> test -> canlıya al
#   bash kur.sh durum            # ne kurulu, ayar var mı, test modu açık mı (hiçbir şey değiştirmez)
#   bash kur.sh geri-al ZAMAN    # "kur" çıktısındaki YEDEK=ZAMAN ile önceki hale döner
#
# Kural: canlı siteye (/var/www/mertixtan) ve hesap.py'ye dokunmaz. Sadece /opt/mertixtan/posta kurulur.
# Yedekler web klasörünün dışında: /root/yedekler ve /root/yedekler-ikinci.
# API anahtarını bu betik YAZMAZ; onu site sahibi anahtar-ekle.sh ile kendisi girer.
# Son satır her zaman SONUC=TAMAM ya da SONUC=HATA olur.
set -uo pipefail

PAKET="$(cd "$(dirname "$0")" && pwd)"
HEDEF=/opt/mertixtan/posta
YENI=/opt/mertixtan/posta-yeni
AYAR=/etc/mertixtan/resend.conf
VERI=/var/lib/mertixtan-posta
YEDEK_KOK=/root/yedekler
YEDEK_IKI=/root/yedekler-ikinci
KULLANICI=mertixtan
DOSYALAR="eposta_kod.py resend_dene.py anahtar-ekle.sh paylas-hazirla.sh kur.sh resend.conf.ornek KURULUM.md"

bitir() { echo "SONUC=$1"; exit "$2"; }
hata() { echo "HATA: $*"; bitir HATA 1; }

[ "$(id -u)" = 0 ] || hata "root olarak çalıştır"
exec 9>/run/mertixtan-posta-kur.kilit
flock -n 9 || hata "başka bir kurulum sürüyor"

surum() { [ -f "$1/eposta_kod.py" ] && grep -m1 '^SURUM' "$1/eposta_kod.py" | cut -d'"' -f2 || echo "yok"; }

durum() {
  echo "KURULU_SURUM=$(surum "$HEDEF")"
  echo "PAKET_SURUM=$(surum "$PAKET")"
  if [ -f "$AYAR" ]; then
    echo "AYAR=var"
    grep -q '^RESEND_API_KEY=re_' "$AYAR" && echo "ANAHTAR=var" || echo "ANAHTAR=yok"
    T_ALICI="$(grep -m1 '^TEST_ALICI=' "$AYAR" | cut -d= -f2-)"
    [ -n "$T_ALICI" ] && echo "TEST_MODU=acik" || echo "TEST_MODU=kapali"
  else
    echo "AYAR=yok"; echo "ANAHTAR=yok"
  fi
  echo "SON_YEDEK=$(ls -1 "$YEDEK_KOK" 2>/dev/null | grep -- '-posta$' | tail -1)"
  bitir TAMAM 0
}

yedekle() {
  T="$(date +%Y%m%d-%H%M%S)-posta"
  local D="$YEDEK_KOK/$T"
  mkdir -p "$D" "$YEDEK_IKI" || return 1
  tar czf "$D/opt-mertixtan.tgz" -C /opt mertixtan || return 1
  tar czf "$D/site.tgz" -C /var/www mertixtan || return 1
  if [ -d /etc/mertixtan ]; then tar czf "$D/etc-mertixtan.tgz" -C /etc mertixtan || return 1; fi
  ( cd "$D" && sha256sum ./*.tgz > SHA256SUMS ) || return 1
  cp -a "$D" "$YEDEK_IKI/" || return 1
  ( cd "$YEDEK_IKI/$T" && sha256sum -c --quiet SHA256SUMS ) || return 1
  [ -d "$HEDEF" ] && echo "$(surum "$HEDEF")" > "$D/onceki-surum" || echo "yok" > "$D/onceki-surum"
  chmod -R go-rwx "$YEDEK_KOK" "$YEDEK_IKI"
}

kopyaya_kur() {
  rm -rf "$YENI" && mkdir -p "$YENI/test" || return 1
  for f in $DOSYALAR; do
    [ -f "$PAKET/$f" ] || { echo "pakette $f yok"; return 1; }
    cp "$PAKET/$f" "$YENI/" || return 1
  done
  cp "$PAKET/test/"*.py "$YENI/test/" || return 1
  echo "Kopyada testler çalışıyor..."
  local cikti
  cikti="$(cd /tmp && runuser -u "$KULLANICI" -- env PYTHONDONTWRITEBYTECODE=1 \
            python3 -m unittest discover -s "$YENI/test" 2>&1)"
  echo "$cikti" | tail -3
  echo "$cikti" | tail -1 | grep -q '^OK' || return 1
  chown -R "root:$KULLANICI" "$YENI"
  find "$YENI" -type d -exec chmod 750 {} +; find "$YENI" -type f -exec chmod 640 {} +; chmod 750 "$YENI"/*.sh
}

canli_kontrol() {
  runuser -u "$KULLANICI" -- python3 -c "import sys; sys.path.insert(0, '$HEDEF'); import eposta_kod; print('MODUL=' + eposta_kod.SURUM)" || return 1
  if [ -f "$AYAR" ]; then
    runuser -u "$KULLANICI" -- python3 "$HEDEF/resend_dene.py" --kontrol >/dev/null || echo "UYARI: ayar var ama anahtar eksik; anahtar-ekle.sh çalıştırılmalı"
  else
    echo "BILGI: anahtar henüz girilmedi; sıradaki adım: bash $HEDEF/anahtar-ekle.sh"
  fi
}

kur() {
  id "$KULLANICI" >/dev/null 2>&1 || hata "$KULLANICI kullanıcısı yok"
  [ -d /opt/mertixtan ] || hata "/opt/mertixtan yok"
  yedekle || hata "yedek alınamadı ya da doğrulanamadı; hiçbir şey değiştirilmedi"
  kopyaya_kur || { rm -rf "$YENI"; hata "kopyada test başarısız; canlıya alınmadı (YEDEK=$T)"; }

  # Canlıya al
  install -d -m 700 -o "$KULLANICI" -g "$KULLANICI" "$VERI"
  if [ -d "$HEDEF" ]; then mv "$HEDEF" "$YEDEK_KOK/$T/posta-eski" || hata "eski sürüm taşınamadı"; fi
  mv "$YENI" "$HEDEF" || { [ -d "$YEDEK_KOK/$T/posta-eski" ] && mv "$YEDEK_KOK/$T/posta-eski" "$HEDEF"; hata "yeni sürüm yerine konamadı, eskisi geri kondu"; }

  if ! canli_kontrol; then
    rm -rf "$HEDEF"
    [ -d "$YEDEK_KOK/$T/posta-eski" ] && mv "$YEDEK_KOK/$T/posta-eski" "$HEDEF"
    hata "canlıda kontrol başarısız, otomatik geri alındı (YEDEK=$T)"
  fi
  echo "KURULU_SURUM=$(surum "$HEDEF")"
  echo "YEDEK=$T"
  bitir TAMAM 0
}

geri_al() {
  local T="${1:-}"
  [ -n "$T" ] && [ -d "$YEDEK_KOK/$T" ] || hata "yedek bulunamadı: $T"
  ( cd "$YEDEK_KOK/$T" && sha256sum -c --quiet SHA256SUMS ) || hata "yedek bozuk görünüyor, $YEDEK_IKI/$T kullanılabilir"
  rm -rf "$HEDEF" "$YENI"
  if [ -d "$YEDEK_KOK/$T/posta-eski" ]; then
    cp -a "$YEDEK_KOK/$T/posta-eski" "$HEDEF" || hata "eski sürüm geri konamadı"
    echo "GERI_ALINDI=$(surum "$HEDEF")"
  else
    echo "GERI_ALINDI=modul_kaldirildi"
  fi
  # Ayar dosyası (anahtar) ve kod deposu bilerek bırakılır; silmek için: rm -f $AYAR; rm -rf $VERI
  bitir TAMAM 0
}

case "${1:-}" in
  kur) kur ;;
  durum) durum ;;
  geri-al) geri_al "${2:-}" ;;
  *) echo "Kullanım: bash $0 kur | durum | geri-al ZAMAN"; bitir HATA 2 ;;
esac
