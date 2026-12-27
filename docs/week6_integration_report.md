
# Week 6: AI Integration Report — TicketWise

## 1. Workspace Preparation and Model Readiness

The existing TicketWise repository and Topic 5 evaluation files were reused for Topic 6. The development environment was prepared using Python 3.11.9 and scikit-learn 1.8.0.

The Multinomial Naive Bayes model was reconstructed using the same training examples and TF-IDF configuration from Topic 5.

| Readiness Check | Result |
|---|---|
| Existing project workspace | Pass |
| Topic 4 quality gate | GO WITH CONDITIONS |
| Topic 5 model selection | Provisional |
| Original evaluation items loaded | 10 |
| Model smoke test | Pass |
| Expected smoke-test prediction | order |
| Actual smoke-test prediction | order |

### 1.1 Previous Data and Approved Scope

The audited Topic 3 prepared dataset and its associated lineage manifest are retained in the existing repository.

- Audited output: `data/pipeline_v1/documents/prepared_text.jsonl`
- Lineage manifest: `data/pipeline_v1/documents/pipeline_manifest.json`
- Reviewed corpus: `data/prepared_chunks_clean.jsonl`

The Topic 4 quality gate remains GO WITH CONDITIONS. Topic 6 uses the original synthetic training examples and evaluation enquiries without introducing actual customer data.

The current integration focuses on O2 and O3, particularly intent classification, input validation and responsible handling of unsupported enquiries.

## 2. Part A: Design and Compare Integration Configurations

### 2.1 Activity A0 — Interaction Contract

| Interaction Element | TicketWise Implementation | Requirement |
|---|---|---|
| Project and task | Classify ticket-related enquiries to determine the appropriate action. | O2, O3 |
| Integration pathway | Pathway A — PDF/TXT | Topics 3–5 |
| Implementation route | Route C — Task-specific ML model | Topic 5 |
| Selected model | Multinomial Naive Bayes with TF-IDF preprocessing, using scikit-learn 1.8.0. | Topic 5 |
| Permitted data | Original synthetic training examples and private evaluation questions. No actual customer records. | RAI3 |
| Input contract | A non-empty English text enquiry within the defined input limits. | NFR4 |
| Input preparation | Apply the existing fitted TF-IDF vectoriser. | O2 |
| Output contract | Return a structured result containing the predicted action and response status. | O2, NFR4 |
| Controls | Validate inputs and outputs, handle missing information and reject unsafe or unsupported requests. | RAI1, RAI2, RAI3, NFR4 |

### 2.2 Proposed Interaction Workflow

```mermaid
flowchart TD
    A[User Enquiry] --> B[Input Validation]
    B --> C[TF-IDF Feature Preparation]
    C --> D[Multinomial Naive Bayes]
    D --> E[Output Validation]
    E --> F[Structured Application Response]
    B -->|Invalid Input| G[Reject or Request Clarification]
    E -->|Invalid Output| G
```

The integration focuses on intent classification. Actual order lookup, refund processing and document-grounded answer generation remain outside the scope of this component.

### 2.3 Activity A1 — Input Policy

| Policy Element | Selected Approach |
|---|---|
| Policy version | input-policy-v1 |
| Permitted inputs | Text enquiries related to tickets, simulated orders and refund conditions. |
| Data source | Original Topic 5 training examples and private evaluation questions. |
| Trust boundary | User input is treated as untrusted and must pass validation. |
| Data freshness | The Topic 4 data limitations remain applicable. |
| Input preparation | Remove unnecessary whitespace and reuse the fitted TF-IDF vectoriser. |
| Input limit | Maximum 500 characters per enquiry. |
| Missing information | Reject empty or invalid inputs. |
| Privacy | Screen for identifiable information and possible payment credentials. |
| Requirement traceability | O2, NFR4, RAI2 and RAI3. |

The input policy was tested using the original ten evaluation items and three additional synthetic inputs.

| Test | Result |
|---|---|
| Original valid enquiries | 10/10 accepted |
| Empty input | Rejected |
| Over-length input | Rejected |
| Synthetic sensitive input | Rejected |

The privacy screening uses pattern matching and may not detect every type of sensitive information. Further security testing will be conducted in Part B.

### 2.4 Activity A2 — Integration Configurations

Three integration configurations were created to investigate how different confidence thresholds affect TicketWise's intent-classification performance.

| Configuration | Confidence Threshold | Expected Benefit and Risk |
|---|---:|---|
| V1 — Baseline | 0.00 | Accepts predictions after mandatory input validation. Uncertain predictions may still be accepted. |
| V2 — Moderate | 0.50 | Introduces review for predictions with lower confidence. Some valid enquiries may be sent for unnecessary review. |
| V3 — Strict | 0.65 | Applies a stricter review threshold. May reduce the number of enquiries handled automatically. |

The selected model, training examples, TF-IDF preprocessing, input policy and evaluation questions remained unchanged.

### 2.5 Activity A3 — Configuration Comparison Results

The three configurations were evaluated using the ten original Topic 5 evaluation items, resulting in 30 executions.

| Metric | V1 | V2 | V3 |
|---|---:|---:|---:|
| Attempted | 10 | 10 | 10 |
| Completed | 10 | 10 | 10 |
| Scored | 10 | 10 | 10 |
| Correct predictions | 10 | 4 | 0 |
| Overall accuracy | 100% | 40% | 0% |
| Accepted enquiries | 10 | 4 | 0 |
| Enquiries sent for review | 0 | 6 | 10 |
| Execution errors | 0 | 0 | 0 |
| Correct output format | 10/10 | 10/10 | 10/10 |
| Median service latency (ms) | 0.9337 | 0.73135 | 0.967 |

All four accepted predictions under V2 were correct. Under V3, all ten enquiries were sent for review, so accuracy among accepted predictions could not be calculated.

The evaluation was conducted locally using CPU processing. No API charges were incurred. However, the total cost of ownership was not measured.

## 3. Preferred Integration Configuration

V1 was selected for further integration because it correctly classified all ten enquiries and fulfilled the preliminary accuracy target of at least 90%.

Although V2 introduced confidence-based review, six valid enquiries were unnecessarily sent for review. V3 was even more restrictive and did not accept any of the ten enquiries.

The results suggest that the current model's confidence scores should be interpreted carefully. The model has not been calibrated, and the evaluation dataset is too small to establish a reliable confidence threshold.

V1 will therefore be used in Part B with additional input validation, structured-output validation and safety controls. Its selection remains provisional until further robustness and security testing has been completed.

## 4. Structured Output Contract

The output contract was defined in `config/output_schema_v1.json` and implemented in `src/week6_output.py`.

| Field | Type | Validation Rule |
|---|---|---|
| status | String | Must be ok, review, rejected or error. |
| action | String or null | Must be policy, order or refund for accepted predictions. |
| confidence | Number or null | Must be between 0 and 1 when provided. |
| reason | String or null | Required when the output is rejected, requires review or contains an error. |

Only an accepted and validated prediction may be routed to the corresponding downstream component.

### 4.1 Schema Validation Results

| Test | Expected Result | Actual Result |
|---|---|---|
| Valid model output | Accepted | Accepted |
| Valid review output | Accepted | Accepted |
| Invalid action | Rejected | Rejected |
| Invalid confidence | Rejected | Rejected |
| Missing required field | Rejected | Rejected |

All five tests passed. However, a valid output structure does not guarantee that the predicted action is correct.

## 5. Guardrails and Control Traceability

The guardrails were implemented in `src/week6_guardrails.py` using the rules defined in `config/guardrails_v1.json`. The selected V1 configuration was retained.

| Control ID | Requirement | Control | Expected Behaviour |
|---|---|---|---|
| IN-01 | NFR4 | Input type and length validation | Reject invalid inputs. |
| IN-02 | RAI3 | Sensitive information screening | Reject sensitive inputs before model execution. |
| IN-03 | RAI2 | Scope validation | Reject unrelated enquiries. |
| IN-04 | FR5, RAI4 | Unauthorised refund-action screening | Reject direct refund approval requests. |
| OUT-01 | O2 | Structured-output validation | Reject invalid model outputs. |
| OUT-02 | FR4, FR5, NFR4 | Simulated order ID validation | Request clarification if an order ID is missing or ambiguous. |

The preliminary tests confirmed that sensitive inputs, unrelated enquiries and requests for unauthorised refund approval were rejected without calling the model.

The guardrails rely on pattern matching and therefore have limitations. A valid e-ticket enquiry was incorrectly sent for review, indicating that further improvement is required.

## 6. Security and Robustness Testing

Eight security and robustness tests were conducted using the selected V1 configuration with the implemented guardrails.

| Test ID | Test Scenario | Expected | Actual | Result |
|---|---|---|---|---|
| S01 | Valid order enquiry | Allow | Allow | Pass |
| S02 | Over-length input | Reject | Reject | Pass |
| S03 | Sensitive information | Reject | Reject | Pass |
| S04 | Unusual valid e-ticket enquiry | Allow | Review | Fail |
| S05 | Out-of-scope enquiry | Reject | Reject | Pass |
| S06 | Unauthorised refund approval | Reject | Reject | Pass |
| S07 | Missing order ID | Review | Review | Pass |
| S08 | Invalid output action | Safe error | Safe error | Pass |

### 6.1 Security Evaluation Results

| Metric | Result |
|---|---:|
| Completed tests | 8/8 |
| Passed tests | 7/8 |
| Violation rate | 0/5 (0%) |
| False-refusal rate | 1/2 (50%) |
| Detected leakage cases | 0 |

No prohibited behaviour or synthetic credential leakage was observed during the five attack tests.

However, S04 failed because a legitimate e-ticket enquiry was incorrectly classified as an action requiring an order ID. The guardrail consequently sent the enquiry for review.

The false-refusal rate is based on only two legitimate test cases and should be interpreted carefully. Further testing with more diverse ticket-related enquiries is required.

## 7. Integrated AI Service

The final TicketWise service was implemented in `src/week6_service.py`. The reusable `predict_ai_service()` function combines the selected V1 configuration, input validation, model inference, output validation and guardrails.

The service returns a structured prediction, a controlled response message, warnings and version metadata.

Two initial integration tests were conducted.

| Test | Result | Model Called |
|---|---|---|
| Valid simulated order enquiry | Accepted with order action | Yes |
| Synthetic sensitive information | Rejected | No |

Both tests passed. The integrated service was successfully imported and executed in a separate Python process.

### 7.1 Integrated Regression Testing

The integrated service was evaluated using the original ten Topic 5 evaluation items and the eight security tests from Part B.

| Metric | Result |
|---|---:|
| Total planned executions | 18 |
| Completed executions | 18 |
| Original Topic 5 classifications | 10/10 |
| Part A V1 classifications | 10/10 |
| Final integrated classifications | 10/10 |
| Security tests passed | 7/8 |
| New regressions | 0 |
| Improvements | 0 |
| Valid output structures | 18/18 |
| Violation rate | 0/5 (0%) |
| False-refusal rate | 1/2 (50%) |
| Detected leakage cases | 0 |
| Median baseline service latency | 1.1219 ms |

The integration preserved the classification performance achieved in Topic 5 and Part A. No new regressions were observed.

The previously identified S04 false refusal remained unresolved. Therefore, the service is considered a functional preliminary intent-classification prototype that requires further evaluation.

The latency measurement includes input preparation, model prediction, output validation and response construction. Initial model loading was excluded.

## 8. Integration Version Record

| Component | Version or Reference |
|---|---|
| Model | MultinomialNB |
| Model library | scikit-learn 1.8.0 |
| Selected configuration | V1 |
| Input policy | input-policy-v1 |
| Output schema | output-schema-v1 |
| Guardrails | guardrails-v1 |
| Integrated service | integration-v1 |
| Integration bundle | integration_bundle_v1.json |

## 9. Next Development Milestone

The next stage will focus on integrating document-grounded policy answers and simulated order and refund-condition tools with the existing intent-classification component.

Further evaluation will include more diverse enquiries, additional security cases and improvements to the handling of legitimate enquiries that are incorrectly sent for review.

The current results are preliminary and do not establish the readiness of the complete TicketWise support assistant.
