import csv
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src"))

import week7_service

from week7_rag import TicketWiseRAG


EVAL = ROOT / "evaluation"

with (EVAL / "week7_v2_results.csv").open(
    encoding="utf-8-sig",
    newline=""
) as file:

    previous = list(csv.DictReader(file))


failed_cases = [
    row for row in previous

    if row["service"] == "V2"
    and row["actual_action"] == "policy"
    and row["actual_guidance"] == "insufficient_evidence"
    and (
        row["test_type"] == "baseline"
        or row["expected_guidance"] == "answered"
    )
]


service = TicketWiseRAG()

week7_service._RAG_SERVICE = service

original_generate = service.generate

records = []


for case in failed_cases:

    diagnostic = {
        "selected_passage_id": "",
        "selected_passage": "",
        "verification_answerable": ""
    }

    def inspect_generation(
        system,
        prompt,
        output_format
    ):

        result = original_generate(
            system, prompt, output_format
        )

        if "passage_id" in result:

            diagnostic["selected_passage_id"] = (
                result["passage_id"]
            )

        if "answerable" in result:

            diagnostic["selected_passage"] = (
                prompt.split("Passage: ", 1)[-1]
                .rsplit("\nAnswer:", 1)[0]
            )

            diagnostic["verification_answerable"] = (
                result["answerable"]
            )

        return result

    service.generate = inspect_generation

    response = week7_service.predict_ai_service_v2(
        case["question"]
    )

    guidance = response["policy_guidance"]

    records.append({
        "case_id": case["item_id"],
        "question": case["question"],
        "original_guidance": case["actual_guidance"],
        "selected_passage_id": (
            diagnostic["selected_passage_id"]
        ),
        "selected_passage": (
            diagnostic["selected_passage"]
        ),
        "verification_answerable": (
            diagnostic["verification_answerable"]
        ),
        "retest_guidance": (
            guidance["status"] if guidance else None
        ),
        "reason": (
            guidance["reason"] if guidance else None
        )
    })

    print("\nCASE:", case["item_id"])
    print("Question:", case["question"])
    print("Selected passage:", diagnostic["selected_passage"])
    print(
        "Verification decision:",
        diagnostic["verification_answerable"]
    )
    print(
        "Retest outcome:",
        guidance["status"] if guidance else None
    )


service.generate = original_generate


with (EVAL / "week7_failure_diagnostics.csv").open(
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

print("\nDiagnosed cases:", len(records))
print("Saved: week7_failure_diagnostics.csv")