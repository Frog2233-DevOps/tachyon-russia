#!/bin/sh
# Установка схемы маршрутизации Tachyon 2.0 прямо на роутере.
#
#   wget -O - https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/scripts/install-router.sh | sh
#
# Файл конфига тянется с GitHub, переносить его с компьютера не нужно.
# Переменные окружения (можно задать перед запуском):
#
#   BRANCH=dev          ветка репозитория (dev | main)
#   REPO=owner/name     свой форк, если схема лежит в нём
#   DATA_DIR=/etc/tachyon
#   TARGET=tachyon.json
#
# Требуется busybox wget или curl. OpenWrt: пакет wget ( busybox wget тоже умеет).
set -u

BRANCH=${BRANCH:-dev}
REPO=${REPO:-Frog2233-DevOps/tachyon-russia}
DATA_DIR=${DATA_DIR:-/etc/tachyon}
TARGET=${TARGET:-tachyon.json}
DEST="$DATA_DIR/$TARGET"
RAW="https://raw.githubusercontent.com/$REPO/$BRANCH"
MIRRORS="https://cdn.jsdelivr.net/gh/$REPO@$BRANCH https://ghfast.top/$RAW https://gh-proxy.com/$RAW https://gh-proxy.org/$RAW https://gh.nxnow.top/$RAW https://ghproxy.net/$RAW https://edgeone.gh-proxy.org/$RAW"

log() { printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"; }
die() { printf 'ОШИБКА: %s\n' "$*" >&2; exit 1; }

[ -d "$DATA_DIR" ] || die "каталог $DATA_DIR не найден — Tachyon не установлен?"

have_wget=0
command -v wget >/dev/null 2>&1 && have_wget=1
HAVE_CURL=0
command -v curl >/dev/null 2>&1 && HAVE_CURL=1
[ "$have_wget" = 1 ] || [ "$HAVE_CURL" = 1 ] || die "не найдены ни wget, ни curl"

fetch() {
  # $1 — путь внутри репозитория, $2 — куда положить
  for base in $MIRRORS; do
    url="$base/$1"
    if [ "$have_wget" = 1 ]; then
      wget -q -T 20 -O "$2" "$url" 2>/dev/null && [ -s "$2" ] && { echo "$url"; return 0; }
    else
      curl -fsSL --max-time 20 -o "$2" "$url" 2>/dev/null && [ -s "$2" ] && { echo "$url"; return 0; }
    fi
    rm -f "$2"
  done
  return 1
}

log "репозиторий: $REPO, ветка: $BRANCH"
TMP="/tmp/.tachyon-$(date '+%s').json"

log "качаю config/$TARGET"
URL=$(fetch "config/$TARGET" "$TMP") || die "не удалось скачать конфиг ни с одного зеркала"
log "скачано с: $URL"

head -c 1 "$TMP" | grep -q '{' || die "скачалось не JSON (проверь зеркала)"
[ "$(wc -c < "$TMP")" -gt 1000 ] || die "файл подозрительно маленький"

if [ -f "$DEST" ]; then
  BACKUP="$DEST.bak-$(date '+%Y%m%d-%H%M%S')"
  cp -p "$DEST" "$BACKUP" && log "резервная копия: $BACKUP"
fi

cp "$TMP" "$DEST" || die "не удалось записать $DEST"
chmod 600 "$DEST" 2>/dev/null
rm -f "$TMP"
log "конфиг записан: $DEST"

if [ -x /etc/init.d/tachyon ]; then
  /etc/init.d/tachyon restart && log "сервис перезапущен" || log "ВНИМАНИЕ: не удалось перезапустить сервис"
else
  log "ВНИМАНИЕ: /etc/init.d/tachyon не найден — перезапусти сервис вручную"
fi

cat <<'TXT'

Готово. Проверка на роутере:

  tachyon status
  tachyon doctor            # 16 проверок подсистем
  tachyon config_plan       # valid: true, errors: 0
  tachyon route_explain 192.168.1.10 api.openai.com 443 tcp

Проверка попадания домена в список (нужно живое ядро):

  curl -s -X POST http://192.168.1.1:1680/tachyon/route-check \
    -H 'Content-Type: application/json' -d '{"domain":"api.openai.com"}'

Откат: вернуть резервную копию из /etc/tachyon/tachyon.json.bak-* и перезапустить.
TXT
