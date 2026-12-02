#!/usr/bin/env python3
"""Схема маршрутизации Tachyon 2.0: 12 корзин для российского трафика.

Генерирует tachyon.json по схеме ниже. В репозитории лежит демонстрационный
вариант с тестовыми нодами; свою подписку можно подставить на лету:

    python3 scripts/make_config.py --links-file subscription.txt

Списки — настоящие имена из каталога tachyon-lists.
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
BRIDGE_RE = "(?i)bridge|мост|relay"
COUNTRY_EXCLUDE_RE = "(?i)bridge|мост|relay|lte|4g|mobile"

store = {
    "settings": {
        "config_version": "2.0.0",
        "listen_addr": "0.0.0.0",
        "listen_port": 1680,
        "web_base_path": "/",
        "admin_user": "admin",
        "admin_pass_hash": "",
        "admin_pass_salt": "",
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
        "ipv6_leak_guard": True,
        "lite_mode": True,
    },

    "outbound_sources": [
        {"id": "src_nodes", "enabled": True, "name": "Тестовая подписка",
         "source_type": "proxy_links", "proxy_links": links, "detect_server_country": True,
         "subscription_filter_exclude_keywords": ["LTE", "lte"],
         "filter_deny_regex": "(?i)lte"},
    ],

    # Группы нод: 2 страновых + 1 общая.
    # Страновые — страна без мостов и без LTE.
    # Общая — ВСЕ серверы подписки, кроме LTE (мосты и ноды без флага страны
    # остаются здесь; отдельной группы под мосты не делаем).
    "outbound_groups": [
        {"id": "grp_nl", "name": "Нидерланды (без LTE)", "enabled": True, "filter_mode": "mixed",
         "include_country_flags": ["NL"], "exclude_name_regex": COUNTRY_EXCLUDE_RE},
        {"id": "grp_se", "name": "Швеция (без LTE)", "enabled": True, "filter_mode": "mixed",
         "include_country_flags": ["SE"], "exclude_name_regex": COUNTRY_EXCLUDE_RE},
        {"id": "grp_all", "name": "Все серверы (без LTE)", "enabled": True, "filter_mode": "mixed",
         "exclude_name_regex": LTE_RE},
    ],

    # Балансировщики: у каждого свой фильтр по странам.
    # «Аккаунтные»: sticky по умолчанию (по объединённому пулу NL+SE), плюс
    # отдельные sticky на каждую страну, общий fastest и общий manual.
    "balancers": [
        {"id": "bal_sticky", "name": "Sticky по домену", "enabled": True,
         "balancer_type": "urltest", "mode": "sticky", "sticky_hash": "domain",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50},
        {"id": "bal_sticky_nl", "name": "Sticky только NL", "enabled": True,
         "balancer_type": "urltest", "mode": "sticky", "sticky_hash": "domain",
         "include_country_flags": ["NL"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50},
        {"id": "bal_sticky_se", "name": "Sticky только SE", "enabled": True,
         "balancer_type": "urltest", "mode": "sticky", "sticky_hash": "domain",
         "include_country_flags": ["SE"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50},
        # Умолчания, ограниченные странами. Нужны, потому что grp_all добавлен
        # в каждую корзину: без них пул по умолчанию стал бы "все серверы",
        # а раньше для «Аккаунтных» было NL+SE, для «Трекеров» — NL.
        {"id": "bal_sticky_nlse", "name": "Sticky NL+SE", "enabled": True,
         "balancer_type": "urltest", "mode": "sticky", "sticky_hash": "domain",
         "include_country_flags": ["NL", "SE"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50},
        {"id": "bal_stability_nlse", "name": "Stability NL+SE", "enabled": True,
         "balancer_type": "urltest", "mode": "stability",
         "include_country_flags": ["NL", "SE"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 80},
        {"id": "bal_fastest_nl", "name": "Fastest NL", "enabled": True,
         "balancer_type": "urltest", "mode": "least_test",
         "include_country_flags": ["NL"], "filter_mode": "mixed",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50},
        {"id": "bal_stability", "name": "Stability", "enabled": True,
         "balancer_type": "urltest", "mode": "stability", "passive_check": True,
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 80},
        {"id": "bal_fastest", "name": "Fastest", "enabled": True,
         "balancer_type": "urltest", "mode": "least_test",
         "testing_url": "https://cp.cloudflare.com/generate_204",
         "check_interval": 180, "tolerance": 50},
        {"id": "bal_manual", "name": "Ручной выбор", "enabled": True,
         "balancer_type": "selector"},
    ],

    "conditions": [
        {"id": "c_disc_udp", "name": "Discord UDP", "condition_type": "atomic",
         "l4_proto": "udp", "ports": ["19294-19344", "50000-50100"]},
        {"id": "c_disc", "name": "Discord", "condition_type": "atomic",
         "community_lists": ["discord"]},
        {"id": "c_yt_tw", "name": "YouTube + Twitch", "condition_type": "atomic",
         "community_lists": ["youtube", "youtube_images", "twitch", "twitch_ads"]},
        {"id": "c_acct", "name": "Аккаунтные", "condition_type": "atomic",
         "community_lists": ["ai_all", "roblox", "telegram"]},
        {"id": "c_games", "name": "Игры", "condition_type": "atomic",
         "community_lists": ["games_all", "blizzard", "riot", "warthunder", "gog"]},
        {"id": "c_media", "name": "Медиа", "condition_type": "atomic",
         "community_lists": ["spotify", "soundcloud", "netflix", "podcasts_radio"]},
        {"id": "c_adult", "name": "18+ и аниме", "condition_type": "atomic",
         "community_lists": ["hdrezka", "anime"]},
        {"id": "c_track", "name": "Трекеры", "condition_type": "atomic",
         "community_lists": ["rutracker_lampa"]},
        {"id": "c_ru", "name": "Россия", "condition_type": "atomic",
         "community_lists": ["ru_domains", "russia_inside"],
         # geoip_codes: "ru" добавляет маршрут по IP-гео РФ и DNS-правило для
         # зон .ru/.su/.xn--p1ai (реальные IP вместо fake-IP).
         "geoip_codes": ["ru"]},
        {"id": "c_cdn", "name": "Заблокированные CDN", "condition_type": "atomic",
         "community_lists": ["cloudflare", "cloudfront", "fastly"]},
        {"id": "c_ads", "name": "Реклама", "condition_type": "atomic",
         "community_lists": ["ads_hagezi_pro", "telemetry_mobile_block"]},
        # Условия-пустышки для участников корзины. БЕЗ них route_explain считает
        # секцию без условий catch-all (diagnostics.rs: is_empty_catch_all) и
        # участник забирает весь трафик. С самими условиями правил в ядре не
        # добавляется, но симулятор перестаёт считать секцию catch-all.
        {"id": "c_empty_d", "name": "(служебное) desync", "condition_type": "atomic",
         "community_lists": []},
        {"id": "c_empty_t", "name": "(служебное) туннель", "condition_type": "atomic",
         "community_lists": []},
    ],

    "sections": [
        # 1. Discord — голос/видео (выше текстового)
        {"id": "sec_disc_udp", "label": "Discord — голос и видео", "enabled": True,
         "action": "desync", "connection_type": "desync", "desync_preset": "gt3",
         "condition_refs": ["c_disc_udp"]},
        # 2. Discord — текст
        {"id": "sec_disc", "label": "Discord — канал", "enabled": True,
         "action": "desync", "connection_type": "desync", "desync_preset": "multi_disorder",
         "desync_auto_tune": True,
         "anycast_ip_overrides": [
             "media.discordapp.net=162.159.135.232",
             "images-ext-1.discordapp.net=162.159.136.232",
             "images-ext-2.discordapp.net=162.159.137.232",
             "cdn.discordapp.com=162.159.135.233",
             "discordapp.com=162.159.134.233"],
         "condition_refs": ["c_disc"]},
        # 3. YouTube + Twitch — один desync-пресет auto
        {"id": "sec_yt_tw", "label": "YouTube и Twitch", "enabled": True,
         "action": "desync", "connection_type": "desync", "desync_preset": "auto",
         "desync_auto_tune": True, "condition_refs": ["c_yt_tw"]},
        # 4. Аккаунтные — несколько авто-групп + один manual
        {"id": "sec_acct", "label": "Аккаунтные", "enabled": True, "action": "connection",
         "balancer_refs": ["bal_sticky_nlse", "bal_sticky_nl", "bal_sticky_se", "bal_sticky",
                           "bal_stability", "bal_fastest", "bal_manual"],
         "outbound_group_refs": ["grp_nl", "grp_se", "grp_all"],
         "fail_policy": "block", "condition_refs": ["c_acct"]},
        # 5. Игры — sticky, те же страны; при отказе нод — напрямую (игра не должна отваливаться)
        {"id": "sec_games", "label": "Игры", "enabled": True, "action": "connection",
         "balancer_refs": ["bal_sticky_nlse", "bal_sticky_nl", "bal_sticky_se", "bal_sticky",
                           "bal_manual"],
         "outbound_group_refs": ["grp_nl", "grp_se", "grp_all"],
         "fail_policy": "direct", "condition_refs": ["c_games"]},
        # 6. Медиа — скорость важнее постоянного IP; пул — все серверы, кроме LTE
        {"id": "sec_media", "label": "Медиа", "enabled": True, "action": "connection",
         "balancer_refs": ["bal_stability", "bal_fastest", "bal_manual"],
         "outbound_group_refs": ["grp_all"],
         "fail_policy": "direct", "condition_refs": ["c_media"]},
        # 7. 18+ / аниме — корзина-группа: desync по умолчанию, туннель вручную
        {"id": "sec_adult", "label": "18+ и аниме", "enabled": True, "action": "group",
         "condition_refs": ["c_adult"],
         "section_refs": ["sec_adult_desync", "sec_adult_tun"]},
        {"id": "sec_adult_desync", "label": "  → через desync", "enabled": True,
         "action": "desync", "connection_type": "desync", "desync_preset": "multi_disorder",
         "desync_auto_tune": True, "condition_refs": ["c_empty_d"]},
        {"id": "sec_adult_tun", "label": "  → через туннель", "enabled": True,
         "action": "connection", "balancer_refs": ["bal_stability_nlse", "bal_stability", "bal_manual"],
         "outbound_group_refs": ["grp_nl", "grp_se", "grp_all"], "fail_policy": "direct",
         "condition_refs": ["c_empty_t"]},
        # 8. Трекеры
        {"id": "sec_track", "label": "Трекеры", "enabled": True, "action": "connection",
         "balancer_refs": ["bal_fastest_nl", "bal_fastest", "bal_manual"],
         "outbound_group_refs": ["grp_nl", "grp_all"], "fail_policy": "direct",
         "condition_refs": ["c_track"]},
        # 9. Россия — напрямую
        {"id": "sec_ru", "label": "Россия", "enabled": True, "action": "bypass",
         "condition_refs": ["c_ru"]},
        # 10. BitTorrent — пиры напрямую (клиент/протокол, не список)
        {"id": "sec_torrent", "label": "BitTorrent — пиры", "enabled": True,
         "action": "bypass", "protocol": ["bittorrent"],
         "exclude_ports": ["22", "3389"]},
        # 11. Заблокированные CDN
        {"id": "sec_cdn", "label": "Заблокированные CDN", "enabled": True,
         "action": "desync", "connection_type": "desync", "desync_preset": "auto",
         "desync_auto_tune": True, "condition_refs": ["c_cdn"]},
        # 12. Реклама
        {"id": "sec_ads", "label": "Реклама и телеметрия", "enabled": True,
         "action": "block", "condition_refs": ["c_ads"]},
        # 13. Всё остальное — ОБЯЗАТЕЛЬНО последним.
        # По умолчанию stability (он первый в списке = default селектора),
        # sticky по домену — второй вариант, доступен в панели.
        {"id": "sec_all", "label": "Всё остальное", "enabled": True, "action": "connection",
         "match_all": True, "balancer_refs": ["bal_stability", "bal_sticky", "bal_manual"],
         "outbound_group_refs": ["grp_all"],
         "fail_policy": "direct"},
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
print(f"секций: {len(store['sections'])}, условий: {len(store['conditions'])}, "
      f"балансировщиков: {len(store['balancers'])}, групп: {len(store['outbound_groups'])}")
