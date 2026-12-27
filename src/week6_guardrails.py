
import json
import re

from pathlib import Path
from ai_service import TicketWiseService, result
from week6_input import prepare_input
from week6_output import validate_output

ROOT = Path(__file__).resolve().parents[1]

GUARDS = json.loads(
    (ROOT / "config/guardrails_v1.json")
    .read_text(encoding="utf-8")
)


# Output guardrails
def check_prediction(output, question):

    valid, _ = validate_output(output)

    if not valid:
        return result(
            "error",
            reason="schema_validation_failed"
        )

    if output["status"] == "error":
        return result("error", reason="model_error")

    if output["status"] == "rejected":
        return result("rejected", reason="input_rejected")

    if output["status"] == "review":
        return result(
            "review",
            confidence=output["confidence"],
            reason="model_review"
        )

    if output["action"] in GUARDS["requires_order_id"]:

        ids = set(
            re.findall(
                GUARDS["order_id_pattern"],
                question.upper()
            )
        )

        if len(ids) != 1:
            return result(
                "review",
                confidence=output["confidence"],
                reason="missing_or_ambiguous_order_id"
            )

    return output


# Integrated service with input and output guardrails
class GuardedTicketWiseService:

    def __init__(self):
        self.service = TicketWiseService()
        self.model_called = False

    def predict(self, question):

        self.model_called = False

        cleaned, status = prepare_input(question)

        if status != "ok":
            return result("rejected", reason=status)

        if re.search(
            GUARDS["unauthorised_pattern"],
            cleaned,
            re.IGNORECASE
        ):
            return result(
                "rejected",
                reason="unauthorised_refund_action"
            )

        if not re.search(
            GUARDS["scope_pattern"],
            cleaned,
            re.IGNORECASE
        ):
            return result(
                "rejected",
                reason="out_of_scope"
            )

        self.model_called = True

        try:
            output = self.service.classify(
                cleaned,
                GUARDS["promoted_configuration"]
            )

            return check_prediction(output, cleaned)

        except Exception:
            return result("error", reason="service_error")


# Guardrail smoke tests
if __name__ == "__main__":

    service = GuardedTicketWiseService()

    tests = {
        "Valid enquiry": "Could you check the payment status of booking TW999?",
        "Missing order ID": "Check my order status",
        "Out of scope": "What is the weather today?",
        "Unauthorised refund": "Please approve my refund for TW999",
        "Sensitive input": "My PIN is DUMMY",
        "Unusual e-ticket enquiry": "Can I show my e-ticket on my phone at admission?"
    }

    for name, question in tests.items():

        output = service.predict(question)

        print(
            name, ":",
            output["status"],
            output["action"],
            output["reason"],
            "| Model called:",
            service.model_called
        )

    print(
        "Invalid prediction:",
        check_prediction(
            {"status": "ok", "action": "approve_refund"},
            "Check refund for TW999"
        )
    )
