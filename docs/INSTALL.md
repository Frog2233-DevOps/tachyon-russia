# Установка на роутер OpenWrt

Схема разворачивается **на самом роутере**: файл конфига тянется с GitHub,
переносить его с компьютера не нужно.

## 1. Требования

| | |
|---|---|
| ОС | OpenWrt 23.05+ (пакетный менеджер `opkg` или `apk`) |
| Архитектуры | x86_64, aarch64, armv7, armv6, riscv64, mipsel, mips |
| Пакеты ядра | `kmod-nft-tproxy`, `kmod-tun`, `nftables` (fw4), `ca-bundle`, `ip-full`, `kmod-inet-diag` |
| RAM | от 256 МБ (512 МБ — если подписок и списков много) |
| Флеш | 25–40 МБ свободного overlay либо внешний накопитель под кэш |
| Утилиты | `curl` или `wget` |

Проверить до установки:

```sh
cat /proc/cpuinfo | head -3
free -m
df -h /overlay
opkg list-installed | grep -E 'kmod-nft-tproxy|kmod-tun|nftables|ca-bundle|ip-full|kmod-inet-diag'
```

Если чего-то нет:

```sh
opkg update
opkg install kmod-nft-tproxy kmod-tun nftables ca-bundle ip-full kmod-inet-diag
```

## 2. Поставить Tachyon

```sh
sh -c "$(curl -fsSL https://raw.githubusercontent.com/Dushnilin/tachyon/main/install.sh)" -- -y --platform openwrt
```

Полезные флаги установщика:

| Флаг | Зачем |
|---|---|
| `-n` / `--dry-run` | показать план без изменений — **прогоните сначала** |
| `--arch aarch64` | если автоопределение ошиблось |
| `--format ipk` / `--format apk` | если в прошивке не apk |
| `--repair` | восстановить сервисы и файлы на месте |
| `--skip-core` | не трогать `tachyon-core` |
| `--proxy URL` / `--mirror URL` | если GitHub напрямую недоступен |

Журнал установки: `/tmp/tachyon-install.log`.

## 3. Развернуть схему

### Основной путь: одна команда на роутере

```sh
wget -O - https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/scripts/install-router.sh | sh
```

Скрипт:

- перебирает зеркала (`raw.githubusercontent.com` из России бывает недоступен);
- импортирует схему как **профиль** через API панели
  (`POST /api/snapshots/import`, `scope=template`, `preserve_subscriptions=true`):
  секции, группы, балансировщики и условия заменяются, а **подписка и ноды
  остаются**;
- если API панели недоступен (панель не запущена, нет `curl`) — записывает
  `/etc/tachyon/tachyon.json`, ставит права 600 и подменяет `session_secret`
  случайным значением. В этом случае подписку, если она была, нужно будет
  добавить заново в панели;
- перезапускает `/etc/init.d/tachyon` и печатает команды проверки.

> **Почему не просто файл.** Импорт store-JSON (`config/tachyon.json`) заменяет
> весь стор: подписка, кэш нод и настройки источников пропадают. Профиль с
> `scope=template` импортируется в режиме «replace routes» — панель меняет
> маршрутизацию и оставляет пользовательские данные. Проверено на стенде:
> после импорта store-JSON в сторе оставалось 0 из 489 нод подписки.

### Приватный репозиторий

На приватный репозиторий `raw.githubusercontent.com` без авторизации отдаёт **404** —
файл не скачается. Либо сделайте репозиторий публичным, либо передайте токен:

```sh
TOKEN=<token> sh -c "$(wget -qO- 'https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/refs/heads/dev/scripts/install-router.sh?token=<token>')"
```

Токен добавляется и к URL конфига, поэтому приватный форк разворачивается целиком.
Для публичного репозитория токен не нужен.

### Свой форк

Если схема лежит в форке, задайте репозиторий и ветку — скрипт и конфиг тянутся
оттуда:

```sh
REPO=my-account/tachyon-russia BRANCH=main \
  wget -O - https://raw.githubusercontent.com/my-account/tachyon-russia/main/scripts/install-router.sh | sh
```

### Через панель (рекомендуется, если подписка уже настроена)

Скачай профиль на роутер и импортируй его в панели:

```sh
wget -O /tmp/tachyon-snapshot-import.json \
  https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/config/tachyon-profile.json
```

Дальше в панели: **Профили → Импорт** (или «Настройки → Профили»),
выбрать `/tmp/tachyon-snapshot-import.json`. Панель спросит, сохранять ли
подписки — ответ «да». Секции заменятся, подписка и ноды останутся.

> **Требование к версии панели.** Механизм «профиль не трогает подписку»
> появился в **v2.0.1-rc.10** (коммит `a3ea55ef`). На более старых сборках
> импорт профиля заменяет стор целиком и подписка пропадёт. Установщик
> проверяет версию панели через `GET /api/discovery` и на старых сборках
> откажется что-либо менять, если подписка уже настроена.

### Без скрипта, файл напрямую

```sh
curl -sS https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/config/tachyon.json \
  | ssh root@192.168.1.1 'cat > /etc/tachyon/tachyon.json && chmod 600 /etc/tachyon/tachyon.json && /etc/init.d/tachyon restart'
```

**Внимание:** этот способ затирает подписку — подходит только для чистой
установки, когда источников ещё нет.

## 4. Проверить

```sh
tachyon status
tachyon doctor            # 16 проверок подсистем
tachyon config_plan       # valid: true, errors: 0
tachyon route_explain 192.168.1.10 api.openai.com 443 tcp
```

Проверка попадания домена в список — только на живом ядре:

```sh
curl -s -X POST http://192.168.1.1:1680/tachyon/route-check \
  -H 'Content-Type: application/json' -d '{"domain":"api.openai.com"}'
```

`route_explain` — симулятор: он матчит списки по встроенной эвристике (всего 20
списков) и источником истины не является.

Контрольные домены по схеме:

| Домен | Ожидаемая секция |
|---|---|
| `api.openai.com`, `www.roblox.com`, `telegram.org` | Аккаунтные |
| `youtube.com`, `www.twitch.tv` | YouTube и Twitch |
| `spotify.com`, `soundcloud.com` | Медиа |
| `hdrezka.ua` | 18+ и аниме |
| `yandex.ru` | Россия |
| `cdnjs.cloudflare.com` | Заблокированные CDN |

## 5. Профиль железа: Cudy WR3000S v1 (128 МБ NAND)

| Что | Где лежит | Расход NAND | Замер |
|---|---|---|---|
| `tachyon` (веб + CLI) | `/usr/bin/tachyon` | ~5–7 МБ | `ls -lh /usr/bin/tachyon` |
| `tachyon-core` (движок) | `/usr/bin/tachyon-core` | ~8–12 МБ | `ls -lh /usr/bin/tachyon-core` |
| Конфиг | `/etc/tachyon/tachyon.json` | ~15 КБ | `ls -lh /etc/tachyon/tachyon.json` |
| Списки `.trs` | `/etc/tachyon/rulesets` | **5–40 МБ**, главный потребитель | `du -sh /etc/tachyon/rulesets` |
| Оперативный кэш правил | `/tmp/tachyon-core/rulesets` (tmpfs) | не NAND | `du -sh /tmp/tachyon-core` |
| Кэш состояния | `/tmp/tachyon-core/cache.db` (tmpfs) | не NAND | — |

Рекомендации:

- держать `rulesets_dir` и `cache_path` в `/tmp` — в конфиге уже так;
- держать свободным не меньше 25–40 МБ overlay;
- если `du -sh /etc/tachyon/rulesets` перевалил за 30 МБ — не обновлять все
  списки, оставить только используемые в схеме;
- `lite_mode: true` в схеме уже включён: процесс ядра получает `nice 15`,
  включаются `ct mark Short-Circuit + connlimit`, фоновые проверки засыпают;
- список `.trs` пишется на флеш, только если изменился
  (`write_file_if_changed_durable`), так что ежедневное обновление флеш не изнашивает.

Проверка после установки:

```sh
df -h /overlay
du -sh /etc/tachyon /etc/tachyon/rulesets /usr/bin/tachyon /usr/bin/tachyon-core
```

## 6. Переезд с OpenClash

OpenClash и Tachyon не должны работать одновременно: оба перехватывают DNS и
FakeIP, оба ставят правила в nftables, оба держат пул соединений.

1. Остановить OpenClash и отключить его автозапуск.
2. Поставить Tachyon, развернуть схему (`3`), проверить (`4`).
3. Убедиться, что DNS работает: `nslookup yandex.ru 192.168.1.1`.
4. Только потом снести OpenClash — или оставить его выключенным как резерв.

Откат: `/etc/init.d/tachyon stop` и возврат OpenClash. Конфликта не остаётся —
у Tachyon своя таблица `inet TachyonTable`.

Подробнее о переносе правил — в [OPENCLASH-COMPARISON.md](OPENCLASH-COMPARISON.md).

## 7. Откат

```sh
ls /etc/tachyon/tachyon.json.bak-*      # резервные копии
cp /etc/tachyon/tachyon.json.bak-<timestamp> /etc/tachyon/tachyon.json
/etc/init.d/tachyon restart
```

Удаление самого Tachyon:

```sh
sh -c "$(curl -fsSL https://raw.githubusercontent.com/Dushnilin/tachyon/main/uninstall.sh)" -- -y
```

## 8. Обновить схему

```sh
# на роутере — заново забрать конфиг из репозитория
wget -O - https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/scripts/install-router.sh | sh
```

Локально:

```sh
python3 scripts/make_config.py --links-file subscription.txt
python3 scripts/routing_map.py > docs/ROUTING-MAP.md
TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh
```
