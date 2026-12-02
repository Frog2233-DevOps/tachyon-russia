# Публикация репозитория

Пока в репозитории нет удалённого origin. Создать его можно вручную или
одной командой с токеном — на выбор пользователя.

## Вариант 1. Через GitHub CLI

```sh
gh auth login
gh repo create tachyon-russia --private --description "Схема маршрутизации Tachyon 2.0 под Россию" --source . --remote origin --push
```

## Вариант 2. Через веб-интерфейс

1. Открыть `https://github.com/new`, имя репозитория — например `tachyon-russia`.
2. **Не** ставить галочки «Add a README», «Add .gitignore», «Choose a license» —
   репозиторий уже инициализирован локально.
3. Создать пустой репозиторий, затем:

```sh
git remote add origin git@github.com:<твой-логин>/tachyon-russia.git
git push -u origin main
git push -u origin dev
```

## Идентичность автора

Перед первым push выставь своё имя и почту (иначе коммит уйдёт
от служебного `tachyon-russia <tachyon-russia@localhost>`):

```sh
git config user.name "Твоё Имя"
git config user.email "твой@email"
```

## Порядок веток

| Ветка | Назначение | Правило |
|---|---|---|
| `main` | стабильная схема | сюда попадает только то, что проверено на живом железе |
| `dev` | рабочая ветка | все правки сюда; merge `dev` → `main` — после проверки на роутере |

```sh
#典型 цикл работы
git checkout dev
# ... правки ...
python3 scripts/make_config.py
TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh
git commit -am "правка схемы"
git checkout main && git merge dev   # только после проверки на железе
```

## Что не должно попадать в репозиторий

- Реальные ключи и ссылки подписки: в `config/tachyon.json` лежат
  тестовые `vless://` ссылки-заглушки. Перед боевым применением подставка
  свою подписку, но **не коммить** её: держи её в `/etc/tachyon/tachyon.json`
  на роутере или в локальном untracked-файле.
- `admin_pass_hash`, `admin_pass_salt`, `session_secret` — генерируются
  на роутере при первом запуске.
