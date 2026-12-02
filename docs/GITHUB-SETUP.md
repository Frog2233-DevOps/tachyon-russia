# Участие в проекте

## Правила веток

| Ветка | Что в ней | Правило |
|---|---|---|
| `main` | стабильная схема | сюда попадает только то, что проверено на живом роутере |
| `dev` | текущая работа | все правки сюда; merge `dev` → `main` — после проверки на железе |

## CI

На каждый пуш в `main` и `dev` и на каждый pull request запускается
`.github/workflows/verify.yml`:

1. сгенерированный конфиг совпадает с закоммиченным `config/tachyon.json`;
2. `scripts/check_config.py` — структурная проверка (порядок секций, desync-секции,
   участники корзин, ссылки, регулярки);
3. `docs/ROUTING-MAP.md` совпадает с картой, посчитанной из конфига.

CI не требует бинарника `tachyon` — только Python 3.11.

> Готовый CI лежит в файле `docs/ci-verify.yml` — его содержимое
> нужно положить в `.github/workflows/verify.yml`. Загрузить workflow-файл
> автоматически нельзя: у токена GitHub App нет scope `workflow`, а GitHub
> разрешает записывать workflow-файлы только таким токеном. Добавь вручную:
> **Settings -> Actions -> New workflow -> Create your own workflow**, вставь содержимое
> файла. Либо закоммить его обычным `git push` с токеном, у которого scope
> `workflow` есть.

## Как прислать изменение

1. Форкнуть репозиторий и создать ветку от `dev`.
2. Внести правки в `scripts/make_config.py` — JSON руками не правим.
3. Перегенерировать:

   ```sh
   python3 scripts/make_config.py --links-file subscription.txt
   python3 scripts/routing_map.py > docs/ROUTING-MAP.md
   ```

4. Проверить:

   ```sh
   python3 scripts/check_config.py
   TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh
   ```

5. Развернуть на роутере и проверить — см. [INSTALL.md](INSTALL.md).
6. Pull request в `dev`. Merge `dev` → `main` — после проверки на живом железе.

## Что нельзя коммитить

- `subscription.txt` и реальные ссылки подписки — в `.gitignore`;
- `admin_pass_hash`, `admin_pass_salt`, `session_secret` — в репозитории только
  плейсхолдеры, на роутере ставь свои (`--session-secret` в генераторе);
- развёрнутый стор: файл из генератора ~13 КБ, после первого запуска движка он
  разворачивается до ~168 КБ. Коммитится только выход генератора.

## Обновить схему на роутере

```sh
wget -O - https://raw.githubusercontent.com/Frog2233-DevOps/tachyon-russia/dev/scripts/install-router.sh | sh
```

Подробности — в [INSTALL.md](INSTALL.md).

## Структура

| Путь | Что это |
|---|---|
| `config/tachyon.json` | конфиг Tachyon (выход генератора) |
| `scripts/make_config.py` | генератор конфига |
| `scripts/install-router.sh` | развёртывание схемы на роутере |
| `scripts/routing_map.py` | генератор карты маршрутизации |
| `scripts/check_config.py` | структурная проверка без бинарника |
| `scripts/verify.sh` | полная проверка с бинарником tachyon |
| `docs/` | установка, сравнение с OpenClash, проектные решения, карта |
| `checks/` | эталоны: скомпилированный конфиг ядра и правила nftables |
