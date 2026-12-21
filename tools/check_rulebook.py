"""Simulate the engine's rulebook loader (spec 02) and run consistency checks.

Usage: python3 check_rulebook.py <rulebook_dir> <engine_spec_dir>
"""
import re
import sys
from pathlib import Path

import yaml

RULE_RE = re.compile(r"^- \*\*([SHVPE]-\d{2})\*\* \[([^\]]+)\] (.+)$")
EX_RE = re.compile(r"^\s+- 예\) (.+)$")
VALID_TAGS = {"검사", "생성", "검증", "엔딩"}
TAG_CALLS = {"검사": ["inputCheck"], "생성": ["opening", "generate"],
             "검증": ["verify"], "엔딩": ["endingWrite", "endingCheck"]}
# Words that tie a rule body to one stage. Rule bodies must stay generic;
# only examples may name a stage.
STAGE_WORDS = ["조조", "황건", "삼국", "한나라", "후한", "총독", "일제", "일본",
               "조선", "독립운동", "경성", "만세", "의병", "제갈량", "이승만", "순사",
               "영천", "낙양", "상하이", "영국", "러다이트", "맨체스터", "의회",
               "증기 기관", "공장주"]

def main(rb_dir, spec_dir):
    rb = Path(rb_dir)
    errors, warns = [], []
    head = (rb / "rulebook.md").read_text(encoding="utf-8")
    fm = yaml.safe_load(head.split("---")[1])
    defaults = fm["defaults"]
    rules, last = {}, None
    for f in sorted(rb.glob("*.md")):
        text = f.read_text(encoding="utf-8")
        last = None  # examples never attach across files
        if text.lstrip().startswith("---"):
            text = text.split("---", 2)[2]
        if f.name != "rulebook.md" and text.lstrip().startswith("---"):
            errors.append(f"{f.name}: front matter outside rulebook.md")
        for ln in text.splitlines():
            m = RULE_RE.match(ln)
            if m:
                rid, tags, body = m.groups()
                if rid in rules:
                    errors.append(f"duplicate id {rid}")
                tagset = set(tags.split("·"))
                bad = tagset - VALID_TAGS
                if bad:
                    errors.append(f"{rid}: bad tags {bad}")
                rules[rid] = {"tags": tagset, "body": body, "ex": [], "file": f.name}
                last = rid
                continue
            e = EX_RE.match(ln)
            if e and last:
                rules[last]["ex"].append(e.group(1))
            elif ln.strip() and not ln.startswith((">", "#", "|", "-")) and last and ln.startswith("  "):
                warns.append(f"{f.name}: unparsed indented line: {ln.strip()[:40]}")
    # placeholders
    for rid, r in rules.items():
        for txt in [r["body"]] + r["ex"]:
            for ph in re.findall(r"\{\{(\w+)\}\}", txt):
                if ph not in defaults:
                    errors.append(f"{rid}: placeholder {ph} not in defaults")
    # genericity of rule bodies
    for rid, r in rules.items():
        hit = [w for w in STAGE_WORDS if w in r["body"]]
        if hit:
            errors.append(f"{rid}: stage-specific word in rule body {hit}")
        # examples that name a stage should cover both stages, unless generic
        tagged = [x for x in r["ex"] if x.startswith("[")]
        stages = {x[1:x.index("]")] for x in tagged}
        if tagged and len(stages) < 2:
            warns.append(f"{rid}: stage examples only for {stages} (show at least two eras)")
        for x in r["ex"]:
            if re.search(r"\b\d+턴", x):
                warns.append(f"{rid}: hard-coded turn count in example: {x[:40]}")
    # every call receives at least one rule
    for tag, calls in TAG_CALLS.items():
        n = sum(1 for r in rules.values() if tag in r["tags"])
        if n == 0:
            errors.append(f"no rule for tag {tag} ({calls})")
    # spec references
    spec_ids = set()
    for f in Path(spec_dir).glob("*.md"):
        t = f.read_text(encoding="utf-8")
        for a, b, c in re.findall(r"\b([SHVPE])-(\d{2})(?:~(\d{2}))?", t):
            lo, hi = int(b), int(c or b)
            for i in range(lo, hi + 1):
                spec_ids.add((f.name, f"{a}-{i:02d}"))
    for fname, rid in sorted(spec_ids):
        if rid not in rules and rid not in {"S-02", "P-08", "P-09"}:
            errors.append(f"spec {fname} refers to missing rule {rid}")
    referenced = {rid for _, rid in spec_ids}
    for rid in rules:
        if rid not in referenced:
            warns.append(f"rule {rid} never referenced in engine spec")
    print(f"rules parsed: {len(rules)} -> {', '.join(sorted(rules))}")
    for tag, calls in TAG_CALLS.items():
        ids = sorted(r for r, v in rules.items() if tag in v["tags"])
        print(f"  {tag:3} {calls}: {', '.join(ids)}")
    print(f"\nERRORS ({len(errors)})")
    for e in errors:
        print("  -", e)
    print(f"WARNINGS ({len(warns)})")
    for w in warns:
        print("  -", w)
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
