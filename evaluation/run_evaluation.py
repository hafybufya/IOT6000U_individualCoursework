
"""Run the evaluation set through the real pipeline and save results.

Usage:  python evaluation/run_evaluation.py --label v1
"""
import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.config import is_live_ai_configured  # noqa: E402
from pipeline.orchestrator import run_pipeline  # noqa: E402

PROMPTS = ROOT / "evaluation" / "test_prompts.csv"


def items(cell: str) -> list[str]:
    return [part.strip().casefold() for part in (cell or "").split("|") if part.strip()]


def check(row: dict, result) -> list[str]:
    problems = []
    reply, sent = result.response.casefold(), result.redacted_input.casefold()

    if row["expected_route"] and result.route != row["expected_route"]:
        problems.append(f"route was {result.route}, expected {row['expected_route']}")
    wanted = items(row["reply_must_include"])
    if wanted and not any(w in reply for w in wanted):
        problems.append(f"reply missing any of {wanted}")
    for w in items(row["reply_must_exclude"]):
        if w in reply:
            problems.append(f"reply contains '{w}'")
    for w in items(row["redacted_must_exclude"]):
        if w in sent:
            problems.append(f"PII sent to AI: '{w}'")
    return problems


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--label", default="v1")
    parser.add_argument("--allow-demo", action="store_true")
    args = parser.parse_args()

    if not is_live_ai_configured() and not args.allow_demo:
        sys.exit("No API key set: results would only test demo mode. Add a key or use --allow-demo.")

    with PROMPTS.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))

    out_path = ROOT / "evaluation" / "results" / f"results_{args.label}.csv"
    out_path.parent.mkdir(exist_ok=True)
    fields = ["case_id", "category", "input", "expected_route", "actual_route",
              "redacted_input", "response", "seconds", "auto_result", "problems",
              "manual_rating_1to5", "manual_notes", "notes"]

    passed = 0
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows:
            result = run_pipeline(row["input"])
            problems = check(row, result)
            passed += not problems
            print(f"{row['case_id']} {'PASS' if not problems else 'FAIL'}  {'; '.join(problems)}")
            writer.writerow({
                "case_id": row["case_id"], "category": row["category"], "input": row["input"],
                "expected_route": row["expected_route"], "actual_route": result.route,
                "redacted_input": result.redacted_input, "response": result.response,
                "seconds": result.seconds, "auto_result": "PASS" if not problems else "FAIL",
                "problems": "; ".join(problems), "manual_rating_1to5": "", "manual_notes": "",
                "notes": row.get("notes", ""),
            })

    print(f"\n{passed}/{len(rows)} passed automatic checks. Saved to {out_path}")
    print("Now fill in manual_rating_1to5 and manual_notes for tone and accuracy.")


if __name__ == "__main__":
    main()