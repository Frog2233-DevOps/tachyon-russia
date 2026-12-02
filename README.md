# Tachyon 2.0 — схема маршрутизации под российский трафик

Готовая схема маршрутизации для [Tachyon 2.0](https://github.com/Dushnilin/tachyon)
на роутерах с OpenWrt. Трафик разложен по трём слоям:

| Слой | Для чего | Как работает |
|---|---|---|
| **Обход DPI (desync)** | YouTube, Discord, Twitch, заблокированные CDN | модификация TCP/TLS-рукопожатия, прокси-сервер не нужен |
| **Туннель** | ИИ, Roblox, Telegram, игры, медиа | через ноды подписки, выбор ноды настраивается по корзинам |
| **Напрямую (bypass)** | российские сайты, пиры торрентов | мимо ядра и мимо прокси, домашний IP |

Проверено компилятором `tachyon 2.0.0-rc.6`: 15 секций, 13 условий, 9 балансировщиков,
3 группы нод, 37 правил маршрутизации, 45 исходящих, 133 строки nftables.

## Быстрый старт

1. Поставить сам Tachyon — по [официальной инструкции](https://github.com/Dushnilin/tachyon/blob/2.0/docs/ru/01-installation.md).
2. Положить схему **на роутере** — одной командой, без переноса файлов с компьютера:

```sh
wget -O - https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/scripts/install-router.sh | sh
```

Скрипт переберёт зеркала (`raw.githubusercontent.com` из России бывает недоступен),
сохранит резервную копию текущего конфига, положит новый в `/etc/tachyon/tachyon.json`
и перезапустит сервис.

Если репозиторий **приватный**, анонимный запрос к `raw.githubusercontent.com`
получит 404 — тогда передайте токен:

```sh
TOKEN=<token> sh -c "$(wget -qO- 'https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/refs/heads/dev/scripts/install-router.sh?token=<token>')"
```

Полная инструкция — установка, требования к памяти, переезд с OpenClash, откат —
в [docs/INSTALL.md](docs/INSTALL.md).

## Что внутри

| Путь | Что это |
|---|---|
| `config/tachyon.json` | конфиг Tachyon: 15 секций, 13 условий, 9 балансировщиков, 3 группы нод |
| `scripts/make_config.py` | генератор конфига. Правь его, а не JSON руками |
| `scripts/install-router.sh` | установка схемы на роутер прямо с GitHub (wget/curl) |
| `scripts/routing_map.py` | генератор карты маршрутизации |
| `scripts/check_config.py` | структурная проверка конфига без бинарника (работает в CI) |
| `scripts/verify.sh` | полная проверка: генерация → компиляция → сверка с эталоном → домены |
| `docs/INSTALL.md` | установка на OpenWrt, бюджет флеша, переезд с OpenClash |
| `docs/OPENCLASH-COMPARISON.md` | перенос правил OpenClash на секции Tachyon |
| `docs/PLAN.md` | проектные решения и найденные грабли Tachyon 2.0 |
| `docs/ROUTING-MAP.md` | карта маршрутизации: что куда уходит |
| `checks/` | эталоны: скомпилированный конфиг ядра и правила nftables |

## Схема: 12 корзин

Корзина = секция маршрута. Группировка не по сервису, а по **одинаковым требованиям**
(действие × режим выбора × набор стран).

| # | Корзина | Действие | Режимы выбора | Пул по умолчанию |
|---|---|---|---|---|
| 1 | Discord — голос и видео | desync | `gt3` | — |
| 2 | Discord — канал | desync | `multi_disorder` | — |
| 3 | YouTube и Twitch | desync | `auto` | — |
| 4 | Аккаунтные (ИИ, Roblox, Telegram) | туннель | sticky NL+SE / NL / SE / все / stability / fastest / manual | NL + SE |
| 5 | Игры | туннель | sticky NL+SE / NL / SE / все / manual | NL + SE |
| 6 | Медиа | туннель | stability / fastest / manual | все, кроме LTE |
| 7 | 18+ и аниме | корзина-группа: desync ↔ туннель | desync / stability NL+SE / stability все | NL + SE |
| 8 | Трекеры | туннель | fastest NL / fastest все / manual | NL |
| 9 | Россия | напрямую | — | — |
| 10 | BitTorrent — пиры | напрямую | — | — |
| 11 | Заблокированные CDN | desync | `auto` | — |
| 12 | Всё остальное | туннель | stability / sticky / manual | все, кроме LTE |

## Группы нод

| Группа | Что внутри | Фильтр |
|---|---|---|
| `grp_nl` | Нидерланды, без мостов и LTE | `include_country_flags: ["NL"]` |
| `grp_se` | Швеция, без мостов и LTE | `include_country_flags: ["SE"]` |
| `grp_all` | **все серверы подписки, кроме LTE** | только исключение по имени |

`grp_all` подключена ко всем корзинам — в каждой есть вариант «все серверы».
Умолчания при этом страновые: NL+SE для аккаунтных сервисов и игр, NL для трекеров.
LTE отсекается дважды: на входе источника (до проверок доступности) и по имени в группах.

## Как адаптировать под свою подписку

```sh
# 1. Положить свои ссылки в subscription.txt (одна vless://... в строке)
# 2. Сгенерировать конфиг
python3 scripts/make_config.py --links-file subscription.txt --session-secret "$(head -c 32 /dev/urandom | base64)"

# 3. Перегенерировать карту маршрутизации
python3 scripts/routing_map.py > docs/ROUTING-MAP.md

# 4. Проверить
python3 scripts/check_config.py
TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh
```

`subscription.txt` в репозиторий не попадает (`.gitignore`). Дальше — два пути:

- **свой форк**: запушить свой конфиг в форк и развернуть его на роутере, указав
  `REPO_URL` (см. [docs/INSTALL.md](docs/INSTALL.md));
- **файл вручную**: залить `config/tachyon.json` на роутер любым способом — через
  панель Tachyon, через `scp` или через `curl` с ноутбука.

## Проверка

```sh
# структура: без бинарника, работает в CI
python3 scripts/check_config.py

# полная проверка: нужен бинарник tachyon
TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh
```

`verify.sh` делает семь шагов: генерация → компиляция `compile_config`/`compile_nft` →
валидация `config_plan` → побайтовая сверка с эталонами в `checks/` → структурные
проверки → прогон контрольных доменов через `route_explain` → сверка карты маршрутизации.

## Ветки

| Ветка | Что в ней |
|---|---|
| `main` | стабильная схема; пополняется только после проверки на живом роутере |
| `dev` | текущая работа; все правки сюда, merge `dev` → `main` — после проверки на железе |

CI на каждое пуш проверяет генерацию, структуру конфига и актуальность карты.

## Известные нюансы Tachyon 2.0

Коротко (подробности — в [docs/PLAN.md](docs/PLAN.md)):

- desync-секция **теряет desync**, если задать ей `outbound_group_refs`;
- `fallback_section` у балансировщика всегда идёт **последним** уровнем, поэтому
  «сначала desync, потом туннель» автоматически не выражается;
- секция без условий считается catch-all и забирает весь трафик — участникам корзин
  нужны условия с пустым `community_lists`;
- `route_explain` — симулятор, он матчит списки по встроенной эвристике (20 списков);
  настоящая проверка — `POST /tachyon/route-check` на живом ядре;
- в `exclude_name_regex` флаг `(?i)` можно указывать **только один раз** — иначе
  шаблон не компилируется, и исключение молча отключается;
- движок при загрузке разворачивает стор: файл из генератора 13 КБ, после первого
  запуска ~168 КБ. Развёрнутый файл обратно в репозиторий не коммитится.

## Лицензия

MIT — см. [LICENSE](LICENSE).
