#!/bin/sh
# Установка схемы маршрутизации Tachyon 2.0 прямо на роутере.
#
#   wget -O - https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/scripts/install-router.sh | sh
#
# Файлы тянутся с GitHub, переносить их с компьютера не нужно.
#
# Переменные окружения (задаются перед запуском):
#
#   BRANCH=dev          ветка репозитория (dev | main)
#   REPO=owner/name     свой форк, если схема лежит в нём
#   TOKEN=<token>       токен доступа — НУЖЕН, если репозиторий приватный
#   DATA_DIR=/etc/tachyon
#   PANEL_PORT=1680     порт панели на роутере
#   MIRRORS="..."       свои зеркала (через запятую пробелом)
#
# Требуется busybox wget или curl.
set -u

BRANCH=${BRANCH:-dev}
REPO=${REPO:-Frog2233-DevOps/tachyon-russia}
TOKEN=${TOKEN:-}
DATA_DIR=${DATA_DIR:-/etc/tachyon}
PANEL_PORT=${PANEL_PORT:-1680}
RAW="https://raw.githubusercontent.com/$REPO/$BRANCH"
MIRRORS="${MIRRORS:-https://cdn.jsdelivr.net/gh/$REPO@$BRANCH https://ghfast.top/$RAW https://gh-proxy.com/$RAW https://gh-proxy.org/$RAW https://gh.nxnow.top/$RAW https://ghproxy.net/$RAW https://edgeone.gh-proxy.org/$RAW}"
DEST="$DATA_DIR/tachyon.json"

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

# Версия панели. Без неё импорт профиля опасен: он умеет сохранять подписку
# только начиная с v2.0.1-rc.10 (там появился preserve_subscriptions).
panel_version() {
  [ "$HAVE_CURL" = 1 ] || return 1
  curl -fsS --max-time 10 "http://127.0.0.1:$PANEL_PORT/api/discovery" 2>/dev/null \
    | sed -n 's/.*"version"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -1
}

# Поддерживает ли панель импорт профиля без потери подписки.
supports_safe_import() {
  v="$1"
  [ -n "$v" ] || return 1
  major="$(printf '%s' "$v" | cut -d. -f1)"
  minor="$(printf '%s' "$v" | cut -d. -f2)"
  rest="$(printf '%s' "$v" | cut -d. -f3)"
  patch="$(printf '%s' "$rest" | sed 's/[^0-9].*$//')"
  rc="$(printf '%s' "$rest" | sed -n 's/.*-rc\.\([0-9]*\).*/\1/p')"
  [ "$major" -gt 2 ] 2>/dev/null && return 0
  [ "$major" -eq 2 ] 2>/dev/null || return 1
  [ "$minor" -ge 1 ] 2>/dev/null && return 0
  [ "$minor" -eq 0 ] 2>/dev/null || return 1
  [ -n "$patch" ] || return 1
  [ "$patch" -ge 2 ] 2>/dev/null && return 0
  if [ "$patch" -eq 1 ] 2>/dev/null; then
    [ -z "$rc" ] && return 0
    [ "$rc" -ge 10 ] 2>/dev/null && return 0
  fi
  return 1
}

# Есть ли в живом сторе подписка (её нельзя терять).
store_has_subscription() {
  for f in "$DATA_DIR"/tachyon.yaml "$DATA_DIR"/tachyon.json "$DATA_DIR"/*.yaml; do
    [ -f "$f" ] || continue
    if awk '
      /^[[:space:]]*subscription_urls:/ {
        line=$0; sub(/^[^:]*:[[:space:]]*/, "", line)
        gsub(/[\[\]"]/, "", line); gsub(/^[[:space:]]+|[[:space:]]+$/, "", line)
        if (line != "") { found=1; exit }
        if ((getline nxt) > 0 && nxt ~ /^[[:space:]]*-[[:space:]]*[^[:space:]]/) found=1
      }
      END { exit(found?0:1) }
    ' "$f"; then
      return 0
    fi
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

# Плейсхолдер session_secret из репозитория заменяем случайным. На готовом
# сторе панель всё равно оставит свой секрет, а на чистой установке будет
# уже не плейсхолдер.
SECRET="$(head -c 32 /dev/urandom 2>/dev/null | od -An -tx1 2>/dev/null | tr -d ' 
')"
if [ -n "$SECRET" ]; then
  sed -i "s|\"session_secret\": \"[^\"]*\"|\"session_secret\": \"$SECRET\"|" "$PROFILE_TMP" 2>/dev/null \
    && log "session_secret в профиле заменён на случайный"
fi

VER="$(panel_version)"
if [ -n "$VER" ]; then
  log "версия панели: $VER"
else
  log "версию панели узнать не удалось (панель не отвечает?)"
fi

# --- Путь 1. Импорт профиля через панель: секции заменяются, подписка остаётся.
IMPORT_SPEC="/tmp/tachyon-snapshot-import.json"
IPC_TOKEN_FILE="/tmp/tachyon-rs/ipc.token"
IMPORTED=0

if supports_safe_import "$VER" && [ "$HAVE_CURL" = 1 ] && [ -r "$IPC_TOKEN_FILE" ]; then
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
  if ! supports_safe_import "$VER"; then
    log "панель $VER не умеет импортировать профиль без потери подписки"
    log "(нужно v2.0.1-rc.10 или новее)"
  elif [ "$HAVE_CURL" != 1 ]; then
    log "curl не найден — импорт через панель невозможен"
  else
    log "токен локального IPC не найден ($IPC_TOKEN_FILE) — панель не запущена?"
  fi
fi

# --- Путь 2. Запись файла схемы.
#
# Допустимо, только если в сторе нет подписки: импорт store-JSON заменяет
# стор целиком, и подписка с нодами пропадёт.
if [ "$IMPORTED" != 1 ]; then
  if store_has_subscription; then
    cat >&2 <<'TXT'

ОСТАНОВ: в сторе уже есть подписка, а запись файла её бы стёрла.

Что сделать (любой из вариантов):

  1. Обновить Tachyon до версии, где импорт профиля не трогает подписку
     (v2.0.1-rc.10 или новее), потом запустить этот скрипт ещё раз:

       sh -c "$(curl -fsSL https://raw.githubusercontent.com/Dushnilin/tachyon/main/install.sh)" -- -y --platform openwrt

  2. Импортировать профиль вручную в панели (Настройки -> Профили -> Импорт):

       wget -O /tmp/tachyon-snapshot-import.json \
         https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/config/tachyon-profile.json

     и в поле «сохранять подписки» ответить «да».

  3. Если подписку не жалко (например, её легко добавить заново) — удали её
     в панели (Источники) и запусти этот скрипт ещё раз.

TXT
    rm -f "$PROFILE_TMP"
    exit 2
  fi
  log "подписки в сторе нет — записываю схему файлом"
  URL=$(fetch "config/tachyon.json" "$PROFILE_TMP") || die "не удалось скачать config/tachyon.json"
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
  log "подписку добавь в панели: Источники -> добавить подписку"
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
