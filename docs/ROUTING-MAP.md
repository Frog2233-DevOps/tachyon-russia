# Карта маршрутизации

Сгенерировано `scripts/routing_map.py` из `config/tachyon.json` и скомпилированного
конфига ядра. Правь конфиг и перегенерируй — карта пересчитается сама.

- секций: 12
- условий: 11
- групп нод: 3
- балансировщиков: 9

## 1. Группы нод → куда уходит трафик

### `grp_nl` — Нидерланды (без LTE)

Фильтр: filter_mode: `mixed` · страны: NL · исключить страны: RU · исключить по имени: `(?i)bridge|мост|relay|lte|4g|mobile`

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
- условие `c_games` (Игры): списки: blizzard, riot, gog
- при отказе нод: `direct`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_manual`
- по умолчанию: `bal-sec_games-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_games", "rule_set": ["trs-blizzard", "trs-riot", "trs-gog"]}`

**→ секция `sec_adult` — «18+ и аниме»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_adult` (18+ и аниме): списки: hdrezka, anime
- при отказе нод: `direct`
- режимы выбора: `bal_stability_nlse`, `bal_stability`, `bal_manual`
- по умолчанию: `bal-sec_adult-bal_stability`
  - `bal_stability_nlse` (Stability NL+SE, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_adult", "rule_set": ["trs-hdrezka", "trs-anime"]}`

**→ секция `sec_track` — «Трекеры»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_track` (Трекеры): списки: rutracker_lampa
- при отказе нод: `direct`
- режимы выбора: `bal_fastest_nl`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_track-bal_fastest`
  - `bal_fastest_nl` (Fastest NL, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_fastest` (Fastest, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_track", "rule_set": ["trs-rutracker_lampa"]}`

### `grp_se` — Швеция (без LTE)

Фильтр: filter_mode: `mixed` · страны: SE · исключить страны: RU · исключить по имени: `(?i)bridge|мост|relay|lte|4g|mobile`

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
- условие `c_games` (Игры): списки: blizzard, riot, gog
- при отказе нод: `direct`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_manual`
- по умолчанию: `bal-sec_games-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_games", "rule_set": ["trs-blizzard", "trs-riot", "trs-gog"]}`

**→ секция `sec_adult` — «18+ и аниме»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_adult` (18+ и аниме): списки: hdrezka, anime
- при отказе нод: `direct`
- режимы выбора: `bal_stability_nlse`, `bal_stability`, `bal_manual`
- по умолчанию: `bal-sec_adult-bal_stability`
  - `bal_stability_nlse` (Stability NL+SE, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_adult", "rule_set": ["trs-hdrezka", "trs-anime"]}`

### `grp_all` — Все серверы (без LTE и РФ)

Фильтр: filter_mode: `mixed` · исключить страны: RU · исключить по имени: `(?i)lte|4g|mobile`

**→ секция `sec_disc_udp` — «Discord — голос и видео»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_disc_udp` (Discord UDP): протокол L4: udp; порты: 19294-19344, 50000-50100
- при отказе нод: `keep`
- режимы выбора: `bal_stability`, `bal_manual`, `bal_fastest`
- по умолчанию: `bal-sec_disc_udp-bal_stability`
  - `bal_stability` (Stability, stability): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_fastest` (Fastest, least_test): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"network": "udp", "outbound": "sel-sec_disc_udp", "port_range": ["19294:19344", "50000:50100"]}`

**→ секция `sec_disc` — «Discord — канал»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_disc` (Discord): списки: discord
- при отказе нод: `keep`
- режимы выбора: `bal_stability`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_disc-bal_stability`
  - `bal_stability` (Stability, stability): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_fastest` (Fastest, least_test): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"domain": ["media.discordapp.net", "images-ext-1.discordapp.net", "images-ext-2.discordapp.net", "cdn.discordapp.com", "discordapp.com"], "outbound": "sel-sec_disc"}`
- правило ядра: `{"ip_cidr": ["162.159.135.232/32", "162.159.136.232/32", "162.159.137.232/32", "162.159.135.233/32", "162.159.134.233/32"], "outbound": "sel-sec_disc"}`
- правило ядра: `{"outbound": "sel-sec_disc", "rule_set": ["trs-discord"]}`
- правило ядра: `{"ip_cidr": ["162.159.128.0/20"], "outbound": "sel-sec_disc"}`
- правило ядра: `{"ip_cidr": ["104.16.0.0/12", "162.158.0.0/15", "172.64.0.0/13"], "network": "udp", "outbound": "sel-sec_disc", "port_range": ["443:443", "5000:5020", "3478:3478", "19294:19344", "50000:65535"]}`
- правило ядра: `{"ip_cidr": ["104.16.0.0/12", "162.158.0.0/15", "172.64.0.0/13"], "network": "tcp", "outbound": "sel-sec_disc", "port_range": ["443:443", "1080:1080", "2053:2053", "2083:2083", "2087:2087", "2096:2096", "8443:8443"]}`

**→ секция `sec_yt_tw` — «YouTube и Twitch»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_yt_tw` (YouTube + Twitch): списки: youtube, youtube_images, twitch, twitch_ads
- при отказе нод: `keep`
- режимы выбора: `bal_stability`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_yt_tw-bal_fastest`
  - `bal_stability` (Stability, stability): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_fastest` (Fastest, least_test): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_yt_tw", "rule_set": ["trs-youtube", "trs-youtube_images", "trs-twitch", "trs-twitch_ads"]}`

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
- условие `c_games` (Игры): списки: blizzard, riot, gog
- при отказе нод: `direct`
- режимы выбора: `bal_sticky_nlse`, `bal_sticky_nl`, `bal_sticky_se`, `bal_sticky`, `bal_manual`
- по умолчанию: `bal-sec_games-bal_sticky_nlse`
  - `bal_sticky_nlse` (Sticky NL+SE, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_sticky_nl` (Sticky только NL, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_sticky_se` (Sticky только SE, sticky): 🇸🇪 Stockholm 01
  - `bal_sticky` (Sticky по домену, sticky): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_games", "rule_set": ["trs-blizzard", "trs-riot", "trs-gog"]}`

**→ секция `sec_media` — «Медиа»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_media` (Медиа): списки: spotify, soundcloud_music, netflix, podcasts_radio
- при отказе нод: `direct`
- режимы выбора: `bal_stability`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_media-bal_stability`
  - `bal_stability` (Stability, stability): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_fastest` (Fastest, least_test): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_media", "rule_set": ["trs-spotify", "trs-soundcloud_music", "trs-netflix", "trs-podcasts_radio"]}`

**→ секция `sec_adult` — «18+ и аниме»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_adult` (18+ и аниме): списки: hdrezka, anime
- при отказе нод: `direct`
- режимы выбора: `bal_stability_nlse`, `bal_stability`, `bal_manual`
- по умолчанию: `bal-sec_adult-bal_stability`
  - `bal_stability_nlse` (Stability NL+SE, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01
  - `bal_stability` (Stability, stability): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇸🇪 Stockholm 01, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_adult", "rule_set": ["trs-hdrezka", "trs-anime"]}`

**→ секция `sec_track` — «Трекеры»**

- действие: `connection` — через прокси-ноды (туннель)
- условие `c_track` (Трекеры): списки: rutracker_lampa
- при отказе нод: `direct`
- режимы выбора: `bal_fastest_nl`, `bal_fastest`, `bal_manual`
- по умолчанию: `bal-sec_track-bal_fastest`
  - `bal_fastest_nl` (Fastest NL, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02
  - `bal_fastest` (Fastest, least_test): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01
  - `bal_manual` (Ручной выбор, selector): 🇳🇱 Amsterdam 01, 🇳🇱 Amsterdam 02, 🇫🇮 Helsinki 01, 🇫🇮 Helsinki 02, 🇸🇪 Stockholm 01, 🇩🇪 Frankfurt 01

- правило ядра: `{"outbound": "sel-sec_track", "rule_set": ["trs-rutracker_lampa"]}`

## 2. Секции без групп нод (направление задано напрямую)

| Секция | Действие | Что ловит | Куда |
|---|---|---|---|
| `sec_ru` «Россия» | `bypass` | ru_domains, ru_whitelist | напрямую (bypass), мимо ядра |
| `sec_torrent` «BitTorrent — пиры» | `bypass` | протокол bittorrent | напрямую (bypass), мимо ядра |
| `sec_ads` «Реклама и телеметрия» | `block` | ads_hagezi_pro, telemetry_mobile_block | заблокировать |
| `sec_cdn` «Заблокированные CDN» | `desync` | cloudflare, cloudfront, fastly | обход DPI (desync), без прокси-сервера |

## 3. Обратная карта: нода → секции

| Нода | Через какие секции уходит |
|---|---|
| 🇩🇪 Frankfurt 01 | `sec_acct` «Аккаунтные» (connection); `sec_adult` «18+ и аниме» (connection); `sec_disc` «Discord — канал» (connection); `sec_disc_udp` «Discord — голос и видео» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection); `sec_yt_tw` «YouTube и Twitch» (connection) |
| 🇫🇮 Helsinki 01 | `sec_acct` «Аккаунтные» (connection); `sec_adult` «18+ и аниме» (connection); `sec_disc` «Discord — канал» (connection); `sec_disc_udp` «Discord — голос и видео» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection); `sec_yt_tw` «YouTube и Twitch» (connection) |
| 🇫🇮 Helsinki 02 | `sec_acct` «Аккаунтные» (connection); `sec_adult` «18+ и аниме» (connection); `sec_disc` «Discord — канал» (connection); `sec_disc_udp` «Discord — голос и видео» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection); `sec_yt_tw` «YouTube и Twitch» (connection) |
| 🇳🇱 Amsterdam 01 | `sec_acct` «Аккаунтные» (connection); `sec_adult` «18+ и аниме» (connection); `sec_disc` «Discord — канал» (connection); `sec_disc_udp` «Discord — голос и видео» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection); `sec_yt_tw` «YouTube и Twitch» (connection) |
| 🇳🇱 Amsterdam 02 | `sec_acct` «Аккаунтные» (connection); `sec_adult` «18+ и аниме» (connection); `sec_disc` «Discord — канал» (connection); `sec_disc_udp` «Discord — голос и видео» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection); `sec_yt_tw` «YouTube и Twitch» (connection) |
| 🇸🇪 Stockholm 01 | `sec_acct` «Аккаунтные» (connection); `sec_adult` «18+ и аниме» (connection); `sec_disc` «Discord — канал» (connection); `sec_disc_udp` «Discord — голос и видео» (connection); `sec_games` «Игры» (connection); `sec_media` «Медиа» (connection); `sec_track` «Трекеры» (connection); `sec_yt_tw` «YouTube и Twitch» (connection) |

Группы пересекаются: одна нода может уйти в несколько секций сразу — это
нормально, секции различаются условиями, а не составом пула.

## 4. Итог: что куда уходит

- **блокировка**: `sec_ads` «Реклама и телеметрия»
- **напрямую (bypass)**: `sec_ru` «Россия», `sec_torrent` «BitTorrent — пиры»
- **обход DPI (desync)**: `sec_cdn` «Заблокированные CDN»
- **туннель через ноды**: `sec_disc_udp` «Discord — голос и видео», `sec_disc` «Discord — канал», `sec_yt_tw` «YouTube и Twitch», `sec_acct` «Аккаунтные», `sec_games` «Игры», `sec_media` «Медиа», `sec_adult` «18+ и аниме», `sec_track` «Трекеры»

