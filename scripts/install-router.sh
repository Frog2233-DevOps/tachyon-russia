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
#   PANEL_PORT=1680     порт панели на роутере
#   TARGET=tachyon.json
#
# Требуется busybox wget или curl.
set -u

BRANCH=${BRANCH:-dev}
REPO=${REPO:-Frog2233-DevOps/tachyon-russia}
TOKEN=${TOKEN:-}
DATA_DIR=${DATA_DIR:-/etc/tachyon}
PANEL_PORT=${PANEL_PORT:-1680}
TARGET=${TARGET:-tachyon.json}
DEST="$DATA_DIR/$TARGET"
RAW="https://raw.githubusercontent.com/$REPO/$BRANCH"
# MIRRORS можно переопределить — например, для своей прокси-копии GitHub.
MIRRORS="${MIRRORS:-https://cdn.jsdelivr.net/gh/$REPO@$BRANCH https://ghfast.top/$RAW https://gh-proxy.com/$RAW https://gh-proxy.org/$RAW https://gh.nxnow.top/$RAW https://ghproxy.net/$RAW https://edgeone.gh-proxy.org/$RAW}"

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

PROFILE_TMP="/tmp/.tachyon-profile-$(date '+%s').json"
log "качаю config/tachyon-profile.json"
URL=$(fetch "config/tachyon-profile.json" "$PROFILE_TMP") || {
  cat >&2 <<'TXT'
НЕ УДАЛОСЬ скачать профиль ни с одного зеркала. Возможные причины:

  1. Репозиторий приватный. raw.githubusercontent.com на приватный репозиторий
     без авторизации отдаёт 404. Что делать:
       - сделать репозиторий публичным:
         Settings -> Danger Zone -> Change visibility -> Public;
       - или передать токен:
         TOKEN=<ваш_токен> sh install-router.sh
  2. Такого файла нет в ветке (BRANCH).
  3. Нет доступа в интернет или все зеркала недоступны.
TXT
  rm -f "$PROFILE_TMP"
  exit 1
}
log "скачано с: $(printf '%s' "$URL" | sed 's/token=[^&]*/token=***/')"

head -c 1 "$PROFILE_TMP" | grep -q '{' || die "скачалось не JSON (проверь зеркала)"
[ "$(wc -c < "$PROFILE_TMP")" -gt 1000 ] || die "файл подозрительно маленький"

# --- Шаг 1. Импорт профиля через панель: секции заменяются, подписка остаётся.
#
# Профиль в формате tachyon-profile-v1 со scope=template. Панель при импорте
# такого профиля сохраняет источники и серверы пользователя, а секции, группы,
# балансировщики и условия заменяет целиком. Обычный импорт store-JSON
# (tachyon.json) затирает подписку — поэтому это основной путь.
IMPORT_SPEC="/tmp/tachyon-snapshot-import.json"
IPC_TOKEN_FILE="/tmp/tachyon-rs/ipc.token"
IMPORTED=0

if [ "$HAVE_CURL" = 1 ] && [ -r "$IPC_TOKEN_FILE" ]; then
  IPC_TOKEN="$(cat "$IPC_TOKEN_FILE")"
  cp "$PROFILE_TMP" "$IMPORT_SPEC"
  chmod 600 "$IMPORT_SPEC" 2>/dev/null
  log "импортирую профиль через панель (подписка и ноды сохраняются)"
  RESP="$(curl -fsS --max-time 60 -X POST \
      -H "x-tachyon-local-token: $IPC_TOKEN" \
      -H "Content-Type: application/json" \
      -d '{"spec":"'"$IMPORT_SPEC"'","preserve_subscriptions":true}' \
      "http://127.0.0.1:$PANEL_PORT/api/snapshots/import" 2>/dev/null)"
  case "$RESP" in
    *'"success":true'*|*'"success": true'*)
      IMPORTED=1
      log "профиль применён панелью"
      ;;
    *)
      log "панель не приняла импорт: $(printf '%s' "$RESP" | head -c 200)"
      ;;
  esac
  rm -f "$IMPORT_SPEC"
else
  if [ "$HAVE_CURL" != 1 ]; then
    log "curl не найден — импорт через панель невозможен"
  else
    log "токен локального IPC не найден ($IPC_TOKEN_FILE) — панель не запущена?"
  fi
fi

# --- Шаг 2. Запасной путь: записать конфиг схемы в файл.
#
# Подходит для чистой установки, когда подписки ещё нет. Если подписка уже
# настроена, её нужно будет добавить заново в панели (Источники).
if [ "$IMPORTED" != 1 ]; then
  log "запасной путь: записываю config/$TARGET"
  URL=$(fetch "config/$TARGET" "$PROFILE_TMP") || die "не удалось скачать config/$TARGET"
  if [ -f "$DEST" ]; then
    BACKUP="$DEST.bak-$(date '+%Y%m%d-%H%M%S')"
    cp -p "$DEST" "$BACKUP" && log "резервная копия: $BACKUP"
  fi
  cp "$PROFILE_TMP" "$DEST" || die "не удалось записать $DEST"
  chmod 600 "$DEST" 2>/dev/null

  # Секрет сессии: плейсхолдер из репозитория заменяем случайным.
  SECRET="$(head -c 32 /dev/urandom 2>/dev/null | od -An -tx1 2>/dev/null | tr -d ' \n')"
  if [ -n "$SECRET" ]; then
    sed -i "s|\"session_secret\": \"[^\"]*\"|\"session_secret\": \"$SECRET\"|" "$DEST" 2>/dev/null \
      && log "session_secret заменён на случайный"
  fi
  log "конфиг записан: $DEST"
  log "ВНИМАНИЕ: импорт через панель не сработал — если подписка уже была настроена,"
  log "           добавь её заново: панель -> Источники -> добавить подписку"
fi

rm -f "$PROFILE_TMP"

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

Откат: в панели "Профили" остаются автоматические снимки (pre-import) —
  можно вернуть прошлую конфигурацию оттуда.
TXT
