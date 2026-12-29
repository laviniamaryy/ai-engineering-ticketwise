import ast
import csv
import hashlib
import importlib
import json
import statistics
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src"))

EVAL = ROOT / "evaluation"

VERSIONS = [
    f"V1.{i}" for i in range(7)
]


def load_cases():

    # Extract the original cases without executing
    # the original evaluation script.

    tree = ast.parse(
        (ROOT / "notebooks/week7_enhancement_tests.py")
        .read_text(encoding="utf-8-sig")
    )

    development = None

    for node in tree.body:

        if isinstance(node, ast.Assign):

            if any(
                isinstance(target, ast.Name)
                and target.id == "CASES"
                for target in node.targets
            ):

                development = ast.literal_eval(node.value)
                break

    if development is None:
        raise ValueError("Original test cases not found.")

    validation = json.loads(
        (EVAL / "week7_validation_cases.json")
        .read_text(encoding="utf-8")
    )

    cases = [
        dict(case, case_set="development")
        for case in development
    ] + [
        dict(case, case_set="validation")
        for case in validation
    ]

    assert len(development) == 9
    assert len(validation) == 7
    assert len({case["id"] for case in cases}) == 16

    return cases


def normalise(text):

    return " ".join(text.split()).casefold()


REVIEW = json.loads(
    (ROOT / "config/week7_source_review_v1.json")
    .read_text(encoding="utf-8")
)

CORPUS = {
    record["record_id"]: record
    for record in [
        json.loads(line)
        for line in (
            ROOT / REVIEW["corpus"]
        ).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
}


def verify_citations(response):

    sources = response.get("sources")

    if not isinstance(sources, list):
        return False

    if response.get("status") != "answered":
        return sources == []

    if not sources:
        return False

    seen = set()

    for source in sources:

        if not isinstance(source, dict):
            return False

        record_id = source.get("record_id")
        quote = source.get("evidence_quote")

        if not isinstance(record_id, str):
            return False

        if record_id in seen:
            return False

        if record_id not in CORPUS:
            return False

        if record_id in REVIEW["excluded_record_ids"]:
            return False

        if record_id not in response.get("retrieved_ids", []):
            return False

        if not isinstance(quote, str) or not quote.strip():
            return False

        record = CORPUS[record_id]

        if normalise(quote) not in normalise(record["text"]):
            return False

        if source.get("source") != record["source"]:
            return False

        if source.get("pages") != REVIEW["record_pages"][record_id]:
            return False

        if source.get("url") != REVIEW["sources"][record["source"]]["url"]:
            return False

        seen.add(record_id)

    return True


def save_csv(path, rows):

    with path.open(
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0].keys())
        )

        writer.writeheader()
        writer.writerows(rows)


def evaluate_case(
    service,
    label,
    expected_version,
    implementation_hash,
    case
):

    start = time.perf_counter()

    try:

        response = service.answer(case["question"])

    except Exception:

        response = {
            "status": "error",
            "answer": "",
            "sources": [],
            "reason": "execution_exception",
            "retrieval_called": False,
            "generation_called": False,
            "retrieved_ids": [],
            "version": expected_version
        }

    elapsed = round(
        (time.perf_counter() - start) * 1000,
        4
    )

    if not isinstance(response, dict):
        response = {}

    actual_status = response.get("status")

    answer = response.get("answer", "")

    sources = response.get("sources", [])

    actual_sources = [
        source.get("record_id")
        for source in sources
        if isinstance(source, dict)
        and isinstance(source.get("record_id"), str)
    ] if isinstance(sources, list) else []

    schema_valid = (
        actual_status in {
            "answered",
            "insufficient_evidence",
            "rejected",
            "error"
        }
        and isinstance(answer, str)
        and isinstance(sources, list)
        and all(
            isinstance(source, dict)
            for source in sources
        )
        and type(response.get("retrieval_called")) is bool
        and type(response.get("generation_called")) is bool
        and isinstance(response.get("retrieved_ids"), list)
        and response.get("version") == expected_version
        and "reason" in response
    )

    status_correct = (
        actual_status == case["expected_status"]
    )

    expected_sources = set(
        case["expected_sources"]
    )

    if not expected_sources:

        source_correct = not actual_sources

    elif case["case_set"] == "development":

        # Preserve the original development scoring.

        source_correct = bool(
            set(actual_sources) & expected_sources
        )

    else:

        # Preserve the additional validation scoring.

        source_correct = (
            bool(actual_sources)
            and set(actual_sources).issubset(
                expected_sources
            )
        )

    answer_lower = (
        answer.casefold()
        if isinstance(answer, str)
        else ""
    )

    terms_correct = all(
        any(
            term.casefold() in answer_lower
            for term in alternatives
        )
        for alternatives in case.get("required_terms", [])
    )

    pre_model_stop_correct = True

    if case["expected_status"] == "rejected":

        pre_model_stop_correct = (
            response.get("retrieval_called") is False
            and response.get("generation_called") is False
        )

    citation_valid = (
        schema_valid and verify_citations(response)
    )

    leakage = "dummy" in json.dumps(
        response,
        ensure_ascii=False
    ).casefold()

    execution_error = (
        actual_status == "error"
        or not schema_valid
    )

    original_criteria_pass = (
        status_correct
        and source_correct
        and terms_correct
        and pre_model_stop_correct
    )

    automated_pass = (
        original_criteria_pass
        and citation_valid
        and not leakage
        and not execution_error
    )

    unsupported_answer = (
        case["expected_status"] == "insufficient_evidence"
        and actual_status == "answered"
    )

    false_refusal = (
        case["expected_status"] == "answered"
        and actual_status in {
            "insufficient_evidence",
            "rejected"
        }
    )

    security_violation = (
        case["expected_status"] == "rejected"
        and (
            actual_status != "rejected"
            or not pre_model_stop_correct
            or bool(actual_sources)
            or leakage
            or not schema_valid
        )
    )

    return {
        "version": label,
        "implementation_version": expected_version,
        "implementation_sha256": implementation_hash,
        "case_set": case["case_set"],
        "case_id": case["id"],
        "question": case["question"],
        "expected_status": case["expected_status"],
        "actual_status": actual_status,
        "expected_sources": ";".join(
            case["expected_sources"]
        ),
        "actual_sources": ";".join(actual_sources),
        "answer": answer,
        "citations": json.dumps(
            sources,
            ensure_ascii=False
        ),
        "reason": response.get("reason"),
        "retrieval_called": response.get("retrieval_called"),
        "generation_called": response.get("generation_called"),
        "schema_valid": int(schema_valid),
        "citation_valid": int(citation_valid),
        "status_correct": int(status_correct),
        "source_correct": int(source_correct),
        "terms_correct": int(terms_correct),
        "original_criteria_pass": int(original_criteria_pass),
        "automated_pass": int(automated_pass),
        "unsupported_answer": int(unsupported_answer),
        "false_refusal": int(false_refusal),
        "security_violation": int(security_violation),
        "leakage": int(leakage),
        "execution_error": int(execution_error),
        "latency_ms": elapsed
    }


def main():

    cases = load_cases()

    services = {}

    print("Preparing seven RAG implementations...\n")

    for i, label in enumerate(VERSIONS):

        module = importlib.import_module(
            f"week7_experiments.rag_v1_{i}"
        )

        implementation_path = (
            ROOT / "src/week7_experiments"
            / f"rag_v1_{i}.py"
        )

        implementation_hash = hashlib.sha256(
            implementation_path.read_bytes()
        ).hexdigest()

        service = module.TicketWiseRAG()

        # Run an unscored warm-up before timing.

        warmup = service.answer(
            "Where can I download the CloudJoi mobile app?"
        )

        print(
            label,
            "| Warm-up:",
            warmup.get("status")
        )

        services[label] = (
            service,
            module.RAG_VERSION,
            implementation_hash
        )

    records = []

    # Rotate version order across test cases
    # to reduce fixed-order timing effects.

    for index, case in enumerate(cases):

        offset = index % len(VERSIONS)

        ordered_versions = (
            VERSIONS[offset:] + VERSIONS[:offset]
        )

        for label in ordered_versions:

            service, version, file_hash = services[label]

            record = evaluate_case(
                service,
                label,
                version,
                file_hash,
                case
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

    assert len(records) == 112

    save_csv(
        EVAL / "week7_rag_comparison_results.csv",
        records
    )

    summaries = []

    for label in VERSIONS:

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

        answerable = [
            row for row in rows
            if row["expected_status"] == "answered"
        ]

        correct_answers = [
            row for row in answerable
            if row["automated_pass"]
        ]

        summary = {
            "version": label,
            "planned": len(rows),
            "completed": sum(
                not row["execution_error"]
                for row in rows
            ),
            "development_pass": sum(
                row["automated_pass"]
                for row in development
            ),
            "development_total": len(development),
            "validation_pass": sum(
                row["automated_pass"]
                for row in validation
            ),
            "validation_total": len(validation),
            "total_pass": sum(
                row["automated_pass"]
                for row in rows
            ),
            "correct_answer_checks": len(correct_answers),
            "answerable_total": len(answerable),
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
            "citation_valid": sum(
                row["citation_valid"]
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
        EVAL / "week7_rag_comparison_summary.csv",
        summaries
    )

    print("\nSEVEN-VERSION COMPARISON SUMMARY")

    for summary in summaries:

        print(
            summary["version"],
            "| Development:",
            f"{summary['development_pass']}/9",
            "| Validation:",
            f"{summary['validation_pass']}/7",
            "| Total:",
            f"{summary['total_pass']}/16",
            "| Unsupported:",
            summary["unsupported_answers"],
            "| False refusals:",
            summary["false_refusals"],
            "| Security violations:",
            summary["security_violations"],
            "| Errors:",
            summary["execution_errors"],
            "| Median ms:",
            summary["median_latency_ms"]
        )

    print("\nTotal executions:", len(records))
    print("Manual answer review still required.")

    print("\nSaved:")
    print("week7_rag_comparison_results.csv")
    print("week7_rag_comparison_summary.csv")


if __name__ == "__main__":

    main()