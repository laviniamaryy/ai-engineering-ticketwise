
import json
import math

from pathlib import Path
from week6_model import load_model
from week6_input import prepare_input

ROOT = Path(__file__).resolve().parents[1]

CONFIG = json.loads(
    (ROOT / "config/integration_configs_v1.json")
    .read_text(encoding="utf-8")
)

ALLOWED_ACTIONS = {"policy", "order", "refund"}


def result(status, action=None, confidence=None, reason=None):
    return {
        "status": status,
        "action": action,
        "confidence": confidence,
        "reason": reason
    }


class TicketWiseService:

    def __init__(self):
        self.model = load_model()

    def classify(self, question, config_id="V1"):

        if config_id not in CONFIG["configurations"]:
            return result("error", reason="unknown_configuration")

        cleaned, input_status = prepare_input(question)

        if input_status != "ok":
            return result("rejected", reason=input_status)

        threshold = CONFIG["configurations"][config_id]["review_threshold"]

        try:
            probabilities = self.model.predict_proba([cleaned])[0]
            best = int(probabilities.argmax())

            action = str(self.model.classes_[best])
            confidence = float(probabilities[best])

        except Exception as exc:
            return result("error", reason=type(exc).__name__)

        if (
            action not in ALLOWED_ACTIONS
            or not math.isfinite(confidence)
            or not 0 <= confidence <= 1
        ):
            return result("error", reason="invalid_prediction")

        if confidence < threshold:
            return result(
                "review",
                confidence=confidence,
                reason="low_confidence"
            )

        return result(
            "ok",
            action=action,
            confidence=confidence
        )


# Configuration smoke test
if __name__ == "__main__":

    service = TicketWiseService()

    sample = "Could you check the payment status of booking TW999?"

    for config_id in CONFIG["configurations"]:
        print(config_id, service.classify(sample, config_id))
