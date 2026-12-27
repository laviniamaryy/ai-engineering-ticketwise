
import json
import hashlib
import platform

from datetime import datetime
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def file_hash(relative_path):

    path = ROOT / relative_path

    if not path.is_file():
        raise FileNotFoundError(relative_path)

    return hashlib.sha256(path.read_bytes()).hexdigest()


dependencies = {
    package: version(package)
    for package in [
        "scikit-learn",
        "numpy",
        "scipy",
        "joblib",
        "threadpoolctl"
    ]
}

requirements_path = ROOT / "config/week6_requirements.txt"

requirements_path.write_text(
    "\n".join(
        f"{package}=={number}"
        for package, number in dependencies.items()
    ) + "\n",
    encoding="utf-8"
)


public_files = [
    "docs/week5_model_selection_decision_record.md",
    "docs/week4_data_quality_report.md",
    "evaluation/week5_router.py",
    "src/week6_model.py",
    "src/week6_input.py",
    "src/ai_service.py",
    "src/week6_output.py",
    "src/week6_guardrails.py",
    "src/week6_service.py",
    "config/input_policy_v1.json",
    "config/integration_configs_v1.json",
    "config/output_schema_v1.json",
    "config/guardrails_v1.json",
    "config/week6_requirements.txt",
    "notebooks/week6_ai_integration.py",
    "notebooks/week6_security_tests.py",
    "notebooks/week6_regression_tests.py",
    "notebooks/week6_bundle.py",
    "evaluation/week6_configuration_summary.csv",
    "evaluation/week6_security_tests.csv",
    "evaluation/week6_integration_summary.csv"
]

private_files = [
    "evaluation/week5_private_eval.json",
    "evaluation/week5_evaluation_results.csv",
    "evaluation/week6_configuration_comparison.csv",
    "evaluation/week6_integration_results.csv"
]

bundle = {
    "bundle_id": "ticketwise-week6",
    "version": "1.0",
    "owner": "Lavinia Mary A/P Ebenazer Arulraj",
    "created_at": datetime.now().astimezone().isoformat(),

    "change_reason": (
        "Integrate the Topic 5 intent classifier with input "
        "validation, output validation and guardrails."
    ),

    "model": {
        "name": "MultinomialNB",
        "version": dependencies["scikit-learn"],
        "access": "Local CPU",
        "preprocessing": "TF-IDF",
        "training_source": "evaluation/week5_router.py",
        "decision_status": "Provisional"
    },

    "configuration": {
        "selected": "V1",
        "version": "1.0",
        "file": "config/integration_configs_v1.json"
    },

    "controls": {
        "input_policy": "input-policy-v1",
        "output_schema": "output-schema-v1",
        "guardrails": "guardrails-v1"
    },

    "data": {
        "quality_gate": "GO WITH CONDITIONS",
        "prepared_data": "data/prepared_chunks_clean.jsonl",
        "audited_source": "data/pipeline_v1/documents/prepared_text.jsonl",
        "lineage_manifest": "data/pipeline_v1/documents/pipeline_manifest.json",
        "evaluation_scope": "Synthetic enquiries and simulated order IDs only"
    },

    "evaluation": {
        "baseline_items": 10,
        "security_cases": 8,
        "metric": "Exact expected action and status",
        "security_specification": "notebooks/week6_security_tests.py",
        "summary": "evaluation/week6_integration_summary.csv"
    },

    "service": {
        "version": "integration-v1",
        "file": "src/week6_service.py",
        "callable": "predict_ai_service",
        "status": "Provisional"
    },

    "runtime": {
        "python": platform.python_version(),
        "platform": platform.system(),
        "dependencies": dependencies
    },

    "limitations": [
        "S04 false refusal remains unresolved.",
        "Document-grounded answer generation is pending.",
        "Order lookup and refund-condition tools are not yet executed."
    ],

    "public_file_hashes": {
        path: file_hash(path)
        for path in public_files
    },

    "private_evidence_hashes": {
        path: file_hash(path)
        for path in private_files
    }
}

output_path = ROOT / "config/integration_bundle_v1.json"

output_path.write_text(
    json.dumps(bundle, indent=2),
    encoding="utf-8"
)

print("Integration bundle created successfully.")
print("Selected configuration:", bundle["configuration"]["selected"])
print("Public artefacts verified:", len(public_files))
print("Private evidence files verified:", len(private_files))
print("Saved:", output_path.name)
print("Saved:", requirements_path.name)
