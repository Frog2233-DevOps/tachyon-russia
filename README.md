# Tachyon 2.0 — маршруты под Россию

Готовая схема маршрутизации для Tachyon 2.0 на роутере OpenWrt (проверена на
Cudy WR3000S v1). Трафик идёт по трём слоям: **desync** (обход DPI) для
YouTube/Discord/Twitch, **туннель** через подписку для аккаунтных сервисов и
медиа, **напрямую** для российских сайтов и пиров торрентов.

## Что внутри

| Путь | Что это |
|---|---|
| `config/tachyon.json` | Конфиг Tachyon: 15 секций, 13 условий, 6 балансировщиков, 5 групп нод (выход генератора, 13 КБ) |
| `scripts/make_config.py` | Генератор конфига. Правь его, а не JSON руками — потом `python3 scripts/make_config.py` |
| `docs/PLAN.md` | План: почему так, и все найденные ловушки (19 штук) с доказательствами |
| `docs/INSTALL-WR3000S.md` | Пошаговая установка на Cudy WR3000S v1: бюджет 128 МБ NAND, проверки, переезд с OpenClash |
| `docs/OPENCLASH-COMPARISON.md` | Перенос текущих правил OpenClash на секции Tachyon: таблица соответствия |
| `docs/GITHUB-SETUP.md` | Как поднять удалённый репозиторий и порядок веток main/dev |
| `checks/compiled-core-config.json` | Скомпилированный конфиг ядра — эталон, с которым сверяется рабочий |
| `checks/nft-rules.txt` | Скомпилированные правила nftables (133 строки) |

## Схема: 12 корзин

Корзина = секция маршрута = одна карточка в панели. Группировка не по сервису,
а по **одинаковым требованиям** (действие × режим выбора × набор стран).

| # | Корзина | Действие | Режим | Страны |
|---|---|---|---|---|
| 1 | Discord — голос и видео | desync | gt3 | — |
| 2 | Discord — канал | desync | multi_disorder | — |
| 3 | YouTube и Twitch | desync | auto | — |
| 4 | Аккаунтные (ИИ, Roblox, Telegram) | connection | sticky / stability / fastest / manual | NL + SE |
| 5 | Игры | connection | sticky | NL + SE |
| 6 | Медиа | connection | stability / fastest | NL + SE + прочие |
| 7 | 18+ и аниме | корзина-группа: desync ↔ туннель | desync / stability | NL + SE |
| 8 | Трекеры | connection | fastest | NL |
| 9 | Россия | bypass | — | — |
| 10 | BitTorrent — пиры | bypass | — | — |
| 11 | Заблокированные CDN | desync | auto | — |
| 12 | Всё остальное | connection | stability / manual | все |

В корзине «Аккаунтные» шесть балансировщиков: `sticky` (объединённый пул NL+SE,
это умолчание), `sticky` только NL, `sticky` только SE, `stability`, `fastest`
и `manual` (ручной выбор любой ноды). По умолчанию включён первый — `sticky`.

Файл `config/tachyon.json` — это выход `scripts/make_config.py`, поэтому он
и есть `config/tachyon.json` (13 КБ). На роутере после первого запуска тот же
файл станет ~168 КБ: движок подставит свои значения по умолчанию и перепишет
стор. Это норма, **не коммить развёрнутый файл обратно** — в нём уже твои
пароли и подписка.

## Правила работы с репозиторием

- `main` — всегда стабильна. Сюда попадает только то, что проверено на живом железе.
- `dev` — рабочая ветка. Все правки сюда.
- Merge `dev` → `main` — только после проверки на роутере.
- Правки в ядро Tachyon не вносятся: используются штатные механизмы.

Текущее состояние: базовая схема проверена **компилятором** `tachyon
2.0.0-rc.6` (exit 0, `valid: true`, 34 правила, 133 строки nft, 9/9
контрольных доменов попали в свои секции). Проверка на живом железе
ещё не выполнялась — она и есть ворота для первого изменения в `main`.
Порядок проверки — `docs/INSTALL-WR3000S.md`, шаг 5.

## Как проверить перед merge

Одна команда — всё остальное она делает сама (генерация → компиляция →
валидация → сверка с эталоном → структурные проверки → прогон доменов):

```sh
TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh
```

Вручную — те же шаги по отдельности:

```sh
# 1. Сгенерировать конфиг (пишет в config/tachyon.json)
python3 scripts/make_config.py
# ... или в произвольный каталог: python3 scripts/make_config.py -o /tmp/out

# 2. Скомпилировать настоящим бинарником tachyon
TACHYON_DATA_DIR=$PWD/config ./tachyon compile_config > /tmp/out.json
TACHYON_DATA_DIR=$PWD/config ./tachyon config_plan          # valid: true, errors: 0
TACHYON_DATA_DIR=$PWD/config ./tachyon compile_nft > /tmp/nft.txt

# 3. Сверить с эталоном
diff <(jq -S . /tmp/out.json) <(jq -S . checks/compiled-core-config.json)
diff /tmp/nft.txt checks/nft-rules.txt

# 4. Проверить маршрутизацию по доменам (нужно живое ядро!)
./tachyon route_explain 192.168.1.10 api.openai.com 443 tcp
```

`route_explain` — симулятор, он матчит списки по встроенной эвристике
(всего 20 списков) и **не является источником истины**. Списки проверяются
на живом ядре: `POST /tachyon/route-check`.

## Важно перед развёртыванием

1. Заменить `src_nodes` на свою подписку: `outbound_sources[0].proxy_links`
   (ссылки `vless://…`). LTE отсекается на входе источника.
2. Подставить свои `admin_pass_hash`, `admin_pass_salt`, `session_secret`.
3. Проверить, что `catch-all` остался последней секцией в `sections[]`.
   Поднять его выше = остальные секции молча умрут.
4. На desync-секциях **не задавать `outbound_group_refs`** — секция потеряет
   desync и станет обычным туннелем (см. `docs/PLAN.md`, ловушка 13).
5. Участникам корзины («→ через desync», «→ через туннель») оставить условия
   с пустым списком `community_lists: []`, иначе симулятор считает их
   catch-all и они забирают весь трафик (ловушка 17).
6. Пути в `settings` (`rulesets_dir`, `cache_path`) указывают в `/tmp` —
   это экономит 128 МБ NAND роутера, но после ребута списки обновляются заново.

Подробности и обоснования — в `docs/PLAN.md`.
