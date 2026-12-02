#!/usr/bin/env python3
"""Карта маршрутизации: куда уходит трафик каждой группы нод.

Генерится из config/tachyon.json и (если есть) скомпилированного конфига
ядра, поэтому карта не может разойтись со схемой.

    python3 scripts/routing_map.py > docs/ROUTING-MAP.md
"""
import argparse, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_json(p):
    try:
        return json.loads(pathlib.Path(p).read_text(encoding="utf-8"))
    except Exception:
        return None


def cond_desc(cond):
    parts = []
    lists = cond.get("community_lists") or []
    if lists:
        parts.append("списки: " + ", ".join(lists))
    if cond.get("l4_proto"):
        parts.append("протокол L4: " + cond["l4_proto"])
    if cond.get("ports"):
        parts.append("порты: " + ", ".join(str(p) for p in cond["ports"]))
    if cond.get("geoip_codes"):
        parts.append("geoip: " + ", ".join(cond["geoip_codes"]))
    if not parts:
        parts.append("(условие-пустышка: список маршрутизации берётся из корзины)")
    return parts


def sec_catch(sec):
    act = sec.get("action")
    if act == "desync":
        dest = "обход DPI (desync), без прокси-сервера"
        tag = "desync-sec-" + sec["id"]
    elif act == "bypass":
        dest = "напрямую (bypass), мимо ядра"
        tag = "direct"
    elif act == "block":
        dest = "заблокировать"
        tag = "block"
    elif act == "group":
        dest = "выбор вручную между вариантами корзины"
        tag = "sel-" + sec["id"]
    else:
        dest = "через прокси-ноды (туннель)"
        tag = "sel-" + sec["id"]
    return act, dest, tag


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(ROOT / "config" / "tachyon.json"))
    ap.add_argument("--compiled", default=str(ROOT / "checks" / "compiled-core-config.json"))
    args = ap.parse_args()

    cfg = load_json(args.config)
    core = load_json(args.compiled)

    secs = cfg.get("sections", [])
    conds = {c["id"]: c for c in cfg.get("conditions", [])}
    groups = cfg.get("outbound_groups", [])
    bals = {b["id"]: b for b in cfg.get("balancers", [])}

    cand = {}
    sel_default = {}
    rules_by_tag = {}
    if core:
        for o in core.get("outbounds", []):
            t = o.get("tag", "")
            if o.get("type") == "urltest" and o.get("outbounds"):
                cand[t] = o["outbounds"]
            if o.get("type") == "selector":
                sel_default[t] = o.get("default")
        for r in core.get("route", {}).get("rules", []):
            ob = r.get("outbound")
            if ob:
                rules_by_tag.setdefault(ob, []).append(r)

    def balancer_nodes(sec_id, bal_id):
        tag = "bal-%s-%s" % (sec_id, bal_id)
        if core:
            for o in core.get("outbounds", []):
                if o.get("tag") == tag:
                    return o.get("outbounds", [])
        return []

    out = []
    w = out.append

    w("# Карта маршрутизации")
    w("")
    w("Сгенерировано `scripts/routing_map.py` из `config/tachyon.json` и скомпилированного")
    w("конфига ядра. Правь конфиг и перегенерируй — карта пересчитается сама.")
    w("")
    w("- секций: %d" % len(secs))
    w("- условий: %d" % len(conds))
    w("- групп нод: %d" % len(groups))
    w("- балансировщиков: %d" % len(bals))
    w("")

    w("## 1. Группы нод → куда уходит трафик")
    w("")
    for g in groups:
        gid = g["id"]
        w("### `%s` — %s" % (gid, g.get("name", "")))
        w("")
        flt = []
        if g.get("filter_mode"):
            flt.append("filter_mode: `%s`" % g["filter_mode"])
        if g.get("include_country_flags"):
            flt.append("страны: " + ", ".join(g["include_country_flags"]))
        if g.get("exclude_country_flags"):
            flt.append("исключить страны: " + ", ".join(g["exclude_country_flags"]))
        if g.get("include_name_regex"):
            flt.append("включить по имени: `%s`" % g["include_name_regex"])
        if g.get("exclude_name_regex"):
            flt.append("исключить по имени: `%s`" % g["exclude_name_regex"])
        w("Фильтр: " + (" · ".join(flt) if flt else "без фильтров"))
        w("")

        used_by = [s for s in secs if gid in (s.get("outbound_group_refs") or [])]
        if not used_by:
            w("**Не используется ни одной секцией.**")
            w("")
            continue

        for s in used_by:
            act, dest, tag = sec_catch(s)
            w("**→ секция `%s` — «%s»**" % (s["id"], s.get("label", "")))
            w("")
            w("- действие: `%s` — %s" % (act, dest))
            if s.get("protocol"):
                w("- протокол: %s" % ", ".join(s["protocol"]))
            if s.get("exclude_ports"):
                w("- кроме портов: %s" % ", ".join(str(p) for p in s["exclude_ports"]))
            for cid in s.get("condition_refs") or []:
                c = conds.get(cid, {})
                w("- условие `%s` (%s): %s" % (cid, c.get("name", ""), "; ".join(cond_desc(c))))
            if s.get("desync_preset"):
                w("- пресет desync: `%s`" % s["desync_preset"])
            if s.get("fail_policy"):
                w("- при отказе нод: `%s`" % s["fail_policy"])
            if s.get("match_all"):
                w("- **match_all** — ловит всё, что не поймали выше")

            refs = s.get("balancer_refs") or []
            if refs:
                w("- режимы выбора: %s" % ", ".join("`%s`" % r for r in refs))
                dflt = sel_default.get(tag)
                if dflt:
                    w("- по умолчанию: `%s`" % dflt)
                for b in refs:
                    bmeta = bals.get(b, {})
                    bname = bmeta.get("name", b)
                    mode = bmeta.get("mode") or bmeta.get("balancer_type", "?")
                    nodes = balancer_nodes(s["id"], b)
                    if nodes:
                        w("  - `%s` (%s, %s): %s" % (b, bname, mode, ", ".join(nodes)))
                    else:
                        w("  - `%s` (%s, %s): нет кандидатов" % (b, bname, mode))
            if s.get("section_refs"):
                w("- варианты корзины: %s" % ", ".join("`%s`" % r for r in s["section_refs"]))
            w("")
            for r in rules_by_tag.get(tag, []):
                w("- правило ядра: `%s`" % json.dumps(r, ensure_ascii=False))
            w("")

    w("## 2. Секции без групп нод (направление задано напрямую)")
    w("")
    w("| Секция | Действие | Что ловит | Куда |")
    w("|---|---|---|---|")
    for s in secs:
        if s.get("outbound_group_refs"):
            continue
        act, dest, tag = sec_catch(s)
        what = []
        if s.get("protocol"):
            what.append("протокол " + ", ".join(s["protocol"]))
        for cid in s.get("condition_refs") or []:
            c = conds.get(cid, {})
            bits = []
            if c.get("community_lists"):
                bits.append(", ".join(c["community_lists"]))
            if c.get("l4_proto"):
                bits.append(c["l4_proto"] + " " + ",".join(str(p) for p in c.get("ports", [])))
            if bits:
                what.append(" / ".join(bits))
        w("| `%s` «%s» | `%s` | %s | %s |" % (s["id"], s.get("label", ""), act,
                                                 "; ".join(what) or "—", dest))
    w("")

    w("## 3. Обратная карта: нода → секции")
    w("")
    node_secs = {}
    for s in secs:
        for b in (s.get("balancer_refs") or []):
            for n in balancer_nodes(s["id"], b):
                node_secs.setdefault(n, set()).add((s["id"], s.get("label", ""), s.get("action")))
    if node_secs:
        w("| Нода | Через какие секции уходит |")
        w("|---|---|")
        for n in sorted(node_secs):
            items = sorted(node_secs[n], key=lambda x: x[0])
            w("| %s | %s |" % (n, "; ".join("`%s` «%s» (%s)" % i for i in items)))
        w("")
        w("Группы пересекаются: одна нода может уйти в несколько секций сразу — это")
        w("нормально, секции различаются условиями, а не составом пула.")
    else:
        w("_(нет скомпилированного конфига — сгенерируй и скомпилируй)_")
    w("")

    w("## 4. Итог: что куда уходит")
    w("")
    buckets = {}
    for s in secs:
        act = s.get("action")
        key = {"desync": "обход DPI (desync)", "bypass": "напрямую (bypass)",
               "block": "блокировка", "group": "выбор вручную",
               "connection": "туннель через ноды"}.get(act, act)
        buckets.setdefault(key, []).append("`%s` «%s»" % (s["id"], s.get("label", "")))
    for k in sorted(buckets):
        w("- **%s**: %s" % (k, ", ".join(buckets[k])))
    w("")

    print("\n".join(out))


if __name__ == "__main__":
    main()
