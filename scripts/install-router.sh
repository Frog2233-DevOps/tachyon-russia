#!/bin/sh
# Установка схемы маршрутизации Tachyon 2.0 прямо на роутере.
#
#   wget -O - https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/scripts/install-router.sh | sh
#
# Файл конфига тянется с GitHub, переносить его с компьютера не нужно.
#
# Переменные окружения (задаются перед запуском):
#
#   BRANCH=dev          ветка репозитория (dev | main)
#   REPO=owner/name     свой форк, если схема лежит в нём
#   TOKEN=<token>       токен доступа — НУЖЕН, если репозиторий приватный
#   DATA_DIR=/etc/tachyon
#   TARGET=tachyon.json
#
# Требуется busybox wget или curl.
set -u

BRANCH=${BRANCH:-dev}
REPO=${REPO:-Frog2233-DevOps/tachyon-russia}
TOKEN=${TOKEN:-}
DATA_DIR=${DATA_DIR:-/etc/tachyon}
TARGET=${TARGET:-tachyon.json}
DEST="$DATA_DIR/$TARGET"
RAW="https://raw.githubusercontent.com/$REPO/$BRANCH"
MIRRORS="https://cdn.jsdelivr.net/gh/$REPO@$BRANCH https://ghfast.top/$RAW https://gh-proxy.com/$RAW https://gh-proxy.org/$RAW https://gh.nxnow.top/$RAW https://ghproxy.net/$RAW https://edgeone.gh-proxy.org/$RAW"

log() { printf '[%s] %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"; }
die() { printf 'ОШИБКА: %s\n' "$*" >&2; exit 1; }

[ -d "$DATA_DIR" ] || die "каталог $DATA_DIR не найден — Tachyon не установлен?"

HAVE_WGET=0
command -v wget >/dev/null 2>&1 && HAVE_WGET=1
HAVE_CURL=0
command -v curl >/dev/null 2>&1 && HAVE_CURL=1
[ "$HAVE_WGET" = 1 ] || [ "$HAVE_CURL" = 1 ] || die "не найдены ни wget, ни curl"

if [ -n "$TOKEN" ]; then
  log "режим с токеном (приватный репозиторий)"
else
  log "режим без токена (репозиторий должен быть публичным)"
fi

with_token() {
  # $1 — url. Токен добавляется query-параметром: его понимает и raw.githubusercontent,
  # и busybox wget (который не умеет заголовки).
  if [ -n "$TOKEN" ]; then
    case "$1" in
      *\?*) printf '%s&token=%s' "$1" "$TOKEN" ;;
      *) printf '%s?token=%s' "$1" "$TOKEN" ;;
    esac
  else
    printf '%s' "$1"
  fi
}

fetch() {
  # $1 — путь внутри репозитория, $2 — куда положить. Печатает сработавший url.
  for base in $MIRRORS; do
    url="$(with_token "$base/$1")"
    if [ "$HAVE_WGET" = 1 ]; then
      wget -q -T 20 -O "$2" "$url" 2>/dev/null && [ -s "$2" ] && { echo "$url"; return 0; }
    else
      curl -fsSL --max-time 20 -H "Authorization: token $TOKEN" -o "$2" "$url" 2>/dev/null \
        && [ -s "$2" ] && { echo "$url"; return 0; }
    fi
    rm -f "$2"
  done
  return 1
}

log "репозиторий: $REPO, ветка: $BRANCH"
TMP="/tmp/.tachyon-$(date '+%s').json"

log "качаю config/$TARGET"
URL=$(fetch "config/$TARGET" "$TMP") || {
  cat >&2 <<'TXT'
НЕ УДАЛОСЬ скачать конфиг ни с одного зеркала. Возможные причины:

  1. Репозиторий приватный. raw.githubusercontent.com на приватный репозиторий
     без авторизации отдаёт 404. Что делать:
       - сделать репозиторий публичным:
         Settings -> Danger Zone -> Change visibility -> Public;
       - или передать токен:
         TOKEN=<ваш_токен> sh install-router.sh
  2. Такого файла нет в ветке (BRANCH).
  3. Нет доступа в интернет или все зеркала недоступны.
TXT
  exit 1
}
log "скачано с: $(printf '%s' "$URL" | sed 's/token=[^&]*/token=***/')"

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
