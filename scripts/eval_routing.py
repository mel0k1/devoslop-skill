import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals" / "cases.jsonl"
SKILL = ROOT / "SKILL.md"

ROUTES = ("frontend", "humanize", "codeguard", "concise")
SUBFILES = {
    "humanize": {"humanize-catalog"},
    "codeguard": {"codeguard-insecure-defaults", "codeguard-walkthrough", "codeguard-fp-check"},
}
MIN_PER_ROUTE = 4


def load_cases(path):
    cases = {}
    errors = []
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        raw = raw.strip()
        if not raw:
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"line {lineno}: bad json: {exc}")
            continue
        cid = row.get("id")
        prompt = row.get("prompt")
        expected = row.get("expected")
        subfile = row.get("subfile")
        if not cid or not re.fullmatch(r"[a-z]{2}-\d{2}", str(cid)):
            errors.append(f"line {lineno}: bad id {cid!r}")
            continue
        if cid in cases:
            errors.append(f"line {lineno}: duplicate id {cid}")
            continue
        if not prompt or not str(prompt).strip():
            errors.append(f"line {lineno}: {cid}: empty prompt")
            continue
        if expected not in ROUTES:
            errors.append(f"line {lineno}: {cid}: unknown route {expected!r}")
            continue
        if subfile is not None:
            if not isinstance(subfile, str) or subfile not in SUBFILES.get(expected, set()):
                errors.append(f"line {lineno}: {cid}: subfile {subfile!r} invalid for route {expected}")
                continue
        cases[cid] = {"id": cid, "prompt": str(prompt), "expected": expected, "subfile": subfile}
    return cases, errors


def lint_router():
    errors = []
    text = SKILL.read_text(encoding="utf-8")
    targets = re.findall(r"\((references/[^)]+|examples/[^)]+|scripts/[^)]+|evals/[^)]+)\)", text)
    for target in sorted(set(targets)):
        if not (ROOT / target).exists():
            errors.append(f"SKILL.md links missing file {target}")
    for route in ROUTES:
        reference = ROOT / "references" / f"{route}.md"
        example = ROOT / "examples" / f"{route}.md"
        if not reference.exists():
            errors.append(f"missing references/{route}.md")
        if not example.exists():
            errors.append(f"missing examples/{route}.md")
        if f"references/{route}.md" not in text:
            errors.append(f"references/{route}.md not wired into SKILL.md")
    for subfile in SUBFILES["humanize"] | SUBFILES["codeguard"]:
        if not (ROOT / "references" / f"{subfile}.md").exists():
            errors.append(f"missing references/{subfile}.md")
    return errors


def check():
    cases, errors = load_cases(CASES)
    errors.extend(lint_router())
    per_route = Counter(c["expected"] for c in cases.values())
    for route in ROUTES:
        if per_route[route] < MIN_PER_ROUTE:
            errors.append(f"route {route}: {per_route[route]} cases, need {MIN_PER_ROUTE}")
    subfile_cases = sum(1 for c in cases.values() if c["subfile"])
    if subfile_cases < 2:
        errors.append(f"only {subfile_cases} sub-file cases, need 2")
    print(f"cases: {len(cases)} ({', '.join(f'{r}={per_route[r]}' for r in ROUTES)}, sub-file={subfile_cases})")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("check: ok")
    return 0


def load_predictions(path):
    rows = {}
    errors = []
    text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
    for lineno, raw in enumerate(text.splitlines(), 1):
        raw = raw.strip()
        if not raw:
            continue
        try:
            row = json.loads(raw)
        except json.JSONDecodeError as exc:
            errors.append(f"line {lineno}: bad json: {exc}")
            continue
        cid = row.get("id")
        if cid not in rows:
            rows[cid] = row
        else:
            errors.append(f"line {lineno}: duplicate id {cid!r}, first wins")
    return rows, errors


def grade(predictions, min_accuracy):
    cases, errors = load_cases(CASES)
    unknown = sorted(set(predictions) - set(cases))
    missing = sorted(set(cases) - set(predictions))
    for cid in unknown:
        errors.append(f"prediction id {cid} not in cases")
    for cid in missing:
        errors.append(f"no prediction for {cid}")

    route_hits = Counter()
    subfile_hits = Counter()
    subfile_total = 0
    confusion = Counter()
    extras = []
    mismatches = []
    for cid, case in sorted(cases.items()):
        pred = predictions.get(cid)
        if pred is None:
            continue
        predicted = pred.get("route")
        if predicted == case["expected"]:
            route_hits[case["expected"]] += 1
        else:
            confusion[(predicted, case["expected"])] += 1
            mismatches.append(f"{cid}: predicted {predicted!r}, expected {case['expected']!r} | {case['prompt'][:60]}")
        if case["subfile"]:
            subfile_total += 1
            if pred.get("subfile") == case["subfile"]:
                subfile_hits[case["expected"]] += 1
            else:
                mismatches.append(f"{cid}: sub-file predicted {pred.get('subfile')!r}, expected {case['subfile']!r}")
        elif pred.get("subfile") and pred.get("route") == case["expected"]:
            extras.append(f"{cid}: extra sub-file {pred.get('subfile')!r} for a case that needs none")

    total = len(cases)
    hits = sum(route_hits.values())
    accuracy = hits / total if total else 0.0
    print(f"route accuracy: {hits}/{total} = {accuracy:.1%} (threshold {min_accuracy:.0%})")
    for route in ROUTES:
        expected = sum(1 for c in cases.values() if c["expected"] == route)
        print(f"  {route}: {route_hits[route]}/{expected}")
    if subfile_total:
        sub_acc = sum(subfile_hits.values()) / subfile_total
        print(f"sub-file accuracy: {sum(subfile_hits.values())}/{subfile_total} = {sub_acc:.1%}")
    if confusion:
        print("confusion (predicted -> expected):")
        for (predicted, expected), count in sorted(confusion.items()):
            print(f"  {predicted} -> {expected}: {count}")
    if extras:
        print("extra sub-file loads:")
        for extra in extras:
            print(f"  {extra}")
    if mismatches:
        print("mismatches:")
        for mismatch in mismatches:
            print(f"  {mismatch}")
    if errors:
        print("errors:")
        for error in errors:
            print(f"  {error}", file=sys.stderr)
    if errors or accuracy < min_accuracy:
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="validate cases.jsonl and router wiring")
    parser.add_argument("--predictions", metavar="FILE", help="predictions jsonl ({id, route, subfile}), '-' for stdin")
    parser.add_argument("--min-accuracy", type=float, default=0.9)
    args = parser.parse_args()
    if args.check:
        sys.exit(check())
    if args.predictions:
        predictions, errors = load_predictions(args.predictions)
        if errors:
            for error in errors:
                print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(grade(predictions, args.min_accuracy))
    parser.error("use --check or --predictions FILE")


if __name__ == "__main__":
    main()
