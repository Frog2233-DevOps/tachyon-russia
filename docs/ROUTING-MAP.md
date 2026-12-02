# Карта маршрутизации

Сгенерировано `scripts/routing_map.py` из `config/tachyon.json` и скомпилированного
конфига ядра. Правь конфиг и перегенерируй — карта пересчитается сама.

- секций: 15
- условий: 13
- групп нод: 3
- балансировщиков: 9

## 1. Группы нод → куда уходит трафик

### `grp_nl` — Нидерланды (без LTE)

Фильтр: filter_mode: `mixed` · страны: NL · исключить по имени: `(?i)bridge|мост|relay|lte|4g|mobile`

**→ секция `sec_acct` — «Аккаунтные»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_acct` (Аккаунтные): списки: ai_all, roblox, telegram
- при отказе нод: `block`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_stability`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_acct-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_fastest` (Fastest, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"inbound": ["diag-proxy-in"], "outbound": "sel-sec_acct"}`
- правило ядра: `{"outbound": "sel-sec_acct", "rule_set": ["trs-ai_all", "trs-roblox", "trs-telegram"]}`
- правило ядра: `{"ip_cidr": ["5.28.192.0/18", "91.105.192.0/23", "91.108.4.0/22", "91.108.8.0/21", "91.108.16.0/21", "91.108.56.0/22", "95.161.64.0/20", "149.154.160.0/20", "185.76.151.0/24", "194.221.0.0/16"], "outbound": "sel-sec_acct"}`

**→ секция `sec_games` — «Игры»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_games` (Игры): списки: games_all, blizzard, riot, warthunder, gog
- при отказе нод: `direct`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_manual`
- по умолчанию: `bal-sec_games-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_games", "rule_set": ["trs-games_all", "trs-blizzard", "trs-riot", "trs-warthunder", "trs-gog"]}`

**→ секция `sec_adult_tun` — «  → через туннель»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_empty_t` ((служебное) туннель): (условие-пустышка: список маршрутизации берётся из корзины)
- при отказе нод: `direct`
- режимы выбора: `bal_stability_nlse`, `bal_stability`, `bal_manual`
- по умолчанию: `bal-sec_adult_tun-bal_stability_nlse`
  - `bal_stability_nlse` (Stability NL+SE, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01


**→ секция `sec_track` — «Трекеры»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_track` (Трекеры): списки: rutracker_lampa
- при отказе нод: `direct`
- режимы выбора: `bal_fastest_nl`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_track-bal_fastest_nl`
  - `bal_fastest_nl` (Fastest NL, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_fastest` (Fastest, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_track", "rule_set": ["trs-rutracker_lampa"]}`

### `grp_se` — Швеция (без LTE)

Фильтр: filter_mode: `mixed` · страны: SE · исключить по имени: `(?i)bridge|мост|relay|lte|4g|mobile`

**→ секция `sec_acct` — «Аккаунтные»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_acct` (Аккаунтные): списки: ai_all, roblox, telegram
- при отказе нод: `block`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_stability`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_acct-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_fastest` (Fastest, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"inbound": ["diag-proxy-in"], "outbound": "sel-sec_acct"}`
- правило ядра: `{"outbound": "sel-sec_acct", "rule_set": ["trs-ai_all", "trs-roblox", "trs-telegram"]}`
- правило ядра: `{"ip_cidr": ["5.28.192.0/18", "91.105.192.0/23", "91.108.4.0/22", "91.108.8.0/21", "91.108.16.0/21", "91.108.56.0/22", "95.161.64.0/20", "149.154.160.0/20", "185.76.151.0/24", "194.221.0.0/16"], "outbound": "sel-sec_acct"}`

**→ секция `sec_games` — «Игры»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_games` (Игры): списки: games_all, blizzard, riot, warthunder, gog
- при отказе нод: `direct`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_manual`
- по умолчанию: `bal-sec_games-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_games", "rule_set": ["trs-games_all", "trs-blizzard", "trs-riot", "trs-warthunder", "trs-gog"]}`

**→ секция `sec_adult_tun` — «  → через туннель»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_empty_t` ((служебное) туннель): (условие-пустышка: список маршрутизации берётся из корзины)
- при отказе нод: `direct`
- режимы выбора: `bal_stability_nlse`, `bal_stability`, `bal_manual`
- по умолчанию: `bal-sec_adult_tun-bal_stability_nlse`
  - `bal_stability_nlse` (Stability NL+SE, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01


### `grp_all` — Все серверы (без LTE)

Фильтр: filter_mode: `mixed` · исключить по имени: `(?i)lte|4g|mobile`

**→ секция `sec_acct` — «Аккаунтные»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_acct` (Аккаунтные): списки: ai_all, roblox, telegram
- при отказе нод: `block`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_stability`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_acct-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_fastest` (Fastest, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"inbound": ["diag-proxy-in"], "outbound": "sel-sec_acct"}`
- правило ядра: `{"outbound": "sel-sec_acct", "rule_set": ["trs-ai_all", "trs-roblox", "trs-telegram"]}`
- правило ядра: `{"ip_cidr": ["5.28.192.0/18", "91.105.192.0/23", "91.108.4.0/22", "91.108.8.0/21", "91.108.16.0/21", "91.108.56.0/22", "95.161.64.0/20", "149.154.160.0/20", "185.76.151.0/24", "194.221.0.0/16"], "outbound": "sel-sec_acct"}`

**→ секция `sec_games` — «Игры»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_games` (Игры): списки: games_all, blizzard, riot, warthunder, gog
- при отказе нод: `direct`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_manual`
- по умолчанию: `bal-sec_games-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_games", "rule_set": ["trs-games_all", "trs-blizzard", "trs-riot", "trs-warthunder", "trs-gog"]}`

**→ секция `sec_media` — «Медиа»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_media` (Медиа): списки: spotify, soundcloud, netflix, podcasts_radio
- при отказе нод: `direct`
- режимы выбора: `bal_stability`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_media-bal_stability`
  - `bal_stability` (Stability, stability): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_fastest` (Fastest, least_test): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_media", "rule_set": ["trs-spotify", "trs-soundcloud", "trs-netflix", "trs-podcasts_radio"]}`

**→ секция `sec_adult_tun` — «  → через туннель»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_empty_t` ((служебное) туннель): (условие-пустышка: список маршрутизации берётся из корзины)
- при отказе нод: `direct`
- режимы выбора: `bal_stability_nlse`, `bal_stability`, `bal_manual`
- по умолчанию: `bal-sec_adult_tun-bal_stability_nlse`
  - `bal_stability_nlse` (Stability NL+SE, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01


**→ секция `sec_track` — «Трекеры»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_track` (Трекеры): списки: rutracker_lampa
- при отказе нод: `direct`
- режимы выбора: `bal_fastest_nl`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_track-bal_fastest_nl`
  - `bal_fastest_nl` (Fastest NL, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_fastest` (Fastest, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_track", "rule_set": ["trs-rutracker_lampa"]}`

**→ секция `sec_all` — «Всё остальное»**

- действие: `connection` — через прокси-ноды (туннель)
- при отказе нод: `direct`
- **match_all** — ловит всё, что не поймали выше
- режимы выбора: `bal_stability`, `bal_sticky`, `bal_manual`
- по умолчанию: `bal-sec_all-bal_stability`
  - `bal_stability` (Stability, stability): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_sticky` (Sticky по домену, sticky): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_all"}`

## 2. Секции без групп нод (направление задано напрямую)

| Секция | Действие | Что ловит | Куда |
|---|---|---|---|
| `sec_disc_udp` «Discord — голос и видео» | `desync` | udp 19294-19344,50000-50100 | обход DPI (desync), без прокси-сервера |
| `sec_disc` «Discord — канал» | `desync` | discord | обход DPI (desync), без прокси-сервера |
| `sec_yt_tw` «YouTube и Twitch» | `desync` | youtube, youtube_images, twitch, twitch_ads | обход DPI (desync), без прокси-сервера |
| `sec_adult` «18+ и аниме» | `group` | hdrezka, anime | выбор вручную между вариантами корзины |
| `sec_adult_desync` «  → через desync» | `desync` | — | обход DPI (desync), без прокси-сервера |
| `sec_ru` «Россия» | `bypass` | ru_domains, russia_inside | напрямую (bypass), мимо ядра |
| `sec_torrent` «BitTorrent — пиры» | `bypass` | протокол bittorrent | напрямую (bypass), мимо ядра |
| `sec_cdn` «Заблокированные CDN» | `desync` | cloudflare, cloudfront, fastly | обход DPI (desync), без прокси-сервера |
| `sec_ads` «Реклама и телеметрия» | `block` | ads_hagezi_pro, telemetry_mobile_block | заблокировать |

## 3. Обратная карта: нода → секции

| Нода | Через какие секции уходит |
|---|---|
| 🇩🇪 Frankfurt 01 | `sec_acct` «Аккаунтные» (connection); `sec_adult_tun` «  → через туннель» (connection); `sec_all` «Всё остальное» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection) |
| 🇫🇮 Helsinki 01 | `sec_acct` «Аккаунтные» (connection); `sec_adult_tun` «  → через туннель» (connection); `sec_all` «Всё остальное» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection) |
| 🇫🇮 Helsinki 02 | `sec_acct` «Аккаунтные» (connection); `sec_adult_tun` «  → через туннель» (connection); `sec_all` «Всё остальное» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection) |
| 🇳🇱 Amsterdam 01 | `sec_acct` «Аккаунтные» (connection); `sec_adult_tun` «  → через туннель» (connection); `sec_all` «Всё остальное» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection) |
| 🇳🇱 Amsterdam 02 | `sec_acct` «Аккаунтные» (connection); `sec_adult_tun` «  → через туннель» (connection); `sec_all` «Всё остальное» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection) |
| 🇸🇪 Stockholm 01 | `sec_acct` «Аккаунтные» (connection); `sec_adult_tun` «  → через туннель» (connection); `sec_all` «Всё остальное» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection) |

Группы пересекаются: одна нода может уйти в несколько секций сразу — это
нормально, секции различаются условиями, а не составом пула.

## 4. Итог: что куда уходит

- **блокировка**: `sec_ads` «Реклама и телеметрия»
- **выбор вручную**: `sec_adult` «18+ и аниме»
- **напрямую (bypass)**: `sec_ru` «Россия», `sec_torrent` «BitTorrent — пиры»
- **обход DPI (desync)**: `sec_disc_udp` «Discord — голос и видео», `sec_disc` «Discord — канал», `sec_yt_tw` «YouTube и Twitch», `sec_adult_desync` «  → через desync», `sec_cdn` «Заблокированные CDN»
- **туннель через ноды**: `sec_acct` «Аккаунтные», `sec_games` «Игры», `sec_media` «Медиа», `sec_adult_tun` «  → через туннель», `sec_track` «Трекеры», `sec_all` «Всё остальное»

