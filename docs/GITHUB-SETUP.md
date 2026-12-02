# Публикация репозитория

Репозиторий уже создан и залит:

- **URL:** https://github.com/Frog2233-DevOps/tachyon-russia
- **Видимость:** private (поменять на public: Settings -> Danger Zone, или по запросу)
- **Ветки:** `main` — базовая схема, `dev` — текущие правки v1/v2 + карта маршрутизации

## Что где лежит

| Ветка | Состояние | Когда в неё сливать |
|---|---|---|
| `main` | схема, проверенная компилятором tachyon 2.0.0-rc.6 | после проверки на живом роутере |
| `dev` | текущая работа: 3 группы нод, `grp_all` во всех корзинах, geoip-ru, sticky в «Всё остальное», карта маршрутизации | сюда идут все правки |

Правило прежнее: **`main` пополняется только тем, что проверено на живом железе.**

## Как залито и как обновлять

Заливка шла через GitHub API пофайлово (коннектор), поэтому история на GitHub
плоская — по коммиту на каждый файл. Локальная рабочая копия в песочнице хранит
осмысленную историю из пяти коммитов (`git log` в `/workspace/tachyon-russia-repo`).

Обновления в GitHub делаются тем же способом — через коннектор. Обычный
`git push` из песочницы не сработает: репозиторий private, а токена в
песочнице нет. Если у тебя на своей машине есть `gh` или токен — клонируй
и работай там:

```sh
git clone https://github.com/Frog2233-DevOps/tachyon-russia.git
cd tachyon-russia
git checkout dev
```

## Цикл работы

```sh
# 1. Правки в генераторе
vim scripts/make_config.py

# 2. Перегенерация и проверка
python3 scripts/make_config.py
python3 scripts/routing_map.py > docs/ROUTING-MAP.md
TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh

# 3. На роутере: положить config/tachyon.json в /etc/tachyon/ и перезапустить
#    scp config/tachyon.json root@192.168.1.1:/etc/tachyon/tachyon.json
#    ssh root@192.168.1.1 '/etc/init.d/tachyon restart'

# 4. Проверка на живом ядре
#    ssh root@192.168.1.1 'tachyon doctor'
#    curl -X POST http://192.168.1.1:1680/tachyon/route-check -d '{"domain":"api.openai.com"}'

# 5. Всё работает -> merge dev -> main
```

## Идентичность автора

Локальные коммиты в песочнице идут от служебного `tachyon-russia
<tachyon-russia@localhost>`. Перед своей работой выставь своё:

```sh
git config user.name "Твоё Имя"
git config user.email "твой@email"
```

## Что не должно попадать в репозиторий

- Реальные ключи и ссылки подписки: в `config/tachyon.json` лежат тестовые
  `vless://` заглушки. Боевую подписку держи только на роутере
  (`/etc/tachyon/tachyon.json`) или в локальном untracked-файле.
- `admin_pass_hash`, `admin_pass_salt`, `session_secret` — в репозитории
  только плейсхолдеры. На роутере панель на OpenWrt использует системные
  учётные данные (`panel_auth_mode` по умолчанию — `luci`), а `session_secret`
  замени на случайную строку.
