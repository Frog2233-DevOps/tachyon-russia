#!/usr/bin/env python3
"""Схема маршрутизации Tachyon 2.0: 12 корзин для российского трафика.

Генерирует tachyon.json по схеме ниже. В репозитории лежит демонстрационный
вариант с тестовыми нодами; свою подписку можно подставить на лету:

    python3 scripts/make_config.py --links-file subscription.txt

Списки — настоящие имена из каталога tachyon-lists
(https://github.com/Dushnilin/tachyon-lists).

Порядок секций = порядок приоритета: первое совпадение выигрывает.
Секции, которые ловят трафик «по спискам», идут раньше общих.
"""
import argparse, json, os, urllib.parse, pathlib

REALITY_PK = "AAECAwQFBgcICQoLDA0ODxAREhMUFRYXGBkaGxwdHh8"


def vless(name, host):
    tag = urllib.parse.quote(name, safe="")
    return (f"vless://11111111-2222-3333-4444-555555555555@{host}:443"
            f"?encryption=none&security=reality&pbk={REALITY_PK}&sid=0000"
            f"&sni=example.com&type=grpc&serviceName=grpc#" + tag)


NODES = [
    ("🇫🇮 Helsinki 01", "fi1.example.com"),
    ("🇫🇮 Helsinki 02", "fi2.example.com"),
    ("🇳🇱 Amsterdam 01", "nl1.example.com"),
    ("🇳🇱 Amsterdam 02", "nl2.example.com"),
    ("🇸🇪 Stockholm 01", "se1.example.com"),
    ("🇩🇪 Frankfurt 01", "de1.example.com"),
]
links = [vless(n, h) for n, h in NODES]

# Ловушка 20: (?i) в шаблоне можно указывать ТОЛЬКО ОДИН раз, в начале.
# Два флага подряд делают regex невалидным — и exclude_name_regex молча
# игнорируется: в группу попадают ноды, которые должны были отсеяться.
# Проверено на бинарнике: "(?i)bridge|...( (?i)lte...)" -> мост остался в группе.
LTE_RE = "(?i)lte|4g|mobile"
COUNTRY_EXCLUDE_RE = "(?i)bridge|мост|relay|lte|4g|mobile"

# Общие параметры проверки доступности для urltest-балансировщиков.
HEALTH = {
    "active_check_interval": "15s",
    "check_timeout": "2s",
    "recovery_check_interval": "30s",
    "fastest_check_interval": "10m",
    "passive_check": True,
    "detect_server_country": True,
    "interrupt_exist_connections": False,
    "pick_fastest": False,
    "switch_to_faster_same_priority": False,
}

store = {
    "settings": {
        "config_version": "2.0.0",
        "listen_addr": "0.0.0.0",
        "listen_port": 1680,
        "web_base_path": "/",
        "admin_user": "admin",
        "admin_pass_hash": "",
        "admin_pass_salt": "",
        # Плейсхолдер. Установщик на роутере подменяет его случайным
        # значением, иначе сессии панели можно подделать.
        "session_secret": "0123456789abcdef0123456789abcdef",
        "core_bin_path": "/usr/bin/tachyon-core",
        "core_config_path": "/etc/tachyon-core/config.json",
        "cache_path": "/tmp/tachyon-core/cache.db",
        "rulesets_dir": "/tmp/tachyon-core/rulesets",
        "clash_api_addr": "127.0.0.1:9090",
        "clash_api_secret": "testsecret",
        "source_network_interfaces": ["br-lan"],
        "dns_servers": ["77.88.8.8", "77.88.8.1", "9.9.9.9"],
        "bootstrap_dns_servers": ["77.88.8.8", "1.1.1.1"],
        "proxy_mode": "tproxy",
        "selective_tproxy": True,
        "disable_quic": True,
        "disable_quic_mode": "tunneled",
        "dns_intercept_all": True,
        "dns_intercept_all_mode": "auto",
        "fakeip_enabled": True,
        "fakeip_inet4_range": "198.18.0.0/15",
        "dns_upstream_mode": "parallel",
        "dns_strategy": "prefer_ipv4",
        "enable_ipv6": False,
        "ipv6_leak_guard": True,
        # split: маршрутизация по спискам, без catch-all на весь трафик.
        # Всё, что не попало ни в один список, уходит напрямую (route.final).
        "routing_strategy": "split",
        "default_tunnel_section": "sec_acct",
        "section_failover_enabled": True,
        "section_failover_threshold": 3,
        "list_update_enabled": True,
        "emergency_direct_bypass": True,
        "tcp_bbr": True,
        "log_level": "warn",
        "lang": "ru",
        "lite_mode": True,
    },

    "outbound_sources": [
        {"id": "src_nodes", "enabled": True, "name": "Тестовая подписка",
         "source_type": "proxy_links", "proxy_links": links,
         "subscription_filter_exclude_keywords": ["LTE", "lte"],
         "filter_deny_regex": "(?i)lte"},
    ],

    # Группы нод: 2 страновых + 1 общая.
    # Страновые — страна без мостов и без LTE.
    # Общая — ВСЕ серверы подписки, кроме LTE (мосты и ноды без флага страны
    # остаются здесь; отдельной группы под мосты не делаем).
    # Российские ноды исключены из всех трёх групп (exclude_country_flags: RU):
    # страна определяется по флагу в имени ноды, поэтому 🇷🇺 Москва и прочие
    # РФ-серверы в туннель не попадают.
    "outbound_groups": [
        {"id": "grp_nl", "name": "Нидерланды (без LTE)", "enabled": True, "filter_mode": "mixed",
         "detect_server_country": True, "fail_policy": "last_alive",
         "include_country_flags": ["NL"], "exclude_country_flags": ["RU"],
         "exclude_name_regex": COUNTRY_EXCLUDE_RE},
        {"id": "grp_se", "name": "Швеция (без LTE)", "enabled": True, "filter_mode": "mixed",
         "detect_server_country": True, "fail_policy": "last_alive",
         "include_country_flags": ["SE"], "exclude_country_flags": ["RU"],
         "exclude_name_regex": COUNTRY_EXCLUDE_RE},
        {"id": "grp_all", "name": "Все серверы (без LTE и РФ)", "enabled": True, "filter_mode": "mixed",
         "detect_server_country": True, "fail_policy": "last_alive",
         "exclude_country_flags": ["RU"], "exclude_name_regex": LTE_RE},
    ],

    # Балансировщики: у каждого свой фильтр по странам.
    # «Аккаунтные» и «Игры»: sticky по умолчанию (NL+SE), плюс отдельные
    # sticky на каждую страну, общий fastest и общий manual.
    "balancers": [
        {"id": "bal_sticky", "name": "Sticky по домену", "enabled": True,
         "balancer_type": "urltest", "mode": "sticky", "sticky_hash": "domain",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50, **HEALTH},
        {"id": "bal_sticky_nl", "name": "Sticky только NL", "enabled": True,
         "balancer_type": "urltest", "mode": "sticky", "sticky_hash": "domain",
         "include_country_flags": ["NL"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50, **HEALTH},
        {"id": "bal_sticky_se", "name": "Sticky только SE", "enabled": True,
         "balancer_type": "urltest", "mode": "sticky", "sticky_hash": "domain",
         "include_country_flags": ["SE"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50, **HEALTH},
        # Умолчания, ограниченные странами. Нужны, потому что grp_all добавлен
        # в каждую корзину: без них пул по умолчанию стал бы "все серверы",
        # а раньше для «Аккаунтных» было NL+SE, для «Трекеров» — NL.
        {"id": "bal_sticky_nlse", "name": "Sticky NL+SE", "enabled": True,
         "balancer_type": "urltest", "mode": "sticky", "sticky_hash": "domain",
         "include_country_flags": ["NL", "SE"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50, **HEALTH},
        {"id": "bal_stability_nlse", "name": "Stability NL+SE", "enabled": True,
         "balancer_type": "urltest", "mode": "stability",
         "include_country_flags": ["NL", "SE"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 80, **HEALTH},
        {"id": "bal_fastest_nl", "name": "Fastest NL", "enabled": True,
         "balancer_type": "urltest", "mode": "least_test",
         "include_country_flags": ["NL"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50, **HEALTH},
        {"id": "bal_stability", "name": "Stability", "enabled": True,
         "balancer_type": "urltest", "mode": "stability",
         "multi_url_strategy": "worst_case", "idle_timeout": "30m",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 80, **HEALTH},
        {"id": "bal_fastest", "name": "Fastest", "enabled": True,
         "balancer_type": "urltest", "mode": "least_test",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50, **HEALTH},
        {"id": "bal_manual", "name": "Ручной выбор", "enabled": True,
         "balancer_type": "selector",
         "testing_url": "https://www.gstatic.com/generate_204",
         "check_interval": 180, "tolerance": 50, **HEALTH},
    ],

    "conditions": [
        {"id": "c_disc_udp", "name": "Discord UDP", "condition_type": "atomic",
         "community_subnets": True, "l4_proto": "udp",
         "ports": ["19294-19344", "50000-50100"]},
        {"id": "c_disc", "name": "Discord", "condition_type": "atomic",
         "community_subnets": True, "community_lists": ["discord"]},
        {"id": "c_yt_tw", "name": "YouTube + Twitch", "condition_type": "atomic",
         "community_subnets": True,
         "community_lists": ["youtube", "youtube_images", "twitch", "twitch_ads"]},
        {"id": "c_acct", "name": "Аккаунтные", "condition_type": "atomic",
         "community_subnets": True, "community_lists": ["ai_all", "roblox", "telegram"]},
        {"id": "c_games", "name": "Игры", "condition_type": "atomic",
         "community_subnets": True, "community_lists": ["blizzard", "riot", "gog"]},
        # soundcloud_music, а не soundcloud: список переименован в
        # tachyon-lists (коммит 9e27e5e, 2026-11-01), старого имени больше нет.
        {"id": "c_media", "name": "Медиа", "condition_type": "atomic",
         "community_subnets": True,
         "community_lists": ["spotify", "soundcloud_music", "netflix", "podcasts_radio"]},
        {"id": "c_adult", "name": "18+ и аниме", "condition_type": "atomic",
         "community_subnets": True, "community_lists": ["hdrezka", "anime"]},
        {"id": "c_track", "name": "Трекеры", "condition_type": "atomic",
         "community_subnets": True, "community_lists": ["rutracker_lampa"]},
        {"id": "c_ru", "name": "Россия", "condition_type": "atomic",
         "community_subnets": True,
         "community_lists": ["ru_domains", "ru_whitelist"],
         # geoip_codes: "ru" добавляет маршрут по IP-гео РФ и DNS-правило для
         # зон .ru/.su/.xn--p1ai (реальные IP вместо fake-IP).
         "geoip_codes": ["ru"]},
        {"id": "c_cdn", "name": "Заблокированные CDN", "condition_type": "atomic",
         "community_subnets": True, "community_lists": ["cloudflare", "cloudfront", "fastly"]},
        {"id": "c_ads", "name": "Реклама", "condition_type": "atomic",
         "community_subnets": True,
         "community_lists": ["ads_hagezi_pro", "telemetry_mobile_block"]},
    ],

    "sections": [
        # 1. Россия — напрямую, мимо ядра.
        # Идёт первым: российские домены не должны попадать ни в один
        # прокси-список (многие CDN-списки пересекаются с RU-сервисами).
        {"id": "sec_ru", "label": "Россия", "enabled": True, "action": "bypass",
         "connection_type": "direct", "condition_refs": ["c_ru"]},
        # 2. BitTorrent — пиры напрямую (клиент/протокол, не список).
        {"id": "sec_torrent", "label": "BitTorrent — пиры", "enabled": True,
         "action": "bypass", "connection_type": "direct",
         "protocol": ["bittorrent"], "exclude_ports": ["22", "3389"]},
        # 3. Реклама и телеметрия — блок.
        {"id": "sec_ads", "label": "Реклама и телеметрия", "enabled": True,
         "action": "block", "connection_type": "block", "condition_refs": ["c_ads"]},
        # 4. Discord — голос и видео. UDP-порты 19294-19344 и 50000-50100,
        #    чтобы голос не уходил в текстовый канал.
        {"id": "sec_disc_udp", "label": "Discord — голос и видео", "enabled": True,
         "action": "connection", "connection_type": "proxy",
         "balancer_refs": ["bal_stability", "bal_manual", "bal_fastest"],
         "outbound_group_refs": ["grp_all"],
         "fail_policy": "keep", "condition_refs": ["c_disc_udp"]},
        # 5. Discord — канал. anycast_ip_overrides прибивают домены Discord
        #    к конкретным IP: Discord сам ходит по anycast, и без этого
        #    часть запросов уходит мимо туннеля.
        {"id": "sec_disc", "label": "Discord — канал", "enabled": True,
         "action": "connection", "connection_type": "proxy",
         "balancer_refs": ["bal_stability", "bal_fastest", "bal_manual"],
         "outbound_group_refs": ["grp_all"],
         "fail_policy": "keep",
         "anycast_ip_overrides": [
             "media.discordapp.net=162.159.135.232",
             "images-ext-1.discordapp.net=162.159.136.232",
             "images-ext-2.discordapp.net=162.159.137.232",
             "cdn.discordapp.com=162.159.135.233",
             "discordapp.com=162.159.134.233"],
         "condition_refs": ["c_disc"]},
        # 6. YouTube и Twitch — через туннель, по умолчанию самый быстрый.
        {"id": "sec_yt_tw", "label": "YouTube и Twitch", "enabled": True,
         "action": "connection", "connection_type": "proxy",
         "balancer_refs": ["bal_stability", "bal_fastest", "bal_manual"],
         "outbound_group_refs": ["grp_all"],
         "fail_policy": "keep",
         "active_selected_tag": "bal-sec_yt_tw-bal_fastest",
         "condition_refs": ["c_yt_tw"]},
        # 7. Аккаунтные — несколько авто-групп + один manual.
        #    fail_policy: block — сервисы с привязкой к аккаунту (AI, Roblox)
        #    не должны уходить в случайную точку.
        {"id": "sec_acct", "label": "Аккаунтные", "enabled": True,
         "action": "connection", "connection_type": "proxy",
         "balancer_refs": ["bal_sticky_nlse", "bal_sticky_nl", "bal_sticky_se", "bal_sticky",
                           "bal_stability", "bal_fastest", "bal_manual"],
         "outbound_group_refs": ["grp_nl", "grp_se", "grp_all"],
         "fail_policy": "block", "condition_refs": ["c_acct"]},
        # 8. Игры — sticky, те же страны; при отказе нод — напрямую
        #    (игра не должна отваливаться).
        {"id": "sec_games", "label": "Игры", "enabled": True,
         "action": "connection", "connection_type": "proxy",
         "balancer_refs": ["bal_sticky_nlse", "bal_sticky_nl", "bal_sticky_se", "bal_sticky",
                           "bal_manual"],
         "outbound_group_refs": ["grp_nl", "grp_se", "grp_all"],
         "fail_policy": "direct",
         "active_selected_tag": "bal-sec_games-bal_sticky_nlse",
         "condition_refs": ["c_games"]},
        # 9. Медиа — скорость важнее постоянного IP; пул — все серверы, кроме LTE.
        {"id": "sec_media", "label": "Медиа", "enabled": True,
         "action": "connection", "connection_type": "proxy",
         "balancer_refs": ["bal_stability", "bal_fastest", "bal_manual"],
         "outbound_group_refs": ["grp_all"],
         "fail_policy": "direct",
         "active_selected_tag": "bal-sec_media-bal_stability",
         "condition_refs": ["c_media"]},
        # 10. 18+ и аниме — туннель. Раньше здесь была корзина-группа с
        #     вариантом desync; desync убран, секция стала обычной корзиной.
        {"id": "sec_adult", "label": "18+ и аниме", "enabled": True,
         "action": "connection", "connection_type": "proxy",
         "balancer_refs": ["bal_stability_nlse", "bal_stability", "bal_manual"],
         "outbound_group_refs": ["grp_nl", "grp_se", "grp_all"],
         "fail_policy": "direct",
         "active_selected_tag": "bal-sec_adult-bal_stability",
         "condition_refs": ["c_adult"]},
        # 11. Трекеры — через NL, скорость не критична.
        {"id": "sec_track", "label": "Трекеры", "enabled": True,
         "action": "connection", "connection_type": "proxy",
         "balancer_refs": ["bal_fastest_nl", "bal_fastest", "bal_manual"],
         "outbound_group_refs": ["grp_nl", "grp_all"],
         "fail_policy": "direct",
         "active_selected_tag": "bal-sec_track-bal_fastest",
         "condition_refs": ["c_track"]},
        # 12. Заблокированные CDN — единственная desync-секция в схеме.
        #     cloudflare/cloudfront/fastly через desync: эти CDN режутся
        #     по DPI, а туннель для них не нужен.
        {"id": "sec_cdn", "label": "Заблокированные CDN", "enabled": True,
         "action": "desync", "connection_type": "desync", "desync_preset": "auto",
         "desync_auto_tune": True, "condition_refs": ["c_cdn"]},
    ],
}

ap = argparse.ArgumentParser(description="Генерация tachyon.json для схемы «12 корзин»")
ap.add_argument("-o", "--out", default=None,
                help="каталог для tachyon.json (по умолчанию <repo>/config)")
ap.add_argument("--links-file", default=None,
                help="файл со ссылками подписки (одна vless://... в строке, # — комментарий)")
ap.add_argument("--session-secret", default=None,
                help="session_secret для панели (по умолчанию плейсхолдер из репозитория)")
args = ap.parse_args()

if args.links_file:
    links = []
    for line in pathlib.Path(args.links_file).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            links.append(line)
    if not links:
        raise SystemExit("в %s не найдено ни одной ссылки" % args.links_file)
    for src in store["outbound_sources"]:
        if src.get("source_type") == "proxy_links":
            src["proxy_links"] = links
    print("ссылок из %s: %d" % (args.links_file, len(links)))

if args.session_secret:
    store["settings"]["session_secret"] = args.session_secret
    print("session_secret задан")

out = pathlib.Path(args.out) if args.out else pathlib.Path(__file__).resolve().parent.parent / "config"
out.mkdir(parents=True, exist_ok=True)
(out / "tachyon.json").write_text(json.dumps(store, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"конфиг: {out / 'tachyon.json'}")

# Профиль для импорта через панель (scope=template).
# Ключевое отличие от tachyon.json: при импорте профиля панель сохраняет
# источники и серверы пользователя, а секции/группы/балансировщики/условия
# заменяет целиком. Обычный импорт store-JSON затирает подписку.
profile = {
    "format": "tachyon-profile-v1",
    "engine": "tachyon-rs",
    "version": "2.0.2-beta.1",
    "scope": "template",
    "template": True,
    "name": "Схема маршрутизации (РФ)",
    "stamp": "",
    "created_at": 0,
    "counts": {
        "sections": len(store["sections"]),
        "servers": 0,
        "sources": len(store["outbound_sources"]),
        "balancers": len(store["balancers"]),
        "conditions": len(store["conditions"]),
        "files": 0,
    },
    "section_names": [s.get("label") or s["id"] for s in store["sections"]],
    "components": [],
    "store_data": store,
    "config_sections": {},
    "certs": {},
}
(out / "tachyon-profile.json").write_text(
    json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"профиль: {out / 'tachyon-profile.json'} (импорт через панель, подписка сохраняется)")
print(f"секций: {len(store['sections'])}, условий: {len(store['conditions'])}, "
      f"балансировщиков: {len(store['balancers'])}, групп: {len(store['outbound_groups'])}")