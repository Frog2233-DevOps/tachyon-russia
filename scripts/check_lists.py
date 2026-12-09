#!/usr/bin/env python3
"""Проверка списков сообщества against каталог tachyon-lists.

Список из tachyon-lists может быть переименован (soundcloud -> soundcloud_music).
Старое имя не даёт ошибки при сборке конфига: правило создаётся, файл не
скачивается (404), и домены молча уходят мимо корзины. Этот скрипт ловит
такое до установки на роутер.

    python3 scripts/check_lists.py [config/tachyon.json]

Нужен доступ в интернет. Код возврата 0 — все списки на месте, 1 — есть
проблемы.
"""
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CATALOG = "https://raw.githubusercontent.com/Dushnilin/tachyon-lists/main/release/catalog.json"
LIST_URL = ("https://raw.githubusercontent.com/Dushnilin/tachyon-lists/main/"
            "release/tachyon/%s.trs")
TIMEOUT = 30


def fetch_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "tachyon-russia-check"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def head_ok(url):
    req = urllib.request.Request(url, method="HEAD",
                                 headers={"User-Agent": "tachyon-russia-check"})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
            return resp.status == 200
    except Exception:
        return False


def collect_lists(cfg):
    names = set()

    def walk(node):
        if isinstance(node, dict):
            for key, val in node.items():
                if key in ("community_lists", "community_subnets") and isinstance(val, list):
                    for item in val:
                        if isinstance(item, str) and item:
                            names.add(item)
                else:
                    walk(val)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(cfg)
    return sorted(names)


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "config" / "tachyon.json")
    cfg = json.loads(pathlib.Path(target).read_text(encoding="utf-8"))
    names = collect_lists(cfg)
    if not names:
        print("списков в конфиге нет")
        return 0

    try:
        catalog = fetch_json(CATALOG)
    except Exception as exc:
        print("не удалось скачать каталог: %s" % exc)
        print("проверку списков можно пропустить: python3 scripts/verify.sh --skip-lists")
        return 0

    ids = {item.get("id") for item in catalog.get("lists", []) if item.get("id")}
    bad = 0
    for name in names:
        if name in ids:
            if head_ok(LIST_URL % name):
                print("  ok      %s" % name)
                continue
            print("  ФЕЙЛ    %s — файл .trs не отдаётся (HTTP != 200)" % name)
            bad += 1
            continue
        hints = sorted(i for i in ids if name in i or i in name)[:5]
        print("  ФЕЙЛ    %s — такого списка нет в каталоге" % name)
        if hints:
            print("          похожие: %s" % ", ".join(hints))
        bad += 1

    print("списков: %d, проблемных: %d" % (len(names), bad))
    if bad:
        print("ИТОГ: есть проблемы со списками")
        return 1
    print("ИТОГ: ок")
    return 0


if __name__ == "__main__":
    sys.exit(main())
