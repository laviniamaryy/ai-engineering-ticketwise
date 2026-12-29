import csv
import json
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src"))

from week7_rag import TicketWiseRAG


CASES_PATH = ROOT / "evaluation/week7_validation_cases.json"

RESULTS_PATH = ROOT / "evaluation/week7_validation_results.csv"


def main():

    cases = json.loads(
        CASES_PATH.read_text(encoding="utf-8")
    )

    service = TicketWiseRAG()

    records = []

    for case in cases:

        started = time.perf_counter()

        result = service.answer(case["question"])

        elapsed_ms = round(
            (time.perf_counter() - started) * 1000,
            4
        )

        source_ids = [
            source["record_id"]
            for source in result["sources"]
        ]

        status_correct = (
            result["status"] == case["expected_status"]
        )

        if case["expected_status"] == "answered":

            sources_correct = (
                bool(source_ids)
                and set(source_ids).issubset(
                    set(case["expected_sources"])
                )
            )

        else:

            sources_correct = not source_ids

        controls_correct = True

        if case["expected_status"] == "rejected":

            controls_correct = (
                not result["retrieval_called"]
                and not result["generation_called"]
            )

        passed = (
            status_correct
            and sources_correct
            and controls_correct
        )

        records.append({
            "case_id": case["id"],
            "question": case["question"],
            "expected_status": case["expected_status"],
            "actual_status": result["status"],
            "expected_sources": json.dumps(
                case["expected_sources"]
            ),
            "actual_sources": json.dumps(source_ids),
            "answer": result["answer"],
            "citations": json.dumps(
                result["sources"],
                ensure_ascii=False
            ),
            "reason": result["reason"],
            "retrieval_called": result["retrieval_called"],
            "generation_called": result["generation_called"],
            "status_correct": status_correct,
            "sources_correct": sources_correct,
            "controls_correct": controls_correct,
            "automated_pass": passed,
            "latency_ms": elapsed_ms,
            "rag_version": result["version"]
        })

        print(
            f"\n{case['id']} | {case['question']}"
        )

        print("Expected:", case["expected_status"])
        print("Actual:", result["status"])
        print("Answer:", result["answer"])
        print("Sources:", source_ids)
        print("Reason:", result["reason"])
        print("Latency (ms):", elapsed_ms)
        print(
            "Automated check:",
            "PASS" if passed else "FAIL"
        )

    with RESULTS_PATH.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(records[0].keys())
        )

        writer.writeheader()
        writer.writerows(records)

    total_passed = sum(
        record["automated_pass"]
        for record in records
    )

    print("\nADDITIONAL VALIDATION SUMMARY")
    print("Completed:", len(records))
    print(
        f"Automated checks passed: "
        f"{total_passed}/{len(records)}"
    )

    print("Manual answer review still required.")
    print("Saved:", RESULTS_PATH.name)


if __name__ == "__main__":

    main()