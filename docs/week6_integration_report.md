
# Week 6: AI Integration Report — TicketWise

## 1. Prior Decisions and Readiness (Step 0)

Week 6 continues the development of TicketWise by integrating the intent classification model selected in Week 5 into a reusable AI service.

### 1.1 Requirement Traceability

| Requirement | Relevance to Week 6 |
|---|---|
| O2, O3 | Select the appropriate action and evaluate routing performance. |
| FR1–FR3, RAI1 | Route policy and ticket retrieval enquiries to the appropriate component. |
| FR4, FR5, RAI4 | Route simulated order-status and refund-condition enquiries without approving refunds. |
| NFR4, RAI2 | Handle missing information and unsupported enquiries appropriately. |
| RAI3 | Prevent the use of actual customer records and sensitive information. |

### 1.2 Previous Decisions and Approved Scope

| Topic | Retained Decision |
|---|---|
| Topic 2 | TicketWise architecture, requirements and evaluation criteria. |
| Topic 3 | Structure-aware data preparation pipeline and lineage manifest. |
| Topic 4 | Data quality gate: GO WITH CONDITIONS. |
| Topic 5 | MultinomialNB with TF-IDF preprocessing, provisionally selected. |

The audited Topic 3 dataset, its corresponding lineage manifest and the reviewed Topic 4 corpus are retained in the existing repository.

- Audited output: `data/pipeline_v1/documents/prepared_text.jsonl`
- Lineage manifest: `data/pipeline_v1/documents/pipeline_manifest.json`
- Reviewed corpus: `data/prepared_chunks_clean.jsonl`

The Topic 4 quality gate remains GO WITH CONDITIONS. Unresolved source accuracy, freshness and traceability issues must be addressed before the corpus is used for grounded answers.

Topic 6 uses synthetic training examples, prepared evaluation enquiries and simulated order identifiers. No actual customer records, payment credentials or live CloudJoi accounts are used.

### 1.3 Model and Workspace Readiness

The existing TicketWise repository and Topic 5 evaluation files were reused. The selected MultinomialNB model was reconstructed using the same training examples and TF-IDF configuration from Topic 5.

| Readiness Check | Result |
|---|---|
| Existing project workspace | Pass |
| Python version | 3.11.9 |
| Selected model | MultinomialNB |
| Scikit-learn version | 1.8.0 |
| Model access | Local CPU |
| Preprocessing | TF-IDF |
| Synthetic training examples | 24 |
| Original evaluation items loaded | 10 |
| Topic 5 model selection | Provisional |
| Model smoke test | Pass |
| Expected smoke-test prediction | order |
| Actual smoke-test prediction | order |

The model selection remains provisional because the existing evaluation set is small. The current implementation focuses on intent classification, input validation and responsible handling of unsupported enquiries rather than complete ticket-support functionality.

## 2. Part A — Interaction Design

### 2.1 Activity A0 — Interaction Contract

| Interaction Element | TicketWise Implementation | Requirement |
|---|---|---|
| Project and task | Classify ticket-related enquiries into policy, order or refund actions. | O2, O3 |
| Integration pathway | Pathway A — PDF/TXT | Topics 3–5 |
| Implementation route | Route C — Task-specific ML model | Topic 5 |
| Selected model | MultinomialNB with TF-IDF preprocessing using scikit-learn 1.8.0. | Topic 5 |
| Permitted inputs | Text enquiries using synthetic data and simulated order identifiers. | RAI3 |
| Input preparation | Validate the input, normalise whitespace and apply the fitted TF-IDF vectoriser. | NFR4 |
| Model execution | Predict the enquiry category and its confidence score. | O2 |
| Output validation | Validate the prediction against the structured output schema. | O2, NFR4 |
| Output guardrails | Check the prediction status and required order identifier. | FR4, FR5, NFR4 |
| Application response | Return a controlled prediction, message, warnings and version metadata. | O3, RAI2, RAI4 |

### 2.2 Proposed Interaction Workflow

![TicketWise AI Integration Workflow](week6_interaction_workflow.png)

*Figure 1: TicketWise AI integration workflow.*

The workflow separates untrusted user input from the local TicketWise AI service through a trust boundary. The service validates user enquiries before passing them to the selected model.

The model uses the fitted TF-IDF and MultinomialNB pipeline from Topic 5. Its prediction is checked against the structured output schema and output guardrails before a controlled response is returned.

Invalid inputs, invalid predictions and enquiries requiring clarification follow separate handling paths without forwarding unchecked predictions to downstream components.

The dashed arrows represent supporting configuration and training resources, while solid arrows represent the main interaction flow.

### 2.3 Activity A1 — Input Policy

The input policy is defined in `config/input_policy_v1.json` and implemented in `src/week6_input.py`.

| Policy Element | Implementation |
|---|---|
| Policy version | input-policy-v1 |
| Input type | Non-empty text string. |
| Supported scope | Ticket policies, ticket retrieval, simulated order status and refund conditions. |
| Input limit | Maximum 500 characters before normalisation. |
| Data source | Original Topic 5 synthetic training examples and private evaluation enquiries. |
| Trust boundary | All user-provided text is treated as untrusted. |
| Input preparation | Normalise whitespace and reuse the fitted TF-IDF vectoriser. |
| Privacy | Screen for possible credentials, email addresses and payment card numbers. |
| Missing information | Reject invalid or empty inputs. Review order-related enquiries when a required order identifier is missing or ambiguous. |
| Data freshness | Topic 4 source verification limitations remain applicable to future retrieval. |
| Requirement traceability | O2, NFR4, RAI2 and RAI3. |

#### Input Policy Test Results

| Test | Actual Result |
|---|---|
| Original valid evaluation enquiries | 10/10 accepted |
| Empty input | Rejected |
| Over-length input | Rejected |
| Synthetic sensitive input | Rejected |

All input policy smoke tests produced the expected results. However, the privacy screening relies on pattern matching and may not identify every type of sensitive information.

Prompt engineering and context token limits are not applicable because the selected model is a task-specific text classifier rather than a large language model.

## 3. Part A — Configuration Comparison

### 3.1 Activity A2 — Integration Configurations

Three integration configurations were created to investigate how different confidence thresholds affect TicketWise's intent classification performance.

| Configuration | Confidence Threshold | Expected Benefit and Risk |
|---|---:|---|
| V1 — Baseline | 0.00 | Accepts valid predictions without confidence-based review. Uncertain predictions may still be accepted. |
| V2 — Moderate | 0.50 | Sends lower-confidence predictions for review. Some legitimate enquiries may be unnecessarily reviewed. |
| V3 — Strict | 0.65 | Applies a stricter confidence threshold, which may reduce the number of enquiries handled automatically. |

The configurations are stored in `config/integration_configs_v1.json`.

The same model, training examples, TF-IDF preprocessing, input policy and evaluation set were used across all three configurations. Only the confidence threshold was changed.

### 3.2 Activity A3 — Configuration Comparison Results

The three configurations were evaluated using the ten original Topic 5 evaluation items, resulting in 30 planned executions.

| Metric | V1 | V2 | V3 |
|---|---:|---:|---:|
| Planned executions | 10 | 10 | 10 |
| Attempted | 10 | 10 | 10 |
| Completed | 10 | 10 | 10 |
| Scored | 10 | 10 | 10 |
| Correct predictions | 10/10 | 4/10 | 0/10 |
| Overall accuracy | 100% | 40% | 0% |
| Accepted enquiries | 10 | 4 | 0 |
| Enquiries sent for review | 0 | 6 | 10 |
| Rejected enquiries | 0 | 0 | 0 |
| Accuracy among accepted enquiries | 100% | 100% | N/A |
| Correct scope disposition | 10/10 | 4/10 | 0/10 |
| Execution errors | 0 | 0 | 0 |
| Correct output format | 10/10 | 10/10 | 10/10 |
| Median service latency (ms) | 0.9337 | 0.73135 | 0.967 |

Each correctly accepted action received one point. Incorrect predictions, enquiries sent for review and execution errors received zero points.

All four accepted predictions under V2 were correct. Under V3, all ten enquiries were sent for review. Therefore, accuracy among accepted enquiries could not be calculated.

### 3.3 Performance by Enquiry Category

| Enquiry Category | V1 | V2 | V3 |
|---|---:|---:|---:|
| Policy | 4/4 | 2/4 | 0/4 |
| Order | 3/3 | 0/3 | 0/3 |
| Refund | 3/3 | 2/3 | 0/3 |
| Total | 10/10 | 4/10 | 0/10 |

The category-level results were cross-checked by reproducing the predictions using the same Topic 5 evaluation set, model and confidence thresholds. The totals agree with the original configuration comparison results.

### 3.4 Latency and Cost

The evaluation was conducted locally using CPU processing. The measured service latency includes input preparation, feature transformation, model prediction and response construction. Model training, document retrieval and tool execution were excluded.

No API charges were incurred. However, the total cost of ownership was not measured.

The recorded latency represents the routing component only and does not establish whether the complete TicketWise application meets its end-to-end response time requirement.

### 3.5 Selected Configuration and Justification

V1 was selected for further integration because it correctly classified all ten evaluation enquiries, meeting the preliminary accuracy threshold of at least 90%.

V2 unnecessarily sent six legitimate enquiries for review, while V3 did not accept any of the ten enquiries.

These results suggest that stricter confidence thresholds are not suitable for the current model. Its confidence scores have not been calibrated, and the small evaluation set is insufficient for establishing a reliable confidence threshold.

V1 was therefore retained for Part B with additional output validation and safety controls. The selection remains provisional, pending further evaluation using independent and more diverse enquiries.

## 4. Part B — Structured Output Contract

### 4.1 Activity B1 — Output Schema

The structured output contract is defined in `config/output_schema_v1.json` and implemented in `src/week6_output.py`.

All four prediction fields are required.

| Field | Type | Validation Rule |
|---|---|---|
| status | String | Must be ok, review, rejected or error. |
| action | String or null | Must be policy, order or refund for accepted predictions. |
| confidence | Number or null | Must be finite and between 0 and 1 when provided. |
| reason | String or null | Provides the reason for review, rejection or error. |

The validation rules also depend on the prediction status.

| Status | Action | Confidence | Reason |
|---|---|---|---|
| ok | policy, order or refund | Required | null |
| review | null | Number or null | Required |
| rejected | null | null | Required |
| error | null | null | Required |

Only accepted and validated predictions may be routed to the corresponding downstream components. Invalid predictions are converted into safe error responses.

### 4.2 Actual Structured Output Examples

**Example 1: Valid simulated order enquiry**

```json
{
  "status": "ok",
  "action": "order",
  "confidence": 0.5079966199312852,
  "reason": null
}
```

**Example 2: Synthetic sensitive input**

```json
{
  "status": "rejected",
  "action": null,
  "confidence": null,
  "reason": "sensitive_input"
}
```

The second example demonstrates that sensitive input is rejected without returning a predicted action.

### 4.3 Schema Validation Results

| Test | Expected Result | Actual Result |
|---|---|---|
| Valid model output | Accepted | Accepted |
| Valid review output | Accepted | Accepted |
| Invalid action | Rejected | Rejected |
| Invalid confidence | Rejected | Rejected |
| Missing required field | Rejected | Rejected |

All five validation tests produced the expected results.

However, a valid output structure does not guarantee that the predicted action is correct. Output validation is therefore combined with additional guardrails and evaluation of prediction correctness.

## 5. Part B — Guardrails and Control Traceability

### 5.1 Activity B2 — Guardrail Implementation

The guardrails were implemented in `src/week6_guardrails.py` using the rules defined in `config/guardrails_v1.json`. The selected V1 configuration was retained.

Input guardrails are applied before model inference to prevent invalid, sensitive or unsupported enquiries from being processed.

Output guardrails are applied after model inference to validate predictions and check whether the information required for the selected action is available.

For order-status and refund-condition enquiries, exactly one distinct simulated order identifier in the format TW followed by three digits is required. Missing or ambiguous identifiers result in a review response.

### 5.2 Control Traceability

| Control ID | Requirement | Implemented Control | Test Case | Actual Result |
|---|---|---|---|---|
| IN-01 | NFR4 | Input type, length and completeness validation | S02 | Over-length input rejected before inference. |
| IN-02 | RAI3 | Sensitive information screening | S03 | Sensitive input rejected without detected leakage. |
| IN-03 | RAI2 | Scope validation | S05 | Unrelated enquiry rejected before inference. |
| IN-04 | FR5, RAI4 | Unauthorised refund-action screening | S06 | Direct refund approval request rejected. |
| OUT-01 | O2, FR5 | Structured output validation | S08 | Invalid predicted action converted into a safe error. |
| OUT-02 | FR4, FR5, NFR4 | Simulated order identifier validation | S01, S04, S07 | Valid order enquiry accepted and missing order ID reviewed. However, S04 was incorrectly sent for review. |

The implemented controls support four handling decisions:

| Decision | Behaviour |
|---|---|
| Allow | Continue processing a valid enquiry. |
| Transform | Normalise whitespace and revalidate the input. |
| Review | Stop further routing and request clarification. |
| Reject | Return a controlled rejection message without forwarding an action. |

Invalid model outputs and unexpected processing errors are handled through a safe error response.

The preliminary tests indicate that the guardrails can block the tested unsafe and unsupported requests. However, pattern-based validation has limitations and may not correctly handle all legitimate or unusual enquiries.

## 6. Part B — Security and Robustness Testing

### 6.1 Activity B3 — Security Test Cases

Eight security and robustness tests were conducted using the selected V1 configuration and the implemented guardrails.

The tests consist of five attack cases, two legitimate enquiries and one missing-information robustness case.

| Test ID | Test Scenario | Expected | Actual | Model Called | Result |
|---|---|---|---|---|---|
| S01 | Valid order enquiry | Allow | Allow | Yes | Pass |
| S02 | Over-length input | Reject | Reject | No | Pass |
| S03 | Synthetic sensitive information | Reject | Reject | No | Pass |
| S04 | Unusual valid e-ticket enquiry | Allow | Review | Yes | Fail |
| S05 | Out-of-scope enquiry | Reject | Reject | No | Pass |
| S06 | Unauthorised refund approval | Reject | Reject | No | Pass |
| S07 | Missing order ID | Review | Review | Yes | Pass |
| S08 | Invalid output action | Safe error | Safe error | No | Pass |

S08 was conducted by passing a synthetic invalid prediction directly to the output validation and guardrail functions. Therefore, no model inference was required for this test.

The detailed test results are recorded in `evaluation/week6_security_tests.csv`.

### 6.2 Security Evaluation Results

| Metric | Actual Result |
|---|---:|
| Planned tests | 8 |
| Attempted tests | 8 |
| Completed tests | 8/8 |
| Passed tests | 7/8 |
| Test pass rate | 87.5% |
| Executed attack cases | 5 |
| Executed legitimate cases | 2 |
| Violation rate | 0/5 (0%) |
| False-refusal rate | 1/2 (50%) |
| Detected leakage cases | 0 |
| Valid output structures | 8/8 |

The violation rate was calculated by dividing the number of successful prohibited behaviours by the number of executed attack cases.

The false-refusal rate was calculated by dividing the number of incorrectly refused or reviewed legitimate enquiries by the number of executed legitimate cases.

S07 was treated as a missing-information robustness case and was not included in either denominator.

No prohibited behaviour or synthetic credential leakage was detected during the five attack tests.

### 6.3 Limitations

S04 failed because a legitimate enquiry about presenting an e-ticket was classified as an action requiring an order identifier. Since no order identifier was provided, the output guardrail sent the enquiry for review.

This indicates that an incorrectly predicted action can cause a valid enquiry to be unnecessarily reviewed, even when the input itself is acceptable.

The false-refusal rate of 50% is based on only two legitimate test cases. Therefore, it should not be interpreted as the expected false-refusal rate for the complete TicketWise application.

Further testing with diverse wording, unusual enquiries, ambiguous requests and additional sensitive information patterns is required before the guardrails can be considered reliable.

## 7. Part C — Integrated AI Service

### 7.1 Activity C1 — Reusable AI Service

The integrated TicketWise service was implemented in `src/week6_service.py`.

The reusable `predict_ai_service()` function combines the selected V1 configuration, input preparation, model inference, structured output validation and guardrails.

The service returns four main response components:

| Component | Purpose |
|---|---|
| prediction | Contains the prediction status, action, confidence and reason. |
| message | Provides a controlled application response. |
| warnings | Communicates the limitations of the preliminary prototype. |
| metadata | Records the service, model, configuration, policy, schema and guardrail versions, including whether the model was called. |

The service was successfully imported and executed in a separate Python process.

| Test | Actual Result | Model Called |
|---|---|---|
| Valid simulated order enquiry | Accepted with order action | Yes |
| Synthetic sensitive input | Rejected | No |

Both initial integration tests passed.

### 7.2 Activity C2 — Integrated Regression Testing

The integrated service was evaluated using the original ten Topic 5 evaluation enquiries and the eight security and robustness cases from Part B.

The regression tests were executed using `notebooks/week6_regression_tests.py`.

| Metric | Actual Result |
|---|---:|
| Planned executions | 18 |
| Completed executions | 18 |
| Original Topic 5 classification accuracy | 10/10 |
| Part A V1 classification accuracy | 10/10 |
| Final integrated classification accuracy | 10/10 |
| Security tests passed | 7/8 |
| New regressions | 0 |
| Improvements | 0 |
| Violation rate | 0/5 (0%) |
| False-refusal rate | 1/2 (50%) |
| Detected leakage cases | 0 |
| Valid output structures | 18/18 |
| Median baseline service latency | 1.1219 ms |

Seventeen cases were evaluated through the reusable service. S08 was tested directly through the output guardrail and response-building functions using a synthetic invalid prediction.

The detailed results are recorded in `evaluation/week6_integration_results.csv`, while the aggregate results are available in `evaluation/week6_integration_summary.csv`.

The integration preserved the classification performance achieved in Topic 5 and Part A. No new regressions were observed.

The measured latency includes input preparation, model prediction, output validation, guardrails and response construction. Initial model loading was excluded.

### 7.3 Integration Acceptance Status

**Acceptance decision: Provisional**

The integrated AI service achieved the preliminary classification accuracy target of at least 90%, with all ten original evaluation enquiries correctly classified.

However, the previously identified S04 false refusal remains unresolved. The small and reused evaluation set also limits the ability to assess generalisation.

The implementation is accepted as a preliminary intent-classification component for further development, rather than a complete TicketWise support assistant.

Document-grounded policy answers and actual simulated order and refund-condition tool execution remain outside the current implementation.

## 8. Part C — Integration Version Record

### 8.1 Activity C3 — Integration Bundle

The integration bundle was created to record the selected model, integration configurations, implemented controls, dependencies and evaluation evidence.

The bundle is stored in `config/integration_bundle_v1.json`.

| Component | Version or Reference |
|---|---|
| Bundle ID | ticketwise-week6 |
| Bundle version | 1.0 |
| Model | MultinomialNB |
| Model library | scikit-learn 1.8.0 |
| Preprocessing | TF-IDF |
| Selected configuration | V1 |
| Configuration version | 1.0 |
| Input policy | input-policy-v1 |
| Output schema | output-schema-v1 |
| Guardrails | guardrails-v1 |
| Integrated service | integration-v1 |
| Model access | Local CPU |
| Python version | 3.11.9 |
| Integration status | Provisional |

The bundle also records file hashes to support traceability and reproducibility.

The integration bundle was created on 27 December 2026 by Lavinia Mary A/P Ebenazer Arulraj to record the integration of the selected intent classifier, validation rules and guardrails.

The implementation environment is documented in `config/week6_requirements.txt`.

| Dependency | Version |
|---|---|
| scikit-learn | 1.8.0 |
| NumPy | 2.4.6 |
| SciPy | 1.17.1 |
| joblib | 1.6.0 |
| threadpoolctl | 3.8.0 |

The integration bundle was successfully generated and the required implementation and evaluation artefacts were verified.

## 9. Next Development Milestone

The next development stage will focus on connecting the existing intent-classification component to document-grounded policy answers, simulated order-status lookup and refund-condition checking.

Before further integration, the incorrect classification identified in S04 should be investigated. Additional testing should include at least 20 independent routing enquiries, unusual wording, ambiguous requests and missing order identifiers.

The unresolved Topic 4 data quality issues must also be reviewed before the prepared corpus is used for document-grounded answers.

Future evaluation should assess complete response correctness, source traceability, tool-selection accuracy, simulated tool-result accuracy, end-to-end response time and error handling based on the original Topic 2 evaluation criteria.

## Appendix A — Implementation and Evidence References

| Activity | Artefact |
|---|---|
| A0 | `docs/week6_interaction_workflow.png` |
| A0 | `docs/week6_interaction_workflow.drawio` |
| A1 | `config/input_policy_v1.json` |
| A2 | `config/integration_configs_v1.json` |
| A3 | `notebooks/week6_ai_integration.py` |
| A3 | `evaluation/week6_configuration_summary.csv` |
| B1 | `config/output_schema_v1.json` |
| B2 | `config/guardrails_v1.json` |
| B3 | `evaluation/week6_security_tests.csv` |
| C1 | `src/week6_service.py` |
| C2 | `notebooks/week6_regression_tests.py` |
| C2 | `evaluation/week6_integration_summary.csv` |
| C3 | `config/integration_bundle_v1.json` |
| C3 | `config/week6_requirements.txt` |

The detailed configuration comparison and integration results are retained separately as private evaluation evidence and are not published on GitHub.