# Tachyon 2.0 — схема маршрутизации под российский трафик

Готовая схема маршрутизации для [Tachyon 2.0](https://github.com/Dushnilin/tachyon)
на роутерах с OpenWrt. Трафик разложен по трём слоям:

| Слой | Для чего | Как работает |
|---|---|---|
| **Туннель** | YouTube, Discord, Telegram, ИИ, Roblox, игры, медиа, трекеры | через ноды подписки, выбор ноды настраивается по корзинам |
| **Обход DPI (desync)** | заблокированные CDN | модификация TCP/TLS-рукопожатия, прокси-сервер не нужен |
| **Напрямую (bypass)** | российские сайты, пиры торрентов | мимо ядра и мимо прокси, домашний IP |

Всё, что не попало ни в один список, уходит **напрямую**: catch-all-секции нет,
`route.final = direct`, а DNS выдаёт такие домены реальными IP, не fake-IP.

Проверено компилятором tachyon 2.0.2-beta.1 (ядро tachyon-core 0.7.4): 12 секций, 11 условий,
9 балансировщиков, 3 группы нод, 35 правил маршрутизации, 48 исходящих,
22 DNS-правила, 148 строк nftables.

## Быстрый старт

1. Поставить сам Tachyon — по [официальной инструкции](https://github.com/Dushnilin/tachyon/blob/main/docs/ru/01-installation.md):

   ```sh
   sh -c "$(curl -fsSL https://raw.githubusercontent.com/Dushnilin/tachyon/main/install.sh)" -- -y --platform openwrt
   ```

2. Положить схему **на роутере** — одной командой, без переноса файлов с компьютера:

   ```sh
   wget -O - https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/scripts/install-router.sh | sh
   ```

   Скрипт переберёт зеркала (``raw.githubusercontent.com``), сохранит резервную копию
   текущего конфига и применит схему.

   **Подписка при этом не теряется:** скрипт импортирует схему как *профиль*
   (``scope=template``) через API панели — панель меняет секции, группы,
   балансировщики и условия, но оставляет твои источники и ноды. Если API панели
   недоступен, скрипт откатывается на запись файла и предупреждает, что подписку
   надо будет добавить заново.

Если репозиторий **приватный**, анонимный запрос к ``raw.githubusercontent.com``
получит 404 — тогда передайте токен:

   ```sh
   TOKEN=<token> sh -c "$(wget -qO- 'https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/refs/heads/dev/scripts/install-router.sh?token=<token>')"
   ```

Полная инструкция — установка, требования к памяти, переезд с OpenClash, откат —
в [docs/INSTALL.md](docs/INSTALL.md).

## Что внутри

| Путь | Что это |
|---|---|
| `config/tachyon.json` | конфиг Tachyon (store-формат): 12 секций, 11 условий, 9 балансировщиков, 3 группы нод |
| `config/tachyon-profile.json` | тот же конфиг в формате профиля панели — импорт сохраняет подписку |
| `scripts/make_config.py` | генератор конфига и профиля. Правь его, а не JSON руками |
| `scripts/install-router.sh` | установка схемы на роутер прямо с GitHub (wget/curl) |
| `scripts/routing_map.py` | генератор карты маршрутизации |
| `scripts/check_config.py` | структурная проверка конфига без бинарника (работает в CI) |
| `scripts/check_lists.py` | сверка списков с каталогом tachyon-lists (ловит переименования) |
| `scripts/verify.sh` | полная проверка: генерация → компиляция → сверка с эталоном → домены |
| `docs/INSTALL.md` | установка на OpenWrt, бюджет флеша, переезд с OpenClash |
| `docs/OPENCLASH-COMPARISON.md` | перенос правил OpenClash на секции Tachyon |
| `docs/PLAN.md` | проектные решения и найденные грабли Tachyon 2.0 |
| `docs/ROUTING-MAP.md` | карта маршрутизации: что куда уходит |
| `checks/` | эталоны: скомпилированный конфиг ядра и правила nftables |

## Схема: 12 корзин

Корзина = секция маршрута. Группировка не по сервису, а по **одинаковым требованиям**
(действие × режим выбора × набор стран). Порядок в таблице = порядок в конфиге:
первое совпадение выигрывает.

| # | Корзина | Действие | Режимы выбора | Пул по умолчанию |
|---|---|---|---|---|
| 1 | Россия | напрямую | — | — |
| 2 | BitTorrent — пиры | напрямую | — | — |
| 3 | Реклама и телеметрия | блок | — | — |
| 4 | Discord — голос и видео | туннель | stability / manual / fastest | все, кроме LTE и РФ |
| 5 | Discord — канал | туннель | stability / fastest / manual | все, кроме LTE и РФ |
| 6 | YouTube и Twitch | туннель | stability / fastest / manual (по умолчанию fastest) | все, кроме LTE и РФ |
| 7 | Аккаунтные (ИИ, Roblox, Telegram) | туннель | sticky NL+SE / NL / SE / все / stability / fastest / manual | NL + SE |
| 8 | Игры | туннель | sticky NL+SE / NL / SE / все / manual | NL + SE |
| 9 | Медиа | туннель | stability / fastest / manual | все, кроме LTE и РФ |
| 10 | 18+ и аниме | туннель | stability NL+SE / stability / manual | NL + SE |
| 11 | Трекеры | туннель | fastest NL / fastest / manual | NL |
| 12 | Заблокированные CDN | **desync** | пресет `auto` | — |

Почему в корзинах нет desync: desync-секция теряет desync, если задать ей
`outbound_group_refs`, а в group-корзине («сначала desync, потом туннель»)
выбор варианта приходится делать руками. Через туннель те же сервисы работают
предсказуемее, поэтому desync оставлен там, где он действительно нужен, —
у заблокированных CDN.

## Группы нод

| Группа | Что внутри | Фильтр |
|---|---|---|
| `grp_nl` | Нидерланды, без мостов, LTE и РФ | `include_country_flags: ["NL"]`, `exclude_country_flags: ["RU"]` |
| `grp_se` | Швеция, без мостов, LTE и РФ | `include_country_flags: ["SE"]`, `exclude_country_flags: ["RU"]` |
| `grp_all` | **все серверы подписки, кроме LTE и РФ** | `exclude_country_flags: ["RU"]` + исключение по имени |

`grp_all` подключена ко всем корзинам — в каждой есть вариант «все серверы».
Умолчания при этом страновые: NL+SE для аккаунтных сервисов и игр, NL для трекеров.

Страна ноды определяется по **эмодзи-флагу в имени** (`detect_country_code` в ядре
Tachyon), поэтому российские серверы отсекаются флагом `exclude_country_flags`.
LTE отсекается дважды: на входе источника (до проверок доступности) и по имени
в группах.

## Как адаптировать под свою подписку

```sh
# 1. Положить свои ссылки в subscription.txt (одна vless://... в строке)
# 2. Сгенерировать конфиг и профиль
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

# списки в каталоге tachyon-lists: нужен интернет
python3 scripts/check_lists.py

# полная проверка: нужен бинарник tachyon
TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh
```

`verify.sh` делает восемь шагов: генерация → компиляция `compile_config`/`compile_nft` →
валидация `config_plan` → побайтовая сверка с эталонами в `checks/` → структурные
проверки → сверка списков с каталогом tachyon-lists → прогон контрольных доменов
через `route_explain` → сверка карты маршрутизации.

> `check_lists.py` ходит в каталог [tachyon-lists](https://github.com/Dushnilin/tachyon-lists)
> и проверяет, что каждый список из конфига существует. Так ловится переименование
> списка: правило в конфиге создаётся, а файл не скачивается — домены молча
> уходят мимо корзины.

## Ветки

| Ветка | Что в ней |
|---|---|
| `main` | стабильная схема; пополняется только после проверки на живом роутере |
| `dev` | текущая работа; все правки сюда, merge `dev` → `main` — после проверки на железе |

CI на каждое пуш проверяет генерацию, структуру конфига и актуальность карты.

## Известные нюансы Tachyon 2.0

Коротко (подробности — в [docs/PLAN.md](docs/PLAN.md)):

- desync-секция **теряет desync**, если задать ей `outbound_group_refs`;
- импорт store-JSON (`config/tachyon.json`) **затирает подписку** — импортируй профиль
  (`config/tachyon-profile.json`) или ставь схему через панель;
- список из tachyon-lists могут **переименовать** (`soundcloud` → `soundcloud_music`), старое имя
  молча даёт 404 — проверяй списки скриптом;
- секция без условий считается catch-all и забирает весь трафик;
- `route_explain` — симулятор, истина для списков — `POST /tachyon/route-check`;
- движок разворачивает стор13 КБ → 168 КБ, развёрнутый файл не коммитить.
