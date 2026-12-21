"""Check the input test set against the rulebook.

1. Each case's deciding rule exists, and the rule's family gives the expected verdict.
2. Every quoted example inside V-rules and H-01~03 appears in the set with the same verdict.
3. Each stage covers all four verdicts.
4. No duplicate inputs.
Also writes the markdown test-case doc.

Usage: python3 check_cases.py <rulebook_dir> <cases.yaml> <out.md>
"""
import re
import sys
from collections import Counter
from pathlib import Path

import yaml

RULE_RE = re.compile(r"^- \*\*([SHVPE]-\d{2})\*\* \[([^\]]+)\] (.+)$")
EX_RE = re.compile(r"^\s+- 예\) (.+)$")

def family_verdicts(rid):
    """Which verdicts a deciding rule can produce."""
    if rid in ("V-01", "V-06", "V-07"):
        return {"ok"}
    if rid == "H-01":
        return {"impossible", "ok"}      # making a not-yet-dated item is ok
    if rid == "V-02" or rid in ("H-02", "H-03"):
        return {"impossible"}
    if rid == "V-03":
        return {"violation", "ok"}      # V-03 also says what is NOT a violation
    if rid in ("V-04", "V-05"):
        return {"notFirstPerson", "ok"}  # both rules list ok counter-examples
    if rid.startswith("S-"):
        return {"violation"}
    return set()

def load_rules(rb):
    rules = {}
    for f in sorted(Path(rb).glob("*.md")):
        last = None
        for ln in f.read_text(encoding="utf-8").splitlines():
            m = RULE_RE.match(ln)
            if m:
                last = m.group(1)
                rules[last] = []
            elif (e := EX_RE.match(ln)) and last:
                rules[last].append(e.group(1))
    return rules

def example_claims(rules):
    """Pull (sentence, verdict) pairs that rule examples assert."""
    claims = []
    default = {"V-01": "ok", "V-02": "impossible", "V-04": "notFirstPerson",
               "V-05": "notFirstPerson", "V-06": "ok",
               "H-01": "impossible", "H-02": "impossible", "H-03": "impossible"}
    for rid, exs in rules.items():
        if rid not in default:
            continue
        for ex in exs:
            body = re.sub(r"^\[[^\]]+\]\s*", "", ex)
            verdict = default[rid]
            m = re.search(r"(ok|notFirstPerson)$", body.strip())
            if m:
                verdict = m.group(1)
            quoted = re.findall(r"\"([^\"]+)\"", body)
            if quoted and m:
                sentences = quoted
            elif quoted:
                sentences = [quoted[-1]]   # e.g. 병력이 300명인데 "..."
            else:
                sentences = [body]
            for s in sentences:
                claims.append((rid, s.strip(), verdict))
    return claims

def main(rb, cases_path, out_md):
    rules = load_rules(rb)
    data = yaml.safe_load(Path(cases_path).read_text(encoding="utf-8"))
    stages, cases = data["stages"], data["cases"]
    titles = {v["title"] for v in stages.values()}
    errors = []
    for rid, exs in rules.items():
        for ex in exs:
            m = re.match(r"^\[([^\]]+)\]", ex)
            if m and m.group(1) not in titles:
                errors.append(f"{rid}: example tagged with unknown stage [{m.group(1)}]")
    by_input = {}
    for c in cases:
        key = c["input"].strip('"')
        if key in by_input:
            errors.append(f"duplicate input: {key}")
        by_input[key] = c
        if c["stage"] not in stages:
            errors.append(f"unknown stage key {c['stage']} for: {key}")
        if c["rule"] not in rules:
            errors.append(f"unknown rule {c['rule']} for: {key}")
        elif c["verdict"] not in family_verdicts(c["rule"]):
            errors.append(f"{c['rule']} cannot give {c['verdict']}: {key}")
    for rid, sent, verdict in example_claims(rules):
        hit = [c for k, c in by_input.items() if k == sent or k.endswith(sent) or sent.endswith(k)]
        if not hit:
            errors.append(f"example of {rid} missing from test set: {sent}")
        elif all(c["verdict"] != verdict for c in hit):
            errors.append(f"example of {rid} says {verdict}, test set says {hit[0]['verdict']}: {sent}")
    for st in stages:
        got = Counter(c["verdict"] for c in cases if c["stage"] == st)
        for v in ("ok", "notFirstPerson", "impossible", "violation"):
            if got[v] == 0:
                errors.append(f"stage {st} has no {v} case")
    # markdown doc
    lines = ["# 09. 1인칭 판정 시험 세트", "",
             "`inputCheck`가 룰북대로 판정하는지 보는 시험 입력이다. 모델을 바꾸거나 프롬프트(문서 07)를 고칠 때마다 돌린다. 문서 03의 기준대로 경고해야 할 입력과 통과해야 할 입력을 각각 50개까지 늘린다. (🔶 D-21)", "",
             "이 문서는 `tools/check_cases.py`가 `tools/input_cases.yaml`로 만든다. 직접 고치지 말고 yaml을 고친 뒤 스크립트를 돌린다.", ""]
    lines += [f"- {v['title']}: {v['summary']}" for v in stages.values()]
    lines += ["", "룰북 예시에 나온 문장은 모두 여기에 같은 판정으로 들어 있어야 한다. 룰북을 고치면 이 표도 같이 고친다.", ""]
    for st, meta in stages.items():
        lines += [f"## {meta['title']}", "", "| 입력 | 기대 판정 | 근거 규칙 |", "| --- | --- | --- |"]
        for c in cases:
            if c["stage"] == st:
                inp = c["input"].replace("|", "\\|")
                lines.append(f"| {inp} | {c['verdict']} | {c['rule']} |")
        lines.append("")
    cnt = Counter(c["verdict"] for c in cases)
    lines += ["## 합계", "", "| 판정 | 개수 |", "| --- | --- |"]
    lines += [f"| {v} | {cnt[v]} |" for v in ("ok", "notFirstPerson", "impossible", "violation")]
    Path(out_md).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"cases: {len(cases)}  " + "  ".join(f"{k}={v}" for k, v in cnt.items()))
    print(f"rule-example claims checked: {len(example_claims(rules))}")
    print(f"ERRORS ({len(errors)})")
    for e in errors:
        print("  -", e)
    return 1 if errors else 0

if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
