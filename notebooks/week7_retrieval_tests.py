import csv
import json
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(ROOT / "src"))

from week7_retrieval import TicketWiseRetriever, RETRIEVAL


CASES = [
    {
        "id": "R01",
        "question": "How long are seats held before my shopping basket expires?",
        "expected_ids": ["faq-001", "faq-004"]
    },
    {
        "id": "R02",
        "question": "Which mobile e-wallets can I use to pay?",
        "expected_ids": ["faq-005"]
    },
    {
        "id": "R03",
        "question": "What internet connection speed is recommended for watching a show in HD?",
        "expected_ids": ["faq-017"]
    },
    {
        "id": "R04",
        "question": "Can people watch one online event using the same passcode on two devices?",
        "expected_ids": ["faq-019"]
    },
    {
        "id": "R05",
        "question": "How soon should I expect acknowledgement after sending a purchase-related complaint?",
        "expected_ids": ["ticketing-terms-016"]
    },
    {
        "id": "R06",
        "question": "Does a purchased event ticket include hotel accommodation?",
        "expected_ids": []
    },
    {
        "id": "R07",
        "question": "What is the capital of Canada?",
        "expected_ids": []
    }
]


baseline = json.loads(
    (ROOT / "evaluation/week5_private_eval.json").read_text(
        encoding="utf-8"
    )
)

baseline_questions = {
    " ".join(case["question"].lower().split())
    for case in baseline
}

assert all(
    " ".join(case["question"].lower().split())
    not in baseline_questions
    for case in CASES
), "Development questions overlap with the baseline."


retriever = TicketWiseRetriever()

rows = []

positive_scores = []
unsupported_scores = []

top_k_values = RETRIEVAL["candidate_top_k"]


for case in CASES:

    start = time.perf_counter()

    results = retriever.search(
        case["question"],
        top_k=max(top_k_values)
    )

    latency = (time.perf_counter() - start) * 1000

    top_score = results[0]["similarity"]

    if case["expected_ids"]:
        positive_scores.append(top_score)
    else:
        unsupported_scores.append(top_score)

    print(f"\n{case['id']} | {case['question']}")

    for k in top_k_values:

        selected = results[:k]

        ids = [
            item["record_id"]
            for item in selected
        ]

        scores = [
            round(item["similarity"], 5)
            for item in selected
        ]

        matched = [
            record_id
            for record_id in ids
            if record_id in case["expected_ids"]
        ]

        if case["expected_ids"]:
            target_hit = int(bool(matched))
        else:
            target_hit = "N/A"

        rows.append({
            "case_id": case["id"],
            "question": case["question"],
            "top_k": k,
            "expected_ids": ";".join(case["expected_ids"]),
            "retrieved_ids": ";".join(ids),
            "similarity_scores": ";".join(map(str, scores)),
            "target_hit": target_hit,
            "top_score": round(top_score, 5),
            "shared_query_latency_ms": round(latency, 3)
        })

        print(
            f"k={k} | IDs: {ids} | "
            f"Scores: {scores} | Target hit: {target_hit}"
        )


print("\nRETRIEVAL COMPARISON")

for k in top_k_values:

    positive_rows = [
        row for row in rows
        if row["top_k"] == k
        and row["target_hit"] != "N/A"
    ]

    hits = sum(
        row["target_hit"]
        for row in positive_rows
    )

    print(
        f"Top-k {k}: {hits}/{len(positive_rows)} "
        "known target cases retrieved"
    )


print(
    "Lowest positive top score:",
    round(min(positive_scores), 5)
)

print(
    "Highest unsupported top score:",
    round(max(unsupported_scores), 5)
)


output_path = ROOT / "evaluation/week7_retrieval_results.csv"

with output_path.open(
    "w",
    newline="",
    encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=list(rows[0])
    )

    writer.writeheader()
    writer.writerows(rows)


print("\nSaved retrieval comparison records:", len(rows))
print("Saved:", output_path.name)