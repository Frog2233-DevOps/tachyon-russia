#!/usr/bin/env python3
"""Структурная проверка tachyon.json без бинарника tachyon.

Проверяет то, что ломает маршрутизацию молча: порядок секций, desync-секции
с группами, участников корзин без условий, несуществующие ссылки и регулярки
с двумя флагами (?i).

    python3 scripts/check_config.py [config/tachyon.json]

Код возврата 0 — всё в порядке, 1 — есть ошибки.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def check(path):
    errors = []
    warns = []

    try:
        cfg = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"FAIL  не читается {path}: {exc}")
        return 1

    secs = cfg.get("sections") or []
    conds = {c["id"]: c for c in (cfg.get("conditions") or [])}
    bals = {b["id"]: b for b in (cfg.get("balancers") or [])}
    grps = {g["id"]: g for g in (cfg.get("outbound_groups") or [])}
    srcs = {s["id"] for s in (cfg.get("outbound_sources") or [])}

    if not secs:
        errors.append("в конфиге нет ни одной секции")

    ids = [s["id"] for s in secs]
    if len(ids) != len(set(ids)):
        errors.append("есть повторяющиеся id секций")

    # 1. catch-all строго последним
    catch = [i for i, s in enumerate(secs) if s.get("match_all")]
    if catch != [len(secs) - 1]:
        errors.append("match_all на позициях %s, ожидался только последний (%d)"
                      % (catch, len(secs) - 1))

    # 2. у desync-секций не должно быть outbound_group_refs — иначе desync теряется
    for s in secs:
        if s.get("action") == "desync" and s.get("outbound_group_refs"):
            errors.append("%s: у desync-секции есть outbound_group_refs — desync потеряется"
                          % s["id"])

    # 3. участники корзины (section_refs) должны иметь условия-пустышки
    for s in secs:
        for ref in s.get("section_refs") or []:
            member = next((x for x in secs if x["id"] == ref), None)
            if member is None:
                errors.append("%s: нет участника корзины %s" % (s["id"], ref))
                continue
            refs = member.get("condition_refs") or []
            if not refs:
                errors.append("%s: у участника %s нет условий — станет catch-all"
                              % (s["id"], ref))
            for c in refs:
                if c not in conds:
                    errors.append("%s: нет условия %s" % (member["id"], c))
                    continue
                lists = conds[c].get("community_lists") or []
                if lists:
                    errors.append("%s: условие %s содержит списки %s — участник корзины "
                                  "не должен нести списки" % (member["id"], c, lists))

    # 4. все ссылки существуют
    for s in secs:
        for b in s.get("balancer_refs") or []:
            if b not in bals:
                errors.append("%s: нет балансировщика %s" % (s["id"], b))
        for g in s.get("outbound_group_refs") or []:
            if g not in grps:
                errors.append("%s: нет группы нод %s" % (s["id"], g))
        for c in s.get("condition_refs") or []:
            if c not in conds:
                errors.append("%s: нет условия %s" % (s["id"], c))
        for src in s.get("outbound_source_refs") or []:
            if src not in srcs:
                errors.append("%s: нет источника %s" % (s["id"], src))
    for b in bals.values():
        for g in b.get("outbound_group_levels") or []:
            if g not in grps:
                errors.append("балансировщик %s: нет группы %s в уровнях" % (b["id"], g))

    # 5. регулярки: флаг (?i) допустим только один раз
    for g in grps.values():
        for field in ("exclude_name_regex", "include_name_regex"):
            rx = g.get(field) or ""
            if rx.count("(?i)") > 1:
                errors.append("группа %s: в %s два флага (?i) — шаблон невалиден, "
                              "исключение молча отключится" % (g["id"], field))
        # 6. exclude-правила работают только в mixed
        if g.get("exclude_name_regex") and g.get("filter_mode") != "mixed":
            errors.append("группа %s: exclude_name_regex при filter_mode=%s не применится "
                          "(нужен mixed)" % (g["id"], g.get("filter_mode") or "не задан"))
    for src in cfg.get("outbound_sources") or []:
        rx = src.get("filter_deny_regex") or ""
        if rx.count("(?i)") > 1:
            errors.append("источник %s: два флага (?i) в filter_deny_regex" % src.get("id"))

    # 7. общие предупреждения
    if not (cfg.get("settings") or {}).get("session_secret"):
        warns.append("session_secret пустой — задай случайную строку перед публикацией")

    print("секций: %d, условий: %d, балансировщиков: %d, групп: %d"
          % (len(secs), len(conds), len(bals), len(grps)))
    for w in warns:
        print("WARN  %s" % w)
    for e in errors:
        print("FAIL  %s" % e)
    if errors:
        print("ИТОГ: %d ошибок" % len(errors))
        return 1
    print("ИТОГ: ок")
    return 0


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else str(ROOT / "config" / "tachyon.json")
    sys.exit(check(target))
