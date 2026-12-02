# Установка на Cudy WR3000S v1 (128 МБ NAND, 256 МБ RAM)

Пошаговый чек-лист. Все команды — на роутере, если не сказано иное.
Каждый шаг имеет проверку: если проверка не прошла, дальше не идти.

## Шаг 0. Снять факты с железа (5 минут)

Пункты ниже — из прошлого разбора этого железа, но перед установкой
проверь их на своём роутере, а не по памяти:

```sh
cat /proc/cpuinfo | head -3        # SoC и частота
free -m                            # доступная RAM
df -h /overlay                     # свободный overlay (это и есть твой бюджет)
ubus call system board              # модель и ревизия
opkg list-installed | grep -E 'kmod-nft-tproxy|kmod-tun|nftables|ca-bundle|ip-full|kmod-inet-diag'
```

Обязательные пакеты (из требований Tachyon 2.0):
`kmod-nft-tproxy` (режим TProxy по умолчанию), `kmod-tun`, `nftables` (fw4),
`ca-bundle`, `ip-full`, `kmod-inet-diag`.
Установщик дополнительно ставит `kmod-tcp-bbr` и пишет
`/etc/sysctl.d/99-tachyon-bbr.conf` (fq / fq_codel + bbr).

Если чего-то нет:

```sh
opkg update
opkg install kmod-nft-tproxy kmod-tun nftables ca-bundle ip-full kmod-inet-diag
```

## Шаг 1. Бюджет флеша

128 МБ NAND — это мало, поэтому порядок важен: сначала смотрим, сколько
съест установка, и только потом ставим.

| Что | Где лежит | Потребление NAND | Как замерить |
|---|---|---|---|
| `tachyon` (веб + CLI) | `/usr/bin/tachyon` | ~5–7 МБ | `ls -lh /usr/bin/tachyon` |
| `tachyon-core` (движок) | `/usr/bin/tachyon-core` | ~8–12 МБ | `ls -lh /usr/bin/tachyon-core` |
| Конфиг | `/etc/tachyon/tachyon.json` | ~160 КБ | `ls -lh /etc/tachyon/tachyon.json` |
| Списки `.trs` | `/etc/tachyon/rulesets` | **главный потребитель**, 5–40 МБ | `du -sh /etc/tachyon/rulesets` |
| Оперативный кэш правил | `/tmp/tachyon-core/rulesets` (tmpfs) | не NAND | `du -sh /tmp/tachyon-core` |
| Кэш состояния | `/tmp/tachyon-core/cache.db` (tmpfs) | не NAND | — |
| Правила nftables | в памяти ядра | не NAND | — |

Правила:
- В нашем конфиге `rulesets_dir` и `cache_path` уже указывают в `/tmp` —
  это экономит NAND, но после ребута списки надо обновить заново.
- Долговременные копии `.trs` всё равно лягут в `/etc/tachyon/rulesets`.
  Tachyon пишет файл, только если содержимое изменилось
  (`write_file_if_changed_durable()`) — это специально сделано, чтобы
  не изнашивать NAND, так что обновление списков раз в сутки
  безопасно для флеша.
- Порог: если `du -sh /etc/tachyon/rulesets` перевалил за 30 МБ —
  не подтягивай все списки, оставь только те, что реально используются
  в схеме.

Проверка после установки:

```sh
df -h /overlay
```

Ориентир: держать свободным не меньше 25–40 МБ overlay — это требование
самого Tachyon для базовых сценариев.

## Шаг 2. Поставить Tachyon

Официальный установщик (OpenWrt + Entware, ветка `2.0`):

```sh
sh -c "$(curl -fsSL https://raw.githubusercontent.com/Dushnilin/tachyon/2.0/install.sh)" -- -y --platform openwrt
```

Полезные флаги:
- `--dry-run` (`-n`) — показать план без изменений. **Прогони сначала его.**
- `--arch aarch64` — если автоопределение ошиблось (для WR3000S это aarch64).
- `--format ipk` / `--format apk` — если в твоей прошивке не apk.
- `--repair` — починить сервисы и файлы на месте.
- `--skip-core` — не трогать `tachyon-core` (например, когда обновляешь только FE).
- `--proxy URL` / `--mirror URL` — если GitHub напрямую не доступен
  (установщик сам перебирает 6 зеркал и jsDelivr, но явный прокси надёжнее).

Журнал установки: `/tmp/tachyon-install.log`.

Если установщик не проходит — ставим вручную:

```sh
cd /tmp
curl -fsSLO https://github.com/Dushnilin/tachyon/releases/download/v<версия>/tachyon-openwrt-aarch64.ipk
curl -fsSLO https://github.com/Dushnilin/tachyon-core/releases/download/v0.6.9/tachyon-core-aarch64.tar.gz
opkg install ./tachyon-openwrt-aarch64.ipk
tar -xzf tachyon-core-aarch64.tar.gz -C /
```

Точные имена файлов релизов смотри в `releases` — установщик их качает
сам, ручной путь дан как запасной.

## Шаг 3. Проверить, что сервис встал

```sh
/etc/init.d/tachyon status
tachyon status
tachyon doctor          # 16 проверок подсистем
```

В песочнице `doctor` даёт 12 ok из 16: ошибки «ядро и бинарник»,
«таблица nftables TProxy» и «DNS/FakeIP» — ожидаемы там, где нет
живого ядра. На роутере все 16 должны быть ok/warn без ошибок.

Веб-интерфейс: `http://192.168.1.1:1680/`
(алиасы `/tachyon` и `/cgi-bin/luci/admin/services/tachyon`).
В LuCI: `Services -> Tachyon`.
На OpenWrt по умолчанию `panel_auth_mode = "luci"` — вход под системной
учёткой роутера.

## Шаг 4. Положить нашу схему

```sh
scp config/tachyon.json root@192.168.1.1:/etc/tachyon/tachyon.json
ssh root@192.168.1.1 '/etc/init.d/tachyon restart'
```

Перед этим **внеси в схему**:
1. Свою подписку: `outbound_sources[0].proxy_links` (ссылки `vless://…`).
   LTE режется на входе источника (`subscription_filter_exclude_keywords`).
2. Свои `admin_pass_hash` / `admin_pass_salt` / `session_secret`.
   Пустые значения в нашем файле — это заглушки стенда, а не рабочие.

Править руками JSON не стоит — правь `scripts/make_config.py`
и перегенерируй: `python3 scripts/make_config.py`.

**Осторожно, файл на роутере «раздуется» — это нормально.**
Файл из репозитория — 13 КБ, это только то, что задано генератором.
При первом запуске движок читает стор, подставляет все свои значения
по умолчанию (+189 ключей в `settings`) и переписывает файл — он станет
~168 КБ. Разница между 13 КБ и 168 КБ — это не поломка, а развёрнутый стор.

Отсюда два правила:
- Развёрнутый файл **не коммитится** обратно в репозиторий: в нём уже будут
  твои `admin_pass_hash`, `session_secret` и развёрнутая подписка.
- В репозитории лежит только выход генератора (`scripts/make_config.py`).
  Если хочешь перенести настройки с роутера обратно — забирай их
  из панели, а не из файла.

## Шаг 5. Проверить маршрутизацию

```sh
tachyon config_plan                 # valid: true, errors: 0
tachyon compile_config > /tmp/out.json
tachyon compile_nft    > /tmp/nft.txt
tachyon route_explain 192.168.1.10 api.openai.com 443 tcp
```

Домены-контрольки по схеме:

| Домен | Ожидаемая секция |
|---|---|
| `api.openai.com`, `www.roblox.com`, `telegram.org` | Аккаунтные |
| `youtube.com`, `www.twitch.tv` | YouTube и Twitch |
| `spotify.com` | Медиа |
| `hdrezka.ua` | 18+ и аниме |
| `yandex.ru` | Россия |
| `cdnjs.cloudflare.com` | Заблокированные CDN |

ВНИМАНИЕ: `route_explain` — симулятор. Он матчит списки по встроенной
эвристике (всего 20 списков), поэтому **не является источником истины**
для списков. Настоящая проверка — на живом ядре:

```sh
curl -s -X POST http://192.168.1.1:1680/tachyon/route-check \
  -H 'Content-Type: application/json' \
  -d '{"domain":"api.openai.com"}'
```

## Шаг 6. Переезд с OpenClash

Не запускай OpenClash и Tachyon одновременно на 256 МБ RAM — два движка
одновременно с FakeIP и DNS-перехватом делят один и тот же 53-й порт
и память. Порядок переезда:

1. Остановить OpenClash и **отключить его автозапуск**.
2. Поставить Tachyon, положить конфиг, проверить по шагу 5.
3. Убедиться, что DNS работает: `nslookup yandex.ru 192.168.1.1`.
4. Только потом снести OpenClash (или остановить, если нужен откат).

Откат: `/etc/init.d/tachyon stop` + возврат OpenClash — nftables-стек
пересобирается автоматически, конфликта не остаётся, потому что у Tachyon
своя таблица `inet TachyonTable`.

## Шаг 7. Обновление списков и бережный режим

```sh
tachyon list_update          # разово
tachyon list_update_status   # что обновилось
```

Автообновление — в `Настройки -> Обновления и загрузки`, там же и зеркала.
Списки можно качать через прокси-секцию
(`download_lists_via_proxy` + `download_lists_via_proxy_section`, локальный
порт 4535) — на 128 МБ NAND это удобно: не нужен отдельный клиент.

В нашей схеме включён `lite_mode: true` — процесс ядра получает `nice 15`,
включаются `ct mark Short-Circuit + connlimit`, фоновые проверки засыпают.
На слабом железе это обязательно, не выключай.

## Шаг 8. Удаление

```sh
sh -c "$(curl -fsSL https://raw.githubusercontent.com/Dushnilin/tachyon/2.0/uninstall.sh)" -- -y
```

Бэкап конфигурации останется в `/etc/tachyon-backup-<timestamp>`.

## Сводка: что занимает NAND

```sh
du -sh /etc/tachyon /etc/tachyon/rulesets /usr/bin/tachyon /usr/bin/tachyon-core
df -h /overlay
```

Если `/overlay` после установки просел больше чем на 40 МБ — переходи
на разметку ubootmod (в ней UBI ~122 МБ вместо ~64 МБ в штатной).
