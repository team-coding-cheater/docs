"""validateStage simulation (engine spec 02 section 4) plus cross-checks.

Usage: python3 check_stage.py <rulebook_dir> <cases.yaml> <stage_dir> [<stage_dir> ...]
"""
import copy
import re
import sys
from pathlib import Path

import yaml

REQUIRED = {"세계관 요약", "시대 제약", "출생 배경", "등장인물", "기본 지표",
            "지표 한도", "분기점 연표", "기본 오프닝"}
OPTIONAL = {"서술 톤", "종료 조건"}
FM_FIELDS = {"stageId", "version", "status", "title", "locale", "start",
             "playMinutes", "rulebookVersion"}
CURRENT_YEAR = 2026

def sections(stage_dir):
    out, errors = {}, []
    fm = None
    for f in sorted(Path(stage_dir).glob("*.md")):
        text = f.read_text(encoding="utf-8")
        if text.lstrip().startswith("---"):
            if f.name != "stage.md":
                errors.append(f"{f.name}: front matter outside stage.md")
            _, fm_txt, text = text.split("---", 2)
            fm = yaml.safe_load(fm_txt)
        parts = re.split(r"^## (.+)$", text, flags=re.M)
        for title, body in zip(parts[1::2], parts[2::2]):
            title = title.strip()
            body = "\n".join(l for l in body.splitlines() if not l.startswith(">"))
            if title in out:
                errors.append(f"duplicate section '{title}' in {f.name} and {out[title][0]}")
            out[title] = (f.name, body.strip())
    return fm, out, errors

def yaml_block(body):
    m = re.search(r"```yaml\n(.*?)```", body, re.S)
    return yaml.safe_load(m.group(1)) if m else None

def table(body):
    rows = [l for l in body.splitlines() if l.startswith("|")]
    head = [c.strip() for c in rows[0].strip("|").split("|")]
    return [dict(zip(head, [c.strip() for c in r.strip("|").split("|")])) for r in rows[2:]]

def flatten(d, prefix=""):
    for k, v in d.items():
        if isinstance(v, dict) and not {"min", "max"} & set(v):
            yield from flatten(v, f"{prefix}{k}.")
        else:
            yield f"{prefix}{k}", v

def deep_merge(base, over):
    out = copy.deepcopy(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict):
            out[k] = deep_merge(out.get(k, {}), v)
        else:
            out[k] = v
    return out

def check(stage_dir, rb_defaults, rb_version, rb_rules_text, cases):
    errs, notes = [], []
    fm, sec, e = sections(stage_dir)
    errs += e
    name = Path(stage_dir).name
    if not fm:
        return [f"{name}: no front matter"], []
    missing_fm = FM_FIELDS - set(fm)
    if missing_fm:
        errs.append(f"front matter missing {missing_fm}")
    if missing := REQUIRED - set(sec):
        errs.append(f"missing sections {missing}")
    if unknown := set(sec) - REQUIRED - OPTIONAL:
        errs.append(f"unknown sections {unknown}")
    if str(fm.get("rulebookVersion")) != rb_version:
        errs.append(f"rulebookVersion {fm.get('rulebookVersion')} != {rb_version}")
    start = fm["start"]
    # world
    world = sec["세계관 요약"][1]
    if len(world) > 1500:
        errs.append(f"세계관 요약 {len(world)}자 > 1500")
    constraints = sec["시대 제약"][1]
    for key in ("허용:", "금지:", "다루지 않을 인물:"):
        if key not in constraints:
            errs.append(f"시대 제약 missing '{key}'")
    # metrics
    base = yaml_block(sec["기본 지표"][1])
    limits = yaml_block(sec["지표 한도"][1])
    lim_flat = dict(flatten({k: v for k, v in limits.items() if k != "relations"}))
    # birth
    birth = yaml_block(sec["출생 배경"][1])
    origins = birth["origins"]
    ids = [o["id"] for o in origins]
    if not 2 <= len(origins) <= 5:
        errs.append(f"origins count {len(origins)} not in 2..5")
    if len(ids) != len(set(ids)):
        errs.append("duplicate origin ids")
    rec = birth["recommended"]
    by = birth["birthYears"]
    if rec["originId"] not in ids:
        errs.append("recommended origin not in origins")
    if not by["min"] <= rec["birthYear"] <= by["max"]:
        errs.append("recommended birthYear out of range")
    ages = (start["year"] - by["max"], start["year"] - by["min"])
    if ages[0] < 15 or ages[1] > 30:
        errs.append(f"start ages {ages} not within 15..30")
    for g in ("male", "female"):
        if len(birth["names"].get(g, [])) < 5:
            errs.append(f"fewer than 5 names for {g}")
    # npcs
    npcs = table(sec["등장인물"][1])
    npc_ids = [n["id"] for n in npcs]
    if len(npc_ids) != len(set(npc_ids)):
        errs.append("duplicate npc ids")
    for n in npcs:
        rel = int(n["초기 관계"])
        if not -100 <= rel <= 100:
            errs.append(f"{n['id']} relation {rel} out of range")
        b, d = n["생몰"].split("~")
        if not d.strip().isdigit():
            errs.append(f"{n['id']} has no death year (S-04: living people banned)")
        elif int(d) < start["year"]:
            errs.append(f"{n['id']} dead before stage start")
        elif int(d) >= CURRENT_YEAR:
            errs.append(f"{n['id']} may be alive (S-04)")
        if b.strip().isdigit() and start["year"] - int(b) < 0:
            notes.append(f"{n['id']} not yet born at start")
    # simulate createGame for every origin and both genders
    for o in origins:
        for r in (o.get("relations") or {}):
            if r not in npc_ids:
                errs.append(f"origin {o['id']} relation to unknown {r}")
        state = deep_merge(base, o.get("initial"))
        for path, val in flatten(state):
            if path not in lim_flat:
                errs.append(f"origin {o['id']}: {path} has no limit")
                continue
            lim = lim_flat[path]
            if not lim["min"] <= val <= lim["max"]:
                errs.append(f"origin {o['id']}: {path}={val} outside {lim['min']}..{lim['max']}")
        for path in lim_flat:
            if path not in dict(flatten(state)):
                errs.append(f"origin {o['id']}: limit {path} has no starting value")
    # timeline
    tl = table(sec["분기점 연표"][1])
    tl_ids = [t["id"] for t in tl]
    if len(tl_ids) != len(set(tl_ids)):
        errs.append("duplicate timeline ids")
    prev = (start["year"], start["month"])
    for t in tl:
        y, m = map(int, t["시기"].split("-"))
        if (y, m) < (start["year"], start["month"]):
            errs.append(f"{t['id']} before start")
        if (y, m) < prev:
            errs.append(f"{t['id']} out of order")
        prev = (y, m)
    # ending conditions
    if "종료 조건" in sec:
        ec = {**rb_defaults, **yaml_block(sec["종료 조건"][1])}
    else:
        ec = rb_defaults
    if not ec["warnIdleTurns"] < ec["endIdleTurns"]:
        errs.append("warnIdleTurns >= endIdleTurns")
    if not ec["targetTurns"] < ec["maxTurns"]:
        errs.append("targetTurns >= maxTurns")
    # opening
    op = sec["기본 오프닝"][1]
    hints = re.findall(r"^- 예시 행동: ", op, re.M)
    if len(hints) != rb_defaults["hintCount"]:
        errs.append(f"opening has {len(hints)} hints, need {rb_defaults['hintCount']}")
    return errs, notes, {"fm": fm, "npcs": npcs, "constraints": constraints,
                         "birth": birth, "base": base, "tl": tl}

def cross_checks(stages, rb_dir, meta, cases):
    """Rulebook examples, test cases and stage data must agree.

    stages: stageId -> parsed stage data. meta: stage key -> YAML stage metadata.
    """
    errs = []
    title_to_id = {m["title"]: m["stageId"] for m in meta.values()}
    for key, m in meta.items():
        sid = m["stageId"]
        if sid not in stages:
            errs.append(f"test set names stage {sid} but it was not given to check_stage")
            continue
        st = stages[sid]
        if st["fm"]["title"] != m["title"]:
            errs.append(f"{sid}: title '{st['fm']['title']}' != test set title '{m['title']}'")
        lines = {k: st["constraints"].split(k)[1].split("\n")[0] for k in ("허용:", "금지:")}
        for w in m.get("forbidden", []):
            if w not in lines["금지:"]:
                errs.append(f"{sid}: rule examples rely on '{w}' being forbidden, but 시대 제약 does not forbid it")
        for w, year in (m.get("dated") or {}).items():
            if not re.search(re.escape(w) + r"\(" + str(year), lines["허용:"]):
                errs.append(f"{sid}: '{w}' must be allowed with its start year ({year}) in 시대 제약")
        # premise of the test set == recommended start
        b = st["birth"]
        o = next(x for x in b["origins"] if x["id"] == b["recommended"]["originId"])
        start_state = deep_merge(st["base"], o.get("initial"))
        age = st["fm"]["start"]["year"] - b["recommended"]["birthYear"]
        prem = m.get("premise", {})
        if "age" in prem and prem["age"] != age:
            errs.append(f"{sid}: recommended start age {age}, test set assumes {prem['age']}")
        for r, v in (prem.get("resources") or {}).items():
            if start_state["resources"].get(r) != v:
                errs.append(f"{sid}: recommended {r}={start_state['resources'].get(r)}, test set assumes {v}")
    # rule examples tagged with a stage title must point at a stage we know
    ex_re = re.compile(r"^\s+- 예\) \[([^\]]+)\]")
    for f in Path(rb_dir).glob("*.md"):
        for ln in f.read_text(encoding="utf-8").splitlines():
            e = ex_re.match(ln)
            if e and e.group(1) not in title_to_id:
                errs.append(f"{f.name}: example tagged [{e.group(1)}] but no such stage")
    # a test case must not name an NPC that only exists in another stage
    for c in cases:
        sid = meta[c["stage"]]["stageId"]
        for other, v in stages.items():
            if other == sid:
                continue
            own = {n["이름"] for n in stages[sid]["npcs"]}
            for n in v["npcs"]:
                if n["이름"] in c["input"] and n["이름"] not in own:
                    errs.append(f"case for {sid} names NPC from {other}: {c['input']}")
    return errs

def main(rb_dir, cases_path, *stage_dirs):
    rb_head = (Path(rb_dir) / "rulebook.md").read_text(encoding="utf-8")
    rb_fm = yaml.safe_load(rb_head.split("---")[1])
    data = yaml.safe_load(Path(cases_path).read_text(encoding="utf-8"))
    meta, cases = data["stages"], data["cases"]
    total = 0
    stages = {}
    for d in stage_dirs:
        errs, notes, data = check(d, rb_fm["defaults"], str(rb_fm["rulebookVersion"]), None, cases)
        stages[data["fm"]["stageId"]] = data
        print(f"[{Path(d).name}] errors={len(errs)}")
        for e in errs:
            print("  -", e)
        for n in notes:
            print("  note:", n)
        total += len(errs)
    x = cross_checks(stages, rb_dir, meta, cases)
    print(f"[cross-checks] errors={len(x)}")
    for e in x:
        print("  -", e)
    total += len(x)
    return 1 if total else 0

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
