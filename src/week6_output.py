
import json
import math

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SCHEMA = json.loads(
    (ROOT / "config/output_schema_v1.json")
    .read_text(encoding="utf-8")
)


def validate_output(output):

    if not isinstance(output, dict):
        return False, "invalid_output_type"

    if set(output) != set(SCHEMA["required_fields"]):
        return False, "invalid_fields"

    status = output["status"]

    if (
        not isinstance(status, str)
        or status not in SCHEMA["status_rules"]
    ):
        return False, "invalid_status"

    rules = SCHEMA["status_rules"][status]

    action = output["action"]
    confidence = output["confidence"]
    reason = output["reason"]

    if rules["action"] == "allowed":

        if (
            not isinstance(action, str)
            or action not in SCHEMA["allowed_actions"]
        ):
            return False, "invalid_action"

    elif action is not None:
        return False, "action_not_allowed"

    lower, upper = SCHEMA["confidence_range"]

    bounded = (
        type(confidence) in (int, float)
        and math.isfinite(confidence)
        and lower <= confidence <= upper
    )

    if rules["confidence"] == "bounded" and not bounded:
        return False, "invalid_confidence"

    if (
        rules["confidence"] == "bounded_or_null"
        and confidence is not None
        and not bounded
    ):
        return False, "invalid_confidence"

    if (
        rules["confidence"] == "null"
        and confidence is not None
    ):
        return False, "unexpected_confidence"

    if rules["reason"] == "null" and reason is not None:
        return False, "unexpected_reason"

    if rules["reason"] == "required" and (
        not isinstance(reason, str) or not reason.strip()
    ):
        return False, "missing_reason"

    return True, "valid"


# Test the output schema
if __name__ == "__main__":

    from ai_service import TicketWiseService

    service = TicketWiseService()

    question = "Could you check the payment status of booking TW999?"

    valid = service.classify(question, "V1")
    review = service.classify(question, "V3")

    tests = {
        "Valid model output": valid,
        "Valid review output": review,
        "Invalid action": dict(valid, action="approve_refund"),
        "Invalid confidence": dict(valid, confidence=1.5),
        "Missing field": {"status": "ok", "action": "order"}
    }

    for name, output in tests.items():
        print(name, ":", validate_output(output))
