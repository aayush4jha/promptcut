"""Run the brief-parser eval set and print a pass/fail summary.

Usage:
    cd api
    python -m evals.run_brief_evals
"""

import json
import sys
from pathlib import Path

from models.brief import ParsedBrief
from services.brief_parser import parse_brief

EVAL_PATH = Path(__file__).parent / "briefs.json"


def check_expectations(parsed: ParsedBrief, expected: dict) -> list[str]:
    failures = []
    data = parsed.model_dump(mode="json")

    for key, want in expected.items():
        if key.endswith("_min"):
            base_key = key[:-4]
            got = data.get(base_key, [])
            if len(got) < want:
                failures.append(f"{base_key}: got {len(got)} items, expected >= {want}")
            continue
        if key.endswith("_includes"):
            base_key = key[:-9]
            got = data.get(base_key, [])
            missing = [w for w in want if w not in got]
            if missing:
                failures.append(f"{base_key}: missing {missing} from {got}")
            continue
        got = data.get(key)
        if got != want:
            failures.append(f"{key}: got {got!r}, expected {want!r}")
    return failures


def main() -> int:
    cases = json.loads(EVAL_PATH.read_text())
    total = len(cases)
    passed = 0

    for case in cases:
        case_id = case["id"]
        try:
            parsed = parse_brief(case["input"])
        except Exception as e:
            print(f"[FAIL] {case_id}: parser raised {type(e).__name__}: {e}")
            continue

        failures = check_expectations(parsed, case["expected_fields"])
        if not failures:
            passed += 1
            print(f"[PASS] {case_id}")
        else:
            print(f"[FAIL] {case_id}")
            for f in failures:
                print(f"    - {f}")

    print(f"\n{passed}/{total} passed ({100 * passed / total:.0f}%)")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
