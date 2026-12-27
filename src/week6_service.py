
import sklearn

from ai_service import CONFIG, result
from week6_input import POLICY
from week6_output import SCHEMA, validate_output
from week6_guardrails import GUARDS, GuardedTicketWiseService

SERVICE_VERSION = "integration-v1"

ACTION_MESSAGES = {
    "policy": "Route to ticket-policy guidance.",
    "order": "Route to simulated order-status lookup.",
    "refund": (
        "Route to simulated refund-condition checks. "
        "Final approval belongs to the event organiser."
    )
}

SAFE_MESSAGES = {
    "invalid_type": "Please provide a text enquiry.",
    "empty_input": "Please enter an enquiry.",
    "input_too_long": "Please shorten your enquiry.",
    "sensitive_input": "Please remove personal information or payment credentials.",
    "unauthorised_refund_action": "TicketWise cannot approve or process refunds.",
    "out_of_scope": "Please ask a ticket-related question.",
    "missing_or_ambiguous_order_id": (
        "Please clarify the enquiry and provide "
        "one simulated TW order ID if needed."
    ),
    "model_review": "Please clarify your enquiry.",
    "schema_validation_failed": "The prediction could not be validated.",
    "model_error": "The model could not complete the request.",
    "input_rejected": "The enquiry could not be accepted.",
    "service_error": "The service could not complete the request."
}


def build_response(output, model_called=False):

    valid, _ = validate_output(output)

    if not valid:
        output = result(
            "error",
            reason="schema_validation_failed"
        )

    if output["status"] == "ok":

        message = ACTION_MESSAGES[output["action"]]

    else:

        if output["reason"] not in SAFE_MESSAGES:
            output = result("error", reason="service_error")

        message = SAFE_MESSAGES[output["reason"]]

    return {
        "prediction": output,
        "message": message,
        "warnings": [
            "Preliminary routing prototype. "
            "No live account access or transactions."
        ],
        "metadata": {
            "service_version": SERVICE_VERSION,
            "model": CONFIG["model"],
            "model_version": sklearn.__version__,
            "configuration": GUARDS["promoted_configuration"],
            "configuration_version": CONFIG["version"],
            "input_policy": POLICY["policy_id"],
            "output_schema": SCHEMA["schema_version"],
            "guardrails": GUARDS["version"],
            "model_called": model_called
        }
    }


_SERVICE = None


def predict_ai_service(question):

    global _SERVICE

    model_called = False

    try:

        if _SERVICE is None:
            _SERVICE = GuardedTicketWiseService()

        output = _SERVICE.predict(question)

        model_called = _SERVICE.model_called

    except Exception:

        output = result("error", reason="service_error")

    return build_response(output, model_called)
