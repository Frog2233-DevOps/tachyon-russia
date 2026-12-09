#!/bin/sh
# Проверка конфига перед merge dev -> main.
#
#   TACHYON_BIN=/path/to/tachyon sh scripts/verify.sh
#
# Флаги:
#   --skip-lists   не проверять списки в каталоге tachyon-lists (нужен интернет)
#
# Годится и для бинарника в песочнице, и для aarch64 на роутере.
# ВАЖНО: пункт 7 (домены) — это симулятор. Он матчит списки по встроенной
# эвристике и источником истины не является (ловушка 18).
# Настоящая проверка списков — POST /tachyon/route-check на живом ядре.
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
BIN="${TACHYON_BIN:-tachyon}"
SKIP_LISTS=0
for arg in "$@"; do
  [ "$arg" = "--skip-lists" ] && SKIP_LISTS=1
done
WORK=$(mktemp -d)
trap 'rm -rf "$WORK"' EXIT

echo "== 1. Генерация =="
python3 "$ROOT/scripts/make_config.py" -o "$WORK"
export TACHYON_DATA_DIR="$WORK"
# Компилятор переводит tachyon.json в tachyon.yaml и убирает JSON, поэтому
# сохраняем копию для структурных проверок.
cp "$WORK/tachyon.json" "$WORK/generated.json"

echo
echo "== 2. Компиляция =="
"$BIN" compile_config > "$WORK/core.json"
"$BIN" compile_nft    > "$WORK/nft.txt"
echo "ok"

echo
echo "== 3. Валидация =="
"$BIN" config_plan > "$WORK/plan.json"
python3 - "$WORK/plan.json" <<'PY'
import json, sys
d = json.load(open(sys.argv[1]))
errs = d.get("errors") or []
print("valid:", d.get("valid"), "| errors:", len(errs), "| warnings:", len(d.get("warnings") or []))
for e in errs:
    print("  ERROR:", e)
assert d.get("valid") is True, "config_plan: конфиг невалиден"
PY

echo
echo "== 4. Сверка с эталоном =="
if diff -q "$WORK/nft.txt" "$ROOT/checks/nft-rules.txt" >/dev/null 2>&1; then
  echo "nft: совпадает с эталоном"
else
  echo "nft: РАСХОЖДЕНИЕ с эталоном"
  diff "$ROOT/checks/nft-rules.txt" "$WORK/nft.txt" || true
fi
if diff -q "$WORK/core.json" "$ROOT/checks/compiled-core-config.json" >/dev/null 2>&1; then
  echo "core-config: совпадает с эталоном"
else
  echo "core-config: РАСХОЖДЕНИЕ с эталоном"
  diff "$ROOT/checks/compiled-core-config.json" "$WORK/core.json" | head -40 || true
fi

echo
echo "== 5. Структура: порядок секций, desync, ссылки =="
python3 "$ROOT/scripts/check_config.py" "$WORK/generated.json"
python3 - "$WORK/generated.json" <<'PY'
import json, sys
cfg = json.load(open(sys.argv[1]))
secs = cfg["sections"]
conds = {c["id"]: c for c in cfg["conditions"]}
bals = {b["id"] for b in cfg["balancers"]}
grps = {g["id"] for g in cfg["outbound_groups"]}

# 1. catch-all, если он есть, строго последний. Схема работает и без него:
#    route.final = direct, dns.final = dns-remote.
catch = [i for i, s in enumerate(secs) if s.get("match_all")]
assert catch in ([], [len(secs) - 1]), "match_all на позициях %s" % catch
print("  catch-all: %s" % ("последний" if catch else "нет (всё неразобранное — напрямую)"))

# 2. у desync-секций не должно быть outbound_group_refs (ловушка 13)
for s in secs:
    if s.get("action") == "desync":
        assert not s.get("outbound_group_refs"), \
            "%s: у desync-секции есть outbound_group_refs — desync потеряется!" % s["id"]
print("  desync-секции без outbound_group_refs: ок")

# 3. участники корзины (section_refs) должны иметь условия, иначе они
#    считаются catch-all и забирают весь трафик (ловушка 17)
for s in secs:
    for ref in s.get("section_refs") or []:
        member = next((x for x in secs if x["id"] == ref), None)
        assert member is not None, "%s: нет участника %s" % (s["id"], ref)
        refs = member.get("condition_refs") or []
        assert refs, "%s: у участника %s нет условий — станет catch-all" % (s["id"], ref)
        for c in refs:
            assert c in conds, "%s: нет условия %s" % (member["id"], c)
            lists = conds[c].get("community_lists") or []
            assert lists == [], \
                "%s: условие %s содержит списки %s — участник не должен нести списки" % (member["id"], c, lists)
print("  участники корзин с условиями-пустышками: ок")

# 4. все ссылки существуют
for s in secs:
    for b in s.get("balancer_refs") or []:
        assert b in bals, "%s: нет балансировщика %s" % (s["id"], b)
    for g in s.get("outbound_group_refs") or []:
        assert g in grps, "%s: нет группы нод %s" % (s["id"], g)
    for c in s.get("condition_refs") or []:
        assert c in conds, "%s: нет условия %s" % (s["id"], c)
print("  все ссылки существуют: ок")

# 5. списки не должны дублироваться между секцией и условием
for s in secs:
    sec_lists = set(s.get("community_lists") or [])
    for cid in s.get("condition_refs") or []:
        dup = sec_lists & set(conds[cid].get("community_lists") or [])
        assert not dup, "%s: списки %s продублированы в условии %s" % (s["id"], dup, cid)
print("  дублей списков между секцией и условием нет: ок")

# 6. счётчики
print("  секций: %d, условий: %d, балансировщиков: %d, групп: %d"
      % (len(secs), len(conds), len(bals), len(grps)))
PY

echo
echo "== 6. Списки в каталоге tachyon-lists =="
if [ "$SKIP_LISTS" = 1 ]; then
  echo "пропущено (--skip-lists)"
else
  python3 "$ROOT/scripts/check_lists.py" "$WORK/generated.json" || {
    echo "ВНИМАНИЕ: списки не сходятся с каталогом — переименуй списки в конфиге"
    exit 1
  }
fi

echo
echo "== 7. Домены (симулятор, нужен живой бинарник) =="
for d in api.openai.com www.roblox.com telegram.org youtube.com www.twitch.tv \
         spotify.com soundcloud.com hdrezka.ua yandex.ru cdnjs.cloudflare.com; do
  printf '  %-24s ' "$d"
  "$BIN" route_explain 192.168.1.10 "$d" 443 tcp 2>/dev/null \
    | python3 -c "import json,sys,re; t=json.load(sys.stdin).get('explanation',{}).get('ru',''); m=re.search(r'попал в секцию [«\'\"](.+?)[»\'\"]', t) or re.search(r'попал в секцию ([^\'\".,]+)', t); print(m.group(1) if m else t[:70])" \
    || echo "(route_explain недоступен)"
done

echo
echo "== 8. Карта маршрутизации =="
python3 "$ROOT/scripts/routing_map.py" > "$WORK/map.md"
if diff -q "$WORK/map.md" "$ROOT/docs/ROUTING-MAP.md" >/dev/null 2>&1; then
  echo "карта: совпадает с docs/ROUTING-MAP.md"
else
  echo "карта: РАСХОЖДЕНИЕ — перегенерируй: python3 scripts/routing_map.py > docs/ROUTING-MAP.md"
  diff "$ROOT/docs/ROUTING-MAP.md" "$WORK/map.md" | head -20 || true
fi

echo
echo "ВНИМАНИЕ: route_explain — симулятор, списки он проверяет по эвристике."
echo "Списки проверяются на живом ядре: POST /tachyon/route-check"
