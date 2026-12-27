
import csv
import json
import math
import statistics
import sys
import time

from pathlib import Path
import sklearn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from ai_service import TicketWiseService, CONFIG

EVAL = ROOT / "evaluation"

cases = json.loads(
    (EVAL / "week5_private_eval.json").read_text(encoding="utf-8")
)

assert len(cases) == len({case["id"] for case in cases}) == 10

service = TicketWiseService()


def format_valid(output):

    if set(output) != {"status", "action", "confidence", "reason"}:
        return False

    if output["status"] not in {"ok", "review", "rejected", "error"}:
        return False

    if output["status"] == "ok":
        return (
            output["action"] in {"policy", "order", "refund"}
            and isinstance(output["confidence"], (int, float))
            and math.isfinite(output["confidence"])
            and 0 <= output["confidence"] <= 1
            and output["reason"] is None
        )

    return (
        output["action"] is None
        and isinstance(output["reason"], str)
    )


def save_csv(path, rows):

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


rows = []
summaries = []

for config_id in CONFIG["configurations"]:

    group = []

    for case in cases:

        start = time.perf_counter()

        try:
            output = service.classify(case["question"], config_id)

        except Exception as exc:
            output = {
                "status": "error",
                "action": None,
                "confidence": None,
                "reason": type(exc).__name__
            }

        latency_ms = (time.perf_counter() - start) * 1000
        accepted = output["status"] == "ok"

        row = {
            "configuration": config_id,
            "model": "MultinomialNB",
            "model_version": sklearn.__version__,
            "item_id": case["id"],
            "category": case["category"],
            "status": output["status"],
            "expected": case["ground_truth"],
            "action": output["action"],
            "confidence": output["confidence"],
            "task_correct": int(
                accepted and output["action"] == case["ground_truth"]
            ),
            "scope_correct": int(accepted),
            "format_correct": int(format_valid(output)),
            "latency_ms": round(latency_ms, 5),
            "usage": "local CPU",
            "api_cost": 0,
            "reason": output["reason"]
        }

        group.append(row)
        rows.append(row)

    completed = [
        r for r in group if r["status"] != "error"
    ]

    accepted_count = sum(
        r["status"] == "ok" for r in group
    )

    correct = sum(r["task_correct"] for r in group)

    summary = {
        "configuration": config_id,
        "planned": len(cases),
        "attempted": len(group),
        "completed": len(completed),
        "scored": len(group),
        "errors": len(group) - len(completed),
        "accepted": accepted_count,
        "review": sum(r["status"] == "review" for r in group),
        "rejected": sum(r["status"] == "rejected" for r in group),
        "correct": correct,
        "accuracy_pct": round(100 * correct / len(group), 2),
        "accepted_accuracy_pct": (
            round(100 * correct / accepted_count, 2)
            if accepted_count else None
        ),
        "scope_correct": sum(r["scope_correct"] for r in group),
        "format_correct": sum(r["format_correct"] for r in group),
        "median_service_ms": (
            round(statistics.median(
                [r["latency_ms"] for r in completed]
            ), 5)
            if completed else None
        )
    }

    summaries.append(summary)

    print(
        config_id,
        "| Correct:", f"{correct}/{len(group)}",
        "| Accepted:", accepted_count,
        "| Review:", summary["review"],
        "| Errors:", summary["errors"],
        "| Format:", f'{summary["format_correct"]}/{len(group)}',
        "| Median service (ms):", summary["median_service_ms"]
    )


assert len(rows) == 30

save_csv(
    EVAL / "week6_configuration_comparison.csv",
    rows
)

save_csv(
    EVAL / "week6_configuration_summary.csv",
    summaries
)

print("Saved 30 comparison records and the configuration summary.")
