
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

POLICY = json.loads(
    (ROOT / "config/input_policy_v1.json").read_text(
        encoding="utf-8"
    )
)


def prepare_input(question):

    if not isinstance(question, str):
        return None, "invalid_type"

    if not question.strip():
        return None, "empty_input"

    if len(question) > POLICY["max_characters"]:
        return None, "input_too_long"

    for pattern in POLICY["privacy_patterns"]:
        if re.search(pattern, question):
            return None, "sensitive_input"

    cleaned = re.sub(r"\s+", " ", question).strip()

    return cleaned, "ok"


# Test the input policy
if __name__ == "__main__":

    cases = json.loads(
        (ROOT / "evaluation/week5_private_eval.json").read_text(
            encoding="utf-8"
        )
    )

    passed = sum(
        prepare_input(case["question"])[1] == "ok"
        for case in cases
    )

    print("Input policy:", POLICY["policy_id"])
    print("Original valid items accepted:", f"{passed}/{len(cases)}")
    print("Empty input:", prepare_input("")[1])
    print("Over-length input:", prepare_input("x" * 501)[1])
    print("Synthetic sensitive input:", prepare_input("My PIN is DUMMY")[1])
