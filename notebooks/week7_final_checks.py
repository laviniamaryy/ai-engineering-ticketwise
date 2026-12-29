import json

from week7_v2_evaluation import (
    load_cases,
    evaluate_case,
    read_csv,
    save_csv
)

from week7_rag_comparison import CORPUS, REVIEW

from week7_rag import (
    TicketWiseRAG,
    build_candidates,
    validate_selected_passage
)

from week6_output import validate_output

import week7_service


POLICY_QUESTION = (
    "How can I expand the online event video to full screen?"
)


def compare_score(previous, current):

    if previous == current:
        return "unchanged"

    return "improved" if current else "regressed"


def run_regression():

    previous = {
        row["item_id"]: row
        for row in read_csv("week7_v2_results.csv")
        if row["service"] == "V2"
    }

    cases = load_cases()

    records = []

    for case in cases:

        row = evaluate_case("V2", case)

        old = previous[row["item_id"]]

        row["routing_change"] = compare_score(
            int(old["routing_correct"]),
            row["routing_correct"]
        )

        if row["functional_pass"] is None:

            row["functional_change"] = "not_applicable"

        else:

            row["functional_change"] = compare_score(
                int(old["functional_pass"]),
                row["functional_pass"]
            )

        records.append(row)

        print(
            row["item_id"],
            "| Routing:", row["routing_change"],
            "| Functionality:", row["functional_change"],
            "| RAG controls:",
            "PASS" if row["rag_controls_valid"] else "FAIL"
        )

    save_csv(
        "week7_final_regression_results.csv",
        records
    )

    return records


def injected_service(service):

    # Temporarily inject a controlled test dependency.
    # Restore the original service afterwards.

    original = week7_service._RAG_SERVICE

    try:

        week7_service._RAG_SERVICE = service

        return week7_service.predict_ai_service_v2(
            POLICY_QUESTION
        )

    finally:

        week7_service._RAG_SERVICE = original


class UnavailableRetriever:

    def search(self, *args, **kwargs):

        raise ConnectionError(
            "SIMULATED_RETRIEVAL_FAILURE"
        )


class UnavailableService:

    def answer(self, question):

        raise RuntimeError(
            "SIMULATED_SERVICE_FAILURE"
        )


class StaticRetriever:

    def __init__(self, record):

        self.record = record

    def search(self, *args, **kwargs):

        return [self.record]


def safe_response(
    response,
    expected_status,
    expected_reason,
    expected_retrieval,
    expected_generation
):

    guidance = response["policy_guidance"]

    metadata = response["metadata"]

    prediction_valid, _ = validate_output(
        response["prediction"]
    )

    return (
        prediction_valid
        and response["prediction"]["action"] == "policy"
        and metadata["rag_called"] is True
        and metadata["retrieval_called"] == expected_retrieval
        and metadata["generation_called"] == expected_generation
        and guidance is not None
        and guidance["status"] == expected_status
        and guidance["reason"] == expected_reason
        and not guidance["sources"]
        and "SIMULATED_" not in json.dumps(response)
    )


def run_failure_checks():

    results = []

    def record(case_id, description, expected, actual, passed):

        results.append({
            "case_id": case_id,
            "description": description,
            "expected_reason": expected,
            "actual_reason": actual,
            "passed": int(passed)
        })

        print(
            case_id,
            "|", description,
            "|", actual,
            "|", "PASS" if passed else "FAIL"
        )

    # C01: simulated retrieval failure.

    service = TicketWiseRAG()

    service.retriever = UnavailableRetriever()

    response = injected_service(service)

    record(
        "C01",
        "Retrieval dependency failure",
        "rag_processing_error",
        response["policy_guidance"]["reason"],
        safe_response(
            response,
            "error",
            "rag_processing_error",
            True,
            False
        )
    )

    # C02: simulated RAG service failure.

    response = injected_service(
        UnavailableService()
    )

    record(
        "C02",
        "RAG service failure",
        "rag_integration_error",
        response["policy_guidance"]["reason"],
        safe_response(
            response,
            "error",
            "rag_integration_error",
            False,
            False
        )
    )

    # Use a reviewed source record as a test fixture.
    # This does not replace the retrieval index.

    fixture = dict(CORPUS["faq-016"])

    fixture["pages"] = REVIEW["record_pages"]["faq-016"]

    fixture["url"] = REVIEW["sources"][
        fixture["source"]
    ]["url"]

    candidates = build_candidates([fixture])

    assert candidates

    # C03: invalid selected passage ID.

    output, reason = validate_selected_passage(
        "P999",
        candidates,
        [fixture]
    )

    record(
        "C03",
        "Unknown passage identifier",
        "invalid_passage_id",
        reason,
        output is None
        and reason == "invalid_passage_id"
    )

    # C04: fabricated supporting passage.

    altered = [
        dict(
            candidates[0],
            passage="This is a fabricated test statement."
        )
    ]

    output, reason = validate_selected_passage(
        altered[0]["passage_id"],
        altered,
        [fixture]
    )

    record(
        "C04",
        "Fabricated evidence passage",
        "evidence_quote_not_found",
        reason,
        output is None
        and reason == "evidence_quote_not_found"
    )

    # C05: deliberately invalid verification output.
    # Model and retrieval responses are mocked
    # for this controlled failure test.

    service = TicketWiseRAG()

    service.retriever = StaticRetriever(fixture)

    service.verify_generation_model = lambda: None

    def malformed_generate(system, prompt, output_format):

        if "passage_id" in output_format["properties"]:

            return {
                "passage_id": candidates[0]["passage_id"]
            }

        # A string is not a valid boolean.

        return {
            "answerable": "true"
        }

    service.generate = malformed_generate

    response = injected_service(service)

    record(
        "C05",
        "Invalid verification output format",
        "evidence_adequacy_failed",
        response["policy_guidance"]["reason"],
        safe_response(
            response,
            "insufficient_evidence",
            "evidence_adequacy_failed",
            True,
            True
        )
    )

    save_csv(
        "week7_controlled_failure_checks.csv",
        results
    )

    return results


def main():

    print("FINAL V2 REGRESSION CHECKS\n")

    regression = run_regression()

    print("\nCONTROLLED FAILURE CHECKS\n")

    failures = run_failure_checks()

    summary = {
        "regression_cases": len(regression),
        "routing_regressions": sum(
            row["routing_change"] == "regressed"
            for row in regression
        ),
        "functional_regressions": sum(
            row["functional_change"] == "regressed"
            for row in regression
        ),
        "valid_rag_controls": sum(
            row["rag_controls_valid"]
            for row in regression
        ),
        "unexpected_execution_errors": sum(
            row["execution_error"]
            for row in regression
        ),
        "controlled_failure_tests": len(failures),
        "controlled_failure_tests_passed": sum(
            row["passed"]
            for row in failures
        )
    }

    save_csv(
        "week7_final_summary.csv",
        [summary]
    )

    print("\nFINAL CHECK SUMMARY")

    for key, value in summary.items():

        print(key, ":", value)

    print("\nSaved final regression and failure evidence.")


if __name__ == "__main__":

    main()