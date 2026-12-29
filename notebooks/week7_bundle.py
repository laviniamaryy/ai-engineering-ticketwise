import csv
import json
import hashlib
import platform
import subprocess

from datetime import datetime
from importlib.metadata import version
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def file_hash(relative_path):
    path = ROOT / relative_path

    if not path.is_file():
        raise FileNotFoundError(relative_path)

    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_json(relative_path):
    return json.loads(
        (ROOT / relative_path).read_text(encoding="utf-8")
    )


def read_csv(relative_path):
    with (ROOT / relative_path).open(
        encoding="utf-8-sig",
        newline=""
    ) as file:
        return list(csv.DictReader(file))


def git_command(*args):
    return subprocess.run(
        ["git", *args],
        cwd=ROOT,
        capture_output=True,
        text=True
    )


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


rag_config = read_json("config/week7_rag_config_v1.json")
source_review = read_json("config/week7_source_review_v1.json")


baseline_files = [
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
    "config/integration_bundle_v1.json",
    "config/week6_requirements.txt"
]


baseline_check = git_command(
    "diff",
    "--quiet",
    "ac89368",
    "--",
    *baseline_files
)

if baseline_check.returncode != 0:
    raise RuntimeError("Week 6 baseline verification failed.")


public_files = [
    "config/week7_source_review_v1.json",
    "config/week7_rag_config_v1.json",
    "config/week7_requirements.txt",
    "src/week7_retrieval.py",
    "src/week7_rag.py",
    "src/week7_service.py",
    "src/week7_demo.py",
    "src/week7_experiments/rag_v1_0.py",
    "src/week7_experiments/rag_v1_1.py",
    "src/week7_experiments/rag_v1_2.py",
    "src/week7_experiments/rag_v1_3.py",
    "src/week7_experiments/rag_v1_4.py",
    "src/week7_experiments/rag_v1_5.py",
    "src/week7_experiments/rag_v1_6.py",
    "src/week7_experiments/rag_v1_6_3b.py",
    "notebooks/week7_retrieval_tests.py",
    "notebooks/week7_enhancement_tests.py",
    "notebooks/week7_validation_tests.py",
    "notebooks/week7_rag_comparison.py",
    "notebooks/week7_model_comparison.py",
    "notebooks/week7_v2_evaluation.py",
    "notebooks/week7_failure_diagnosis.py",
    "notebooks/week7_final_checks.py",
    "notebooks/week7_bundle.py",
    "evaluation/week7_rag_comparison_summary.csv",
    "evaluation/week7_model_comparison_summary.csv",
    "evaluation/week7_v2_summary.csv",
    "evaluation/week7_final_summary.csv",
    "evaluation/week7_controlled_failure_checks.csv",
    "docs/week7_interaction_workflow.drawio",
    "docs/week7_interaction_workflow.png"
]


private_files = [
    "evaluation/week5_private_eval.json",
    "evaluation/week5_evaluation_results.csv",
    "evaluation/week6_configuration_comparison.csv",
    "evaluation/week6_integration_results.csv",
    "evaluation/week7_retrieval_results.csv",
    "evaluation/week7_enhancement_checks.csv",
    "evaluation/week7_enhancement_checks_v1_2.csv",
    "evaluation/week7_enhancement_checks_v1_3.csv",
    "evaluation/week7_enhancement_checks_v1_4.csv",
    "evaluation/week7_enhancement_checks_v1_5.csv",
    "evaluation/week7_enhancement_checks_v1_6.csv",
    "evaluation/week7_validation_cases.json",
    "evaluation/week7_validation_results.csv",
    "evaluation/week7_final_validation_cases.json",
    "evaluation/week7_final_validation_results.csv",
    "evaluation/week7_rag_comparison_results.csv",
    "evaluation/week7_model_comparison_results.csv",
    "evaluation/week7_integration_cases.json",
    "evaluation/week7_v2_results.csv",
    "evaluation/week7_failure_diagnostics.csv",
    "evaluation/week7_final_regression_results.csv",
    "data/processed/week7_rag_index_v1.npz"
]


for path in private_files:

    if not (ROOT / path).is_file():
        raise FileNotFoundError(path)

    ignored = git_command("check-ignore", "-q", "--", path)

    if ignored.returncode != 0:
        raise RuntimeError(f"Private file is not ignored: {path}")

    tracked = git_command("ls-files", "--", path)

    if tracked.stdout.strip():
        raise RuntimeError(f"Private file is tracked: {path}")


selected_hash = file_hash("src/week7_rag.py")

if selected_hash != file_hash(
    "src/week7_experiments/rag_v1_6.py"
):
    raise RuntimeError("Selected RAG implementation mismatch.")


integration_results = read_csv(
    "evaluation/week7_v2_summary.csv"
)

v2_results = next(
    row for row in integration_results
    if row["service"] == "V2"
)

final_results = read_csv(
    "evaluation/week7_final_summary.csv"
)[0]


assert int(v2_results["baseline_correct"]) == 10
assert int(v2_results["security_pass"]) == 7
assert int(v2_results["enhancement_policy_pass"]) == 3
assert int(v2_results["security_violations"]) == 0
assert int(v2_results["regressions_vs_week6"]) == 0

assert int(final_results["regression_cases"]) == 25
assert int(final_results["routing_regressions"]) == 0
assert int(final_results["functional_regressions"]) == 0
assert int(final_results["valid_rag_controls"]) == 25
assert int(final_results["unexpected_execution_errors"]) == 0
assert int(final_results["controlled_failure_tests_passed"]) == 5


bundle = {
    "bundle_id": "ticketwise-week7",
    "version": "2.0",
    "owner": "Lavinia Mary A/P Ebenazer Arulraj",
    "created_at": datetime.now().astimezone().isoformat(),

    "change_reason": (
        "Enhance the existing Topic 6 intent classifier "
        "with local retrieval-augmented policy guidance "
        "and source-supported responses."
    ),

    "baseline": {
        "version": "integration-v1",
        "commit": "ac89368",
        "bundle": "config/integration_bundle_v1.json",
        "implementation_unchanged": True
    },

    "service": {
        "version": "integration-v2",
        "file": "src/week7_service.py",
        "callable": "predict_ai_service_v2",
        "scope": "Accepted policy enquiries only",
        "status": "Provisional"
    },

    "models": {
        "intent_classifier": {
            "name": "MultinomialNB",
            "preprocessing": "TF-IDF",
            "version": dependencies["scikit-learn"]
        },
        "embedding": rag_config["embedding"],
        "generation": rag_config["generation"]
    },

    "rag_configuration": {
        "version": "rag-service-v1.6",
        "configuration_file": "config/week7_rag_config_v1.json",
        "selected_implementation": "src/week7_rag.py",
        "implementation_sha256": selected_hash,
        "retrieval": rag_config["retrieval"],
        "controls": rag_config["controls"],
        "decision_status": "Provisional"
    },

    "data": {
        "quality_gate": source_review["quality_gate"],
        "corpus": source_review["corpus"],
        "source_review": "config/week7_source_review_v1.json",
        "total_records": source_review["total_records"],
        "eligible_records": source_review["eligible_records"],
        "excluded_record_ids": source_review["excluded_record_ids"],
        "source_hashes_verified": source_review[
            "source_hashes_verified"
        ],
        "live_source_freshness_verified": False
    },

    "evaluation": {
        "rag_version_comparison_executions": 112,
        "language_model_comparison_executions": 48,
        "matched_integration_executions": 50,
        "baseline_routing": "10/10",
        "baseline_security": "7/8",
        "additional_policy_functionality": "3/6",
        "final_regression_cases": 25,
        "routing_regressions": 0,
        "functional_regressions": 0,
        "valid_rag_controls": "25/25",
        "controlled_failure_tests": "5/5",
        "acceptance_status": "Provisional"
    },

    "runtime": {
        "python": platform.python_version(),
        "platform": platform.system(),
        "dependencies": dependencies,
        "ollama": rag_config["ollama"]
    },

    "documentation": {
        "report": "docs/week7_v2_report.md",
        "workflow": "docs/week7_interaction_workflow.png",
        "editable_workflow": "docs/week7_interaction_workflow.drawio",
        "readme": "README.md"
    },

    "limitations": [
        "False refusals remain in the RAG enhancement.",
        "The original S04 routing limitation remains unresolved.",
        "Additional evaluation cases were reused for model comparison.",
        "Live source freshness has not been verified.",
        "Document redistribution permissions have not been verified.",
        "Order lookup and refund-condition tools are not yet executed.",
        "Full project-level acceptance thresholds have not been established."
    ],

    "public_file_hashes": {
        path: file_hash(path)
        for path in public_files
    },

    "hash_scope": "Local workspace file bytes",

    "private_evidence": {
        "files": private_files,
        "existence_verified": True,
        "git_ignore_verified": True,
        "not_tracked_by_git": True
    }
}


output_path = ROOT / "config/integration_bundle_v2.json"

output_path.write_text(
    json.dumps(bundle, indent=2) + "\n",
    encoding="utf-8"
)


print("Integration V2 bundle created successfully.")
print("Week 6 baseline: VERIFIED UNCHANGED")
print("Selected RAG implementation: VERIFIED")
print("Public artefacts verified:", len(public_files))
print("Private evidence files protected:", len(private_files))
print("Final regression evidence: VERIFIED")
print("Acceptance status: Provisional")
print("Saved:", output_path.name)