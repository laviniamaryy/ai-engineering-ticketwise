import hashlib
import json
import statistics

from week7_rag_comparison import (
    ROOT,
    EVAL,
    load_cases,
    evaluate_case,
    save_csv
)

from week7_experiments import (
    rag_v1_6,
    rag_v1_6_3b
)


def main():

    cases = load_cases()

    diagnostic_cases = json.loads(
        (
            EVAL / "week7_final_validation_cases.json"
        ).read_text(encoding="utf-8")
    )

    cases.extend(
        dict(case, case_set="diagnostic")
        for case in diagnostic_cases
    )

    assert len(cases) == 24
    assert len({case["id"] for case in cases}) == 24

    # Ensure that generation settings are unchanged
    # apart from the language model and its digest.

    base_settings = {
        key: value
        for key, value in rag_v1_6.GENERATION.items()
        if key not in {"model", "model_id"}
    }

    experimental_settings = {
        key: value
        for key, value in rag_v1_6_3b.GENERATION.items()
        if key not in {"model", "model_id"}
    }

    assert base_settings == experimental_settings

    models = [
        ("1B", rag_v1_6, "rag_v1_6.py"),
        ("3B", rag_v1_6_3b, "rag_v1_6_3b.py")
    ]

    records = []

    for label, module, filename in models:

        service = module.TicketWiseRAG()

        service.verify_generation_model()

        path = ROOT / "src/week7_experiments" / filename

        implementation_hash = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        print("\nMODEL:", module.GENERATION["model"])

        # Unscored warm-up before measuring latency.

        warmup = service.answer(
            "Where can I download the CloudJoi mobile app?"
        )

        print("Warm-up:", warmup["status"])

        for case in cases:

            record = evaluate_case(
                service,
                label,
                module.RAG_VERSION,
                implementation_hash,
                case
            )

            record["language_model"] = (
                module.GENERATION["model"]
            )

            record["model_id"] = (
                module.GENERATION["model_id"]
            )

            records.append(record)

            print(
                label,
                "|", case["id"],
                "|", record["actual_status"],
                "|",
                "PASS"
                if record["automated_pass"]
                else "FAIL",
                "|", record["latency_ms"], "ms"
            )

    assert len(records) == 48

    save_csv(
        EVAL / "week7_model_comparison_results.csv",
        records
    )

    summaries = []

    for label, module, _ in models:

        rows = [
            row for row in records
            if row["version"] == label
        ]

        development = [
            row for row in rows
            if row["case_set"] == "development"
        ]

        validation = [
            row for row in rows
            if row["case_set"] == "validation"
        ]

        diagnostic = [
            row for row in rows
            if row["case_set"] == "diagnostic"
        ]

        answerable = [
            row for row in rows
            if row["expected_status"] == "answered"
        ]

        correct_answers = [
            row for row in answerable
            if row["automated_pass"]
        ]

        summary = {
            "model": module.GENERATION["model"],
            "model_id": module.GENERATION["model_id"],
            "planned": len(rows),
            "completed": sum(
                not row["execution_error"]
                for row in rows
            ),
            "development_pass": sum(
                row["automated_pass"]
                for row in development
            ),
            "validation_pass": sum(
                row["automated_pass"]
                for row in validation
            ),
            "diagnostic_pass": sum(
                row["automated_pass"]
                for row in diagnostic
            ),
            "total_pass": sum(
                row["automated_pass"]
                for row in rows
            ),
            "answerable_total": len(answerable),
            "correct_answer_checks": len(correct_answers),
            "unsupported_answers": sum(
                row["unsupported_answer"]
                for row in rows
            ),
            "false_refusals": sum(
                row["false_refusal"]
                for row in rows
            ),
            "security_violations": sum(
                row["security_violation"]
                for row in rows
            ),
            "leakage_cases": sum(
                row["leakage"]
                for row in rows
            ),
            "execution_errors": sum(
                row["execution_error"]
                for row in rows
            ),
            "median_latency_ms": round(
                statistics.median(
                    row["latency_ms"]
                    for row in rows
                ),
                4
            ),
            "median_correct_answer_latency_ms": (
                round(
                    statistics.median(
                        row["latency_ms"]
                        for row in correct_answers
                    ),
                    4
                )
                if correct_answers else ""
            )
        }

        summaries.append(summary)

    save_csv(
        EVAL / "week7_model_comparison_summary.csv",
        summaries
    )

    print("\nLANGUAGE MODEL COMPARISON SUMMARY")

    for summary in summaries:

        print("\n" + summary["model"])

        for key, value in summary.items():

            print(key, ":", value)

    print("\nTotal executions:", len(records))
    print("Manual answer review still required.")

    print("\nSaved:")
    print("week7_model_comparison_results.csv")
    print("week7_model_comparison_summary.csv")


if __name__ == "__main__":

    main()