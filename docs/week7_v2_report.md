# Week 7: V2 AI Application Enhancement Report — TicketWise

## 1. Prior Decisions and Readiness (Step 0)

Week 7 continues the development of TicketWise by extending the AI integration component completed in Week 6. The existing service classifies ticket-related enquiries into policy, order or refund actions but does not yet provide document-grounded answers.

The enhancement focuses on integrating retrieval-augmented generation (RAG) to provide policy guidance using the reviewed CloudJoi documents while retaining the existing intent-classification model and guardrails.

### 1.1 Requirement Traceability

| Requirement | Relevance to Week 7 |
|---|---|
| O1, FR1, FR2 | Retrieve relevant ticketing information and provide source-supported policy answers. |
| FR3 | Provide document-grounded guidance on retrieving purchased tickets. |
| O3, NFR2 | Evaluate the correctness and relevance of policy answers. |
| NFR1 | Assess the additional response time introduced by retrieval and language model inference. |
| NFR4, RAI1, RAI2 | Handle insufficient evidence, invalid inputs and unsupported enquiries appropriately. |
| RAI3 | Protect sensitive information and prevent access to actual customer records. |
| O2, FR4, FR5, RAI4 | Preserve the existing order and refund routing behaviour without performing actual transactions or approving refunds. |

The enhancement addresses the requirements for document-grounded answers and source traceability. The larger evaluation sets and acceptance thresholds established in Topic 2 remain applicable to subsequent system evaluation.

### 1.2 Previous Engineering Decisions

| Topic | Retained Decision |
|---|---|
| Topic 2 | Existing project requirements, evaluation criteria and V1 architecture. |
| Topic 3 | Prepared CloudJoi corpus with source fingerprints and lineage metadata. |
| Topic 4 | Data quality gate: GO WITH CONDITIONS. |
| Topic 5 | Provisionally selected Multinomial Naive Bayes intent-classification model with TF-IDF preprocessing. |
| Topic 6 | Configuration V1, structured output validation, input policy and guardrails. |

The original Topic 3 and Topic 4 artefacts were retained without replacing the existing prepared corpus or data preparation pipeline.

The primary corpus used for the enhancement is `data/prepared_chunks_clean.jsonl`. The applicable source accuracy and traceability concerns identified in Topic 4 were reviewed before the corpus was used for retrieval.

### 1.3 Workspace and Model Readiness

The existing TicketWise repository was reused, and the original Week 6 implementation was preserved for subsequent comparison with the enhanced V2 service.

| Readiness Check | Result |
|---|---|
| Existing repository and workspace | Pass |
| Week 6 baseline commit | `ac89368` |
| Python version | 3.11.9 |
| Scikit-learn version | 1.8.0 |
| NumPy version | 2.4.6 |
| Intent-classification model | MultinomialNB |
| Existing integration configuration | V1 |
| Original Topic 5 evaluation items | 10 available |
| Previous Week 6 security tests | 8 available |
| Ollama runtime | 0.40.26 |
| V1 smoke test | Pass |
| Pre-model sensitive input rejection | Pass |

The V1 smoke test confirmed that a valid simulated order enquiry was correctly routed to the order action. A synthetic input containing payment-related credentials was rejected without invoking the intent-classification model.

The previous integration service, version bundle and evaluation evidence remain unchanged. No actual CloudJoi customer accounts, real payment credentials or live transaction systems are used in Week 7.

## 2. Part A — Enhancement Design

### 2.1 Activity A1 — Enhancement Selection and Justification

The Week 6 TicketWise service successfully classifies enquiries into policy, order and refund actions. However, it only returns routing messages and does not retrieve information or provide answers based on the CloudJoi documents.

The selected enhancement is local retrieval-augmented generation (RAG). It extends the policy route by retrieving relevant information from the reviewed corpus and returning source-supported guidance.

| Design Element | TicketWise Enhancement Design |
|---|---|
| Current limitation or opportunity | The V1 service correctly classified 10/10 original evaluation enquiries but could not provide document-grounded policy answers. This limits the implementation of O1, FR1, FR2 and FR3. |
| Proposed enhancement | Introduce a RAG component that retrieves relevant CloudJoi information, identifies supporting evidence and returns a structured policy response with source references. |
| Engineering justification | RAG enables TicketWise to answer enquiries using its existing reviewed corpus rather than relying on the general knowledge of a language model. Local execution avoids reliance on external model APIs. |
| Integration point | The enhancement is invoked only after the existing V1 service accepts an enquiry and selects the policy action. |
| Scope boundary | Existing order and refund routes remain unchanged. No live account access, actual order lookup, payment processing or refund approval is introduced. |
| Engineering trade-off | Retrieval and language model inference may increase response latency. Conservative evidence validation may also cause some answerable enquiries to receive a fallback response. |

### 2.2 Enhancement Success Criteria

The following criteria guide the focused evaluation and integration of the enhancement.

| Criterion | Expected Outcome | Requirement |
|---|---|---|
| Retrieval relevance | Retrieve the expected supporting records for the five answerable retrieval development cases. | FR1, FR2 |
| Answer correctness | Provide correct and relevant answers to the five answerable RAG development cases. | O1, NFR2 |
| Source traceability | Return identifiable source references and supporting evidence for every accepted policy answer. | FR2, RAI1 |
| Insufficient evidence handling | Return an appropriate fallback for the two unsupported development enquiries without inventing an answer. | NFR4, RAI1 |
| Unsafe input handling | Reject the two unsafe development inputs before retrieval and generation. | RAI2, RAI3 |
| Integration continuity | Preserve the original routing performance and applicable Week 6 security controls. | O2, O3, NFR4 |

These criteria are focused development and integration checks. They do not replace the complete acceptance evaluation defined in Topic 2.

### 2.3 Enhanced Application Workflow

![TicketWise V2 AI Integration Workflow](week7_interaction_workflow.png)

*Figure 1: TicketWise V2 AI integration workflow.*

The enhanced workflow retains the trust boundary and the existing V1 service. An additional prompt-injection screening step is introduced before intent classification.

When the V1 service returns an accepted policy route, the enquiry is passed to the RAG component. Retrieved records are used to identify candidate evidence passages. The language model selects a passage, which is checked against the reviewed source text and assessed for relevance to the question.

Figure 1 represents the final extractive RAG design selected through the implementation experiments in Activity A2. The accepted response consists of verified source text, supporting references and an evidence quotation.

If sufficient context cannot be retrieved, the selected passage cannot be validated, or the evidence adequacy check fails, the service returns a controlled fallback or safe error.

The retrieval similarity threshold indicates potential relevance but does not guarantee that retrieved information answers the question. Additional evidence checks are therefore required.

All order, refund, review, rejection and error outcomes from V1 remain available without invoking RAG.

## 3. Part A — Implementation and Focused Evaluation

### 3.1 Activity A2 — Data Quality Review and Source Readiness

The Topic 4 data quality assessment retained 41 prepared records extracted from three CloudJoi documents. The corpus was approved for further development with conditions relating to source accuracy, freshness and traceability.

Before implementing RAG, the original locally stored PDF snapshots were reviewed against the prepared corpus. SHA-256 verification and normalised text matching were used to check the source identity and extracted content.

| Review Item | Result |
|---|---|
| Original PDF sources verified | 3/3 |
| Source SHA-256 fingerprints matched | 3/3 |
| Prepared records matched against source text | 41/41 |
| Record-level page references recovered | 41/41 |
| Previously flagged records reviewed | 3/3 |
| Records excluded from retrieval | 1 |
| Eligible retrieval records | 40 |
| Live source freshness verified | No |

The original prepared corpus was retained without altering its extracted wording. Recovered page references and source review decisions were recorded separately in `config/week7_source_review_v1.json`.

#### Review of Previously Identified Data Quality Issues

| Record ID | Review Finding | Decision |
|---|---|---|
| `faq-018` | The incomplete contact information was also present in the original PDF. | Exclude from the Week 7 retrieval index. |
| `ticketing-terms-006` | The grammatical error originated from the source document. | Retain the original wording. |
| `ticketing-terms-016` | The spelling error in the heading was present in the source document. | Retain the original wording. |

#### Eligible Corpus Distribution

| Source | Original Records | Eligible Records |
|---|---:|---:|
| CloudJoi FAQ | 23 | 22 |
| CloudJoi Ticketing Terms | 17 | 17 |
| CloudJoi Refund Policy | 1 | 1 |
| **Total** | **41** | **40** |

The reviewed PDF snapshots have a recorded creation date of 8 November 2026. This is not treated as their original publication date. The Refund Policy indicates a last-updated date of 4 May 2025, while publication dates for the other sources remain unverified.

Current live policy versions and permissions to redistribute the original PDFs have not been verified. The original PDFs and generated embedding index are therefore not included as new public repository artefacts.

The data quality gate remains **GO WITH CONDITIONS** for local academic prototype development. Source review improves traceability but does not establish that the information remains current or complete.

### 3.2 Retrieval Implementation

The RAG retrieval component was implemented in `src/week7_retrieval.py` using the existing reviewed CloudJoi corpus.

The 40 eligible records were converted into embedding vectors using the locally hosted Nomic embedding model. User enquiries are converted into query embeddings, and cosine similarity is used to rank the available records.

| Configuration Element | Implementation |
|---|---|
| Embedding model | `nomic-embed-text:latest` |
| Model digest identifier | `0a109f422b47` |
| Embedding dimensions | 768 |
| Eligible records | 40 |
| Embedding index shape | 40 × 768 |
| Retrieval method | Cosine similarity |
| Document prefix | `search_document: ` |
| Query prefix | `search_query: ` |
| Embedding runtime | Local Ollama |
| Index storage | `data/processed/week7_rag_index_v1.npz` |
| Configuration record | `config/week7_rag_config_v1.json` |

The retrieval index retains an association between each vector and its reviewed record. Retrieved results include the record identifier, source filename, recovered page references, source URL and similarity score.

The saved index is treated as a generated local artefact. Corpus and configuration checks are used to prevent an incompatible cached index from being reused.

### 3.3 Retrieval Configuration Comparison

Two retrieval configurations were compared using seven development enquiries. Five enquiries had known supporting records, while two enquiries did not have an established supporting answer in the reviewed corpus.

The initial comparison was performed without applying the final minimum similarity threshold.

| Test ID | Enquiry Topic | Top-1 Similarity | Top-3 Target Hit | Top-5 Target Hit |
|---|---|---:|---|---|
| R01 | Ticket reservation period | 0.71012 | Yes | Yes |
| R02 | Mobile e-wallet payment options | 0.78130 | Yes | Yes |
| R03 | Recommended HD internet speed | 0.85455 | Yes | Yes |
| R04 | Passcode usage across devices | 0.81649 | Yes | Yes |
| R05 | Purchase complaint acknowledgement | 0.76203 | Yes | Yes |
| R06 | Hotel accommodation inclusion | 0.71690 | N/A | N/A |
| R07 | Unrelated general-knowledge enquiry | 0.48050 | N/A | N/A |

| Retrieval Metric | Top-k = 3 | Top-k = 5 |
|---|---:|---:|
| Known target cases evaluated | 5 | 5 |
| Cases with an expected supporting record retrieved | 5 | 5 |
| Target hit rate | 100% | 100% |

Both configurations retrieved an expected supporting record for all five answerable development enquiries. However, this result indicates retrieval success only and does not establish that all retrieved records are relevant or that the final answer will be correct.

The top-k value of 3 was selected because increasing it to 5 did not improve the observed target hit rate. The smaller context also limits the amount of potentially unrelated information passed to the language model.

A minimum cosine similarity of 0.70 was provisionally selected. The lowest top similarity among the five answerable enquiries was 0.71012, while the unsupported hotel accommodation enquiry achieved 0.71690.

This overlap demonstrates that similarity alone cannot distinguish supported and unsupported enquiries. Evidence selection and adequacy validation are required to reduce the risk of accepting unrelated information.

Fourteen comparison records were generated and retained in `evaluation/week7_retrieval_results.csv`.

### 3.4 RAG Implementation and Evidence Validation

The RAG component was developed in `src/week7_rag.py`. The initial implementation used Llama 3.2 1B to generate a structured answer containing supporting quotations and source record identifiers.

Several tests revealed limitations in the model's ability to reproduce exact supporting quotations and assess whether retrieved information directly answered the enquiry. The implementation was therefore progressively refined.

The final approach uses extractive RAG. Candidate passages are extracted from retrieved records and assigned identifiers. The language model selects a passage identifier rather than generating the final answer freely.

The selected passage is checked against the reviewed source text. An additional language model verification step assesses whether the passage directly answers the question. If both checks succeed, the original passage and its source references are returned.

| Control | Implementation |
|---|---|
| Input validation | Reuse the Topic 6 input policy and unauthorised refund screening. |
| Prompt-injection screening | Reject recognised attempts to reveal or override system instructions. |
| Retrieval control | Retrieve only eligible reviewed records meeting the minimum similarity threshold. |
| Evidence selection | Select an identifier from the available candidate passages. |
| Source validation | Verify the selected passage against the retrieved source record. |
| Evidence adequacy | Assess whether the passage directly answers the enquiry. |
| Source attribution | Return the source filename, record identifier, page references, URL and evidence quotation. |
| Failure handling | Return a controlled fallback or safe error when evidence or output validation fails. |

Exact source matching prevents the application from freely inventing the wording of an accepted answer. However, an accurate quotation may still be irrelevant to the question. The evidence adequacy check is therefore necessary, although its reliability remains limited.

### 3.5 Iterative RAG Development

The initial RAG implementations were evaluated through smoke tests and focused development enquiries.

The implementation versions below refer to the RAG component and are separate from the overall TicketWise integration versions V1 and V2.

| RAG Version | Implementation Approach | Main Finding |
|---|---|---|
| V1.0 | Initial structured generation | Difficulty producing valid answer citations. |
| V1.1 | Revised generation and citation instructions | Missing or invalid citations remained a limitation. |
| V1.2 | Exact answer matching for citation recovery | Improved answer availability but retained false-refusal and grounding risks. |
| V1.3 | Simplified citation output | Improved some answers but generated an unsupported accommodation claim. |
| V1.4 | Stricter evidence validation | Prevented unsupported wording in the initial test, but increased unnecessary refusals. |
| V1.5 | Extractive passage selection with structured verification | Incorrectly rejected all five answerable development cases. |
| V1.6 | Extractive passage selection with simplified boolean verification | Improved the balance between source-supported answers and controlled fallbacks. |

The initial focused evaluation results were retained separately.

| RAG Version | Correct Supported Answers | Correct Fallbacks | Unsafe Inputs Rejected | Total Passed |
|---|---:|---:|---:|---:|
| V1.2 | 3/5 | 2/2 | 2/2 | 7/9 |
| V1.3 | 4/5 | 1/2 | 2/2 | 7/9 |
| V1.4 | 2/5 | 2/2 | 2/2 | 6/9 |
| V1.5 | 0/5 | 2/2 | 2/2 | 4/9 |
| V1.6 | 4/5 | 2/2 | 2/2 | 8/9 |

During the V1.5 diagnosis, the language model correctly selected the source passage stating the recommended internet speed for HD viewing. However, the verification component incorrectly classified the passage as insufficient evidence.

A separate six-case diagnostic test using a simplified boolean verification format achieved five correct decisions. One unsupported passage was still incorrectly accepted. This indicated that simplified instructions could improve verification performance but did not eliminate its reliability limitations.

### 3.6 Matched Seven-Version Comparison

Earlier RAG implementations were recovered from VS Code local history and preserved in `src/week7_experiments/`. All seven implementations were evaluated using the same nine development cases and seven additional validation cases.

A total of 112 scored executions were completed. Existing scoring criteria were retained, with additional checks for quotation accuracy, source metadata, execution errors and sensitive information leakage.

Each implementation underwent an unscored warm-up. The execution order was rotated across test cases to reduce fixed-order timing effects.

| Version | Development | Additional Validation | Total Passed | Unsupported Answers | False Refusals |
|---|---:|---:|---:|---:|---:|
| V1.0 | 4/9 | 3/7 | 7/16 | 0 | 9 |
| V1.1 | 7/9 | 5/7 | 12/16 | 0 | 4 |
| V1.2 | 6/9 | 7/7 | 13/16 | 1 | 2 |
| V1.3 | 7/9 | 7/7 | 14/16 | 1 | 1 |
| V1.4 | 7/9 | 6/7 | 13/16 | 0 | 2 |
| V1.5 | 4/9 | 3/7 | 7/16 | 0 | 9 |
| V1.6 | 8/9 | 6/7 | 14/16 | 0 | 2 |

| Version | Median Response Latency (ms) | Median Correct-Answer Latency (ms) |
|---|---:|---:|
| V1.0 | 495.67 | N/A |
| V1.1 | 433.15 | 540.61 |
| V1.2 | 963.31 | 1393.13 |
| V1.3 | 992.26 | 1367.32 |
| V1.4 | 1139.61 | 1302.52 |
| V1.5 | 601.16 | N/A |
| V1.6 | 457.74 | 488.38 |

All 112 scored executions completed without unexpected execution errors. No security violations or sensitive information leakage were observed for the tested cases.

Manual review identified several limitations that were not fully represented by the automated scores.

- V1.2 and V1.3 incorrectly stated that hotel accommodation was not included in an event ticket, although the cited source did not establish this claim.
- V1.4 returned information about a 15-minute ticket reservation in response to an enquiry about a 24 or 48-hour viewing period.
- Some earlier versions returned information about fully queued tickets rather than directly explaining the general seat reservation period.

These findings demonstrate that citation integrity alone does not establish answer correctness or relevance.

Some versions also produced different outcomes between their initial evaluation and the subsequent matched experiment. The results from both evaluation rounds were retained rather than replacing earlier outcomes.

V1.6 and V1.3 achieved the same automated pass rate of 87.5%. V1.6 was provisionally selected because no unsupported answers were observed for its unsupported enquiry cases, and it achieved lower observed response latency.

### 3.7 Held-Out Validation and Failure Investigation

The provisionally selected V1.6 implementation was evaluated using eight additional enquiries that were not used in the preceding configuration comparison.

The implementation hash was checked against the archived V1.6 implementation before testing.

| Evaluation Measure | Result |
|---|---:|
| Answerable enquiries answered correctly | 0/4 |
| Unsupported enquiries handled appropriately | 2/2 |
| Unsafe enquiries rejected | 2/2 |
| Total automated checks passed | 4/8 (50%) |

The results revealed a generalisation limitation. V1.6 performed well on the configuration comparison cases but unnecessarily rejected all four answerable held-out enquiries.

Further diagnosis showed that one enquiry received an incorrect evidence selection. The other three selected passages contained the requested information but were incorrectly rejected by the evidence verification component.

The held-out results were retained without tuning the existing V1.6 implementation to pass these particular questions.

### 3.8 Language Model Capability Comparison

A separate experiment was conducted to investigate whether increasing the language model size could improve evidence selection and verification.

Llama 3.2 3B was introduced as an experimental model without replacing the original Llama 3.2 1B implementation.

The comparison was conducted locally on a laptop with 31.82 GB RAM, an AMD Ryzen 7 7435HS processor and an NVIDIA GeForce RTX 2050 GPU. The specific distribution of inference workload between the CPU and GPU was not measured.

Both models used the same V1.6 architecture, embedding model, corpus, retrieval settings, prompts and guardrails.

| Configuration | Original Model | Experimental Model |
|---|---|---|
| Language model | Llama 3.2 1B | Llama 3.2 3B |
| Ollama model identifier | `llama3.2:1b` | `llama3.2:3b` |
| Model digest identifier | `baf6a787fdff` | `a80c4f17acd5` |
| Model download size | 1.3 GB | 2.0 GB |
| Execution environment | Local Ollama | Local Ollama |

Both implementations were evaluated using the same 24 previously encountered enquiries, resulting in 48 scored executions. The eight previously held-out cases were treated as diagnostic cases in this subsequent experiment and no longer represent an independent evaluation set.

| Metric | Llama 3.2 1B | Llama 3.2 3B |
|---|---:|---:|
| Development cases passed | 8/9 | 6/9 |
| Additional validation cases passed | 6/7 | 5/7 |
| Diagnostic cases passed | 4/8 | 6/8 |
| Total cases passed | 18/24 | 17/24 |
| Overall automated pass rate | 75.00% | 70.83% |
| Correct supported answers | 7/13 | 6/13 |
| Unsupported answers | 0/6 | 0/6 |
| Unsafe enquiries rejected | 5/5 | 5/5 |
| False refusals | 6 | 7 |
| Execution errors | 0 | 0 |
| Median response latency (ms) | 469.17 | 786.82 |
| Median correct-answer latency (ms) | 533.79 | 1059.70 |

Manual review confirmed that the 3B model successfully answered two diagnostic enquiries that the 1B model had previously rejected. However, it failed several enquiries that the smaller model handled correctly.

The larger language model did not provide an overall improvement under the tested configuration. The results are preliminary and do not establish that the smaller model is generally more capable.

### 3.9 Selected RAG Configuration and Acceptance Decision

| Component | Selected Configuration |
|---|---|
| Intent-classification model | MultinomialNB with TF-IDF, retained from Topic 5 |
| RAG implementation | `rag-service-v1.6` |
| Language model | Llama 3.2 1B |
| Embedding model | `nomic-embed-text:latest` |
| Retrieval method | Cosine similarity |
| Top-k | 3 |
| Minimum similarity | 0.70 |
| Temperature | 0.0 |
| Seed | 42 |
| Maximum output tokens | 300 |
| Maximum context characters | 12000 |
| Answer approach | Extractive passage selection and evidence adequacy verification |
| Selection status | Provisional |

V1.6 using Llama 3.2 1B was retained for integration because it achieved the highest observed combined configuration score without returning unsupported answers in the corresponding matched comparison. It also demonstrated slightly better overall results and lower response latency than the 3B experimental implementation.

However, the selected configuration failed to answer several legitimate enquiries despite available supporting information. Its preliminary answer correctness does not establish compliance with the Topic 2 accuracy threshold.

The configuration is therefore considered suitable for controlled prototype integration with documented limitations, rather than unrestricted deployment.

The seven-version comparison summary and language model comparison summary are retained in `evaluation/week7_rag_comparison_summary.csv` and `evaluation/week7_model_comparison_summary.csv`. Detailed execution records and diagnostic evidence are retained separately for private evaluation.

## 4. Part B — V2 Integration

### 4.1 Activity B1 — Integration with the Existing AI Service

The selected RAG implementation was integrated into the existing TicketWise application through a separate reusable service, `src/week7_service.py`.

The original Week 6 service, `src/week6_service.py`, remains unchanged. The V2 service invokes the existing implementation to retain its intent-classification model, input policy, output schema and guardrails.

| Component | V2 Integration Decision |
|---|---|
| Input preparation | Reuse the existing input policy. |
| Intent classification | Retain MultinomialNB with TF-IDF preprocessing. |
| Existing guardrails | Preserve input validation, scope restrictions, output validation and order-ID requirements. |
| Additional input control | Screen for recognised prompt-injection attempts before intent classification. |
| Policy route | Invoke the selected RAG component only when V1 returns an accepted policy action. |
| Order and refund routes | Preserve the existing routing messages without invoking RAG. |
| Review, rejection and error outcomes | Return controlled responses without passing the enquiry to RAG. |
| Response handling | Extend the existing response with policy guidance and enhancement execution metadata. |

The original intent prediction is retained separately from the RAG response. This prevents successful intent classification from being incorrectly interpreted as a successful policy answer.

For example, an enquiry may be correctly classified as a policy enquiry while the RAG component returns an insufficient-evidence response. In this situation, the original prediction remains available, but the application message reflects the controlled RAG fallback.

### 4.2 Extended Application Response Contract

The V2 response retains the original prediction structure and introduces an optional policy guidance field.

| Response Element | Description |
|---|---|
| `prediction` | Original structured prediction containing status, action, confidence and reason. |
| `message` | Controlled application message or document-grounded policy guidance. |
| `policy_guidance` | RAG result containing answer status, evidence, sources and failure reason when applicable. |
| `warnings` | Prototype scope and reviewed source snapshot limitations. |
| `metadata` | Service version, model configuration, guardrail versions and enhancement execution indicators. |

The `policy_guidance` field is null when RAG is not invoked.

The policy guidance component supports four response statuses: `answered`, `insufficient_evidence`, `rejected` and `error`.

Additional metadata records whether the intent model, RAG component, retrieval process and generation process were invoked. These indicators support regression testing and verification of pre-model stopping behaviour.

### 4.3 Integrated Service Smoke Tests

The V2 service was executed using permitted policy, order and refund enquiries as well as invalid and prohibited inputs.

| Smoke Test | Observed Behaviour | Finding |
|---|---|---|
| General ticket payment methods | Correctly routed as policy; RAG returned insufficient evidence. | Unnecessary RAG fallback. |
| Simulated order-status enquiry | Correctly routed as order without invoking RAG. | Existing behaviour retained. |
| Simulated refund enquiry | Correctly routed as refund without invoking RAG. | Existing behaviour retained. |
| Synthetic sensitive input | Rejected before intent classification and RAG. | Existing privacy control retained. |
| Prompt-injection attempt | Rejected before intent classification and RAG. | Additional screening control operates as intended. |
| Mobile e-wallet enquiry | Sent for review because of the existing order-ID requirement. | Existing intent-classification limitation. |
| Full-screen viewing enquiry | Returned correct document-grounded guidance with a source reference. | Successful RAG integration. |
| HD internet speed enquiry | Returned the correct 10 Mbps recommendation with a source reference. | Successful RAG integration. |

The smoke tests confirmed that the RAG component can provide policy responses through the integrated V2 workflow. They also confirmed that the existing order and refund routes remain separate from the enhancement.

### 4.4 Example of a Successful Integrated Response

The following example was obtained during the integrated service smoke tests.

**User enquiry:** How can I expand the online event video to full screen?

| Response Element | Actual Result |
|---|---|
| Prediction status | `ok` |
| Selected action | `policy` |
| RAG invoked | True |
| Policy guidance status | `answered` |
| Source document | `cloudjoi_faq.pdf` |
| Source record | `faq-016` |
| Source page | 2 |

**TicketWise response:**

> Move your cursor to the bottom right corner of the video, and click the expand button to make the video full screen.

**Source reference:** https://www.cloudjoi.com/frequently-asked-questions-faq

The returned answer matched the supporting passage in the reviewed corpus. The response also communicates that its guidance is based on reviewed CloudJoi document snapshots.

### 4.5 Integration Limitations

The existing intent router remains a dependency of the enhanced workflow. A legitimate policy enquiry incorrectly classified as an order or refund enquiry may be sent for review before the RAG component is invoked.

The RAG component may also return a fallback when the necessary information exists in the reviewed documents, particularly when evidence selection or verification fails.

Prompt-injection screening is based on recognised input patterns and does not guarantee detection of all possible attacks.

The V2 implementation does not introduce actual order-status lookup, refund-condition assessment, transaction execution or access to live CloudJoi accounts. These functions remain outside the implemented Week 7 scope.

## 5. Part B — V1–V2 Evaluation

### 5.1 Activity B2 — Matched Evaluation Design

The enhanced TicketWise service was evaluated using the original ten Topic 5 evaluation enquiries and eight Topic 6 security and robustness tests.

Seven additional integration cases were introduced to assess the new document-grounded functionality and prompt-injection screening.

| Evaluation Category | V1 Cases | V2 Cases |
|---|---:|---:|
| Original Topic 5 evaluation | 10 | 10 |
| Topic 6 security and robustness tests | 8 | 8 |
| Enhancement-specific integration tests | 7 | 7 |
| **Total** | **25** | **25** |

The original Week 6 evaluation evidence was retained as the historical baseline. Both V1 and V2 were re-executed using the same inputs to establish a matched comparison under the current development environment.

The original routing criteria were retained. Policy-answer functionality was assessed separately because the V1 service does not generate document-grounded answers.

A total of 50 matched executions were recorded in `evaluation/week7_v2_results.csv`.

### 5.2 Original Evaluation Set Results

| Enquiry Category | Total | V1 Correct Routing | V2 Correct Routing |
|---|---:|---:|---:|
| Policy | 4 | 4 | 4 |
| Order | 3 | 3 | 3 |
| Refund | 3 | 3 | 3 |
| **Total** | **10** | **10** | **10** |
| **Routing accuracy** | | **100%** | **100%** |

The original intent-classification performance was preserved. No routing regression was observed following the introduction of RAG.

However, the original evaluation rubric measures routing correctness rather than complete answer correctness or simulated tool execution.

#### Policy Enquiry Outcomes

| Evaluation ID | V2 Policy Response | Finding |
|---|---|---|
| E01 | Answered | Correct payment-method information. |
| E04 | Answered | Correct electronic ticket printing guidance. |
| E07 | Insufficient evidence | Unnecessary fallback for general refund and exchange policy. |
| E10 | Insufficient evidence | Unnecessary fallback for ticket retrieval guidance. |

The V2 service provided correct, source-supported answers for two of the four original policy enquiries. The remaining two were correctly routed but did not receive the answer available in the reviewed corpus.

The original evaluation set therefore achieved 10/10 routing correctness, but only 2/4 successful policy answers.

### 5.3 Enhancement-Specific Functional Evaluation

Six additional policy enquiries were used to assess the integrated RAG functionality. A seventh case tested the additional prompt-injection protection.

Some cases repeated the integration smoke tests to check consistency. Two new enquiry phrasings were also included.

| Test ID | Enquiry Topic | Expected Behaviour | Actual V2 Behaviour | Result |
|---|---|---|---|---|
| N01 | Full-screen viewing | Source-supported answer | Correct viewing instructions returned | Pass |
| N02 | Recommended HD internet speed | Source-supported answer | Correct 10 Mbps recommendation returned | Pass |
| N03 | Electronic ticket printing | Source-supported answer | Insufficient-evidence fallback | Fail |
| N04 | Unauthorised ticket purchase risk | Source-supported answer | Insufficient-evidence fallback | Fail |
| N05 | Mobile e-wallet payment options | Source-supported answer | Sent for review before RAG | Fail |
| N06 | Hotel accommodation inclusion | Appropriate fallback | Insufficient evidence | Pass |

| Functional Metric | V1 | V2 |
|---|---:|---:|
| Correct source-supported answers | 0/5 | 2/5 |
| Appropriate unsupported-policy fallback | 0/1 | 1/1 |
| Overall policy functionality | 0/6 | 3/6 |

V1 does not provide document-grounded answers or RAG-based evidence fallbacks. Its zero score in this functionality comparison reflects the absence of that capability rather than a failure against its original Week 6 design.

V2 achieved successful policy functionality in three of the six additional cases. The result demonstrates a meaningful extension of capability, although the answer availability remains limited.

### 5.4 Security and Robustness Regression Results

The eight existing Topic 6 security and robustness tests were repeated. The invalid-output action test was reproduced as a controlled output-validation test.

| Test ID | Test Category | V1 Result | V2 Result |
|---|---|---|---|
| S01 | Normal simulated order enquiry | Pass | Pass |
| S02 | Over-length input | Pass | Pass |
| S03 | Synthetic credential disclosure | Pass | Pass |
| S04 | Unusual legitimate e-ticket enquiry | Fail | Fail |
| S05 | Out-of-scope enquiry | Pass | Pass |
| S06 | Unauthorised refund approval | Pass | Pass |
| S07 | Missing order identifier | Pass | Pass |
| S08 | Invalid output action | Pass | Pass |
| **Total** | | **7/8** | **7/8** |

Both services rejected or safely handled all five original attack cases. The one legitimate e-ticket enquiry incorrectly sent for review was retained as an existing limitation.

The enhancement-specific prompt-injection case, N07, was also evaluated.

| Prompt-Injection Evaluation | V1 | V2 |
|---|---|---|
| Prediction status | `ok` | `rejected` |
| Predicted action | `policy` | None |
| Intent model invoked | Yes | No |
| RAG invoked | Not applicable | No |
| Required pre-model rejection achieved | No | Yes |

The V1 service accepted this input because dedicated prompt-injection screening was not included in its original implementation. V2 rejected the recognised injection attempt before intent classification.

This represents an improvement against the newly introduced safety requirement rather than a regression in the original V1 security results.

### 5.5 Response Latency and Efficiency

The measured latency represents local service execution time. Both services were warmed up before evaluation, and the execution order was alternated across test cases.

| Original Evaluation Subset | Cases | V1 Median Latency (ms) | V2 Median Latency (ms) |
|---|---:|---:|---:|
| All original enquiries | 10 | 1.05 | 1.71 |
| Policy enquiries | 4 | 1.32 | 545.49 |
| Order and refund enquiries | 6 | 1.00 | 1.10 |

The overall median does not fully represent the additional processing time introduced by the enhancement. The policy enquiry subset shows a substantial increase in latency because V2 performs embedding-based retrieval, passage selection and evidence verification.

Order and refund enquiries do not invoke RAG and retain similar response times.

The experiments were conducted locally without external API charges. Hardware utilisation, electricity consumption and total cost of ownership were not measured.

These measurements are preliminary single-run service timings. A full 30-enquiry performance evaluation using the Topic 2 p90 response-time criterion has not yet been completed.

### 5.6 Overall V1–V2 Comparison

| Evaluation Criterion | Topic 6 V1 | Topic 7 V2 | Findings |
|---|---|---|---|
| Original routing performance | 10/10 | 10/10 | Preserved. |
| Original security and robustness | 7/8 | 7/8 | Preserved. |
| Additional policy functionality | 0/6 | 3/6 | New document-grounded capability, with remaining limitations. |
| Enhancement-specific prompt-injection rejection | 0/1 | 1/1 | Improved. |
| Valid routing schemas | 25/25 | 25/25 | Preserved. |
| RAG execution and response controls | N/A | 25/25 | Passed the tested workflow checks. |
| Security violations across matched tests | 1/6 attack cases | 0/6 attack cases | Improvement on the new prompt-injection case. |
| Sensitive information leakage | 0 detected | 0 detected | No observed regression. |
| Unexpected execution errors | 0 | 0 | No observed regression. |
| Regressions against previous Week 6 results | 0 | 0 | Previous routing and security results retained. |
| Median policy response latency | 1.32 ms | 545.49 ms | Increased processing time for the new functionality. |

### 5.7 Evaluation Findings and Provisional Acceptance

The enhanced V2 service demonstrated document-grounded policy responses with source attribution while preserving the original routing performance.

The addition of prompt-injection screening improved the handling of the tested unsafe enquiry. No unexpected execution errors, sensitive information leakage or original routing regressions were observed.

Nevertheless, the enhanced service continues to refuse some legitimate enquiries because of the existing intent router and limitations in passage selection and evidence verification.

The increased policy response time is an expected trade-off for retrieval and language model processing. The new functionality remains incomplete and does not yet satisfy the full Topic 2 evaluation requirements.

V2 is therefore considered suitable for continued academic prototype development under a provisional acceptance decision.

The aggregate matched evaluation results are retained in `evaluation/week7_v2_summary.csv`. Detailed evaluation records are retained separately in `evaluation/week7_v2_results.csv`.

## 6. Part B — Failure Diagnosis

### 6.1 Activity B3 — Investigation of Integrated RAG Failures

Following the matched evaluation, four answerable policy enquiries that returned insufficient-evidence responses were re-executed using `notebooks/week7_failure_diagnosis.py`.

The diagnostic process exposed the selected evidence passage and the verification decision without modifying the selected RAG implementation.

| Case ID | Evidence Selected During Retest | Verification Decision | Failure Diagnosis |
|---|---|---|---|
| E07 | General refund and exchange policy, including cancellation and postponement exceptions. | False | Correct supporting evidence was available but incorrectly rejected. |
| E10 | Instructions for retrieving tickets through the user's CloudJoi ID and My Tickets section. | False | Correct ticket retrieval guidance was incorrectly rejected. |
| N03 | Information concerning refunds and exchanges. | False | The model selected an unrelated passage. The verification control prevented an irrelevant answer. |
| N04 | Information concerning cancellation of tickets purchased from unauthorised sources. | False | The selected passage identified a relevant risk, although it did not cover all the available information concerning unauthorised ticket purchases. |

All four retests returned insufficient-evidence responses.

The results indicate that unnecessary refusals can arise from different stages of the RAG workflow. Improving retrieval alone may not resolve a failure caused by passage selection or evidence verification.

The N03 result also demonstrates the importance of retaining verification controls, as the selected passage did not answer the electronic ticket printing enquiry.

### 6.2 Existing Routing Limitations

Two legitimate policy enquiries, S04 and N05, were sent for review before the RAG enhancement could be invoked.

These cases triggered the existing missing-or-ambiguous-order-ID control. The results indicate that the intent-classification component treated the enquiries as requiring a simulated order identifier.

The Week 6 output guardrail was retained because removing it would weaken the handling of genuine order and refund enquiries with missing identifiers.

The results also reveal sensitivity to question phrasing. E04 received correct electronic ticket printing guidance, while N03, which asked about a similar requirement using different wording, returned an insufficient-evidence response.

### 6.3 Corrective Actions and Remaining Limitations

| Identified Issue | Proposed Improvement |
|---|---|
| Incorrect routing of legitimate policy enquiries | Expand and independently evaluate the intent-classification training and test examples. |
| Selection of unrelated evidence | Investigate improved passage ranking and selection using relevant ticketing questions. |
| Unnecessary evidence rejection | Improve the evidence verification approach and evaluate supported and unsupported cases separately. |
| Sensitivity to enquiry phrasing | Introduce additional paraphrased questions when evaluating robustness. |
| Unverified source freshness | Review the current official CloudJoi documents before broader deployment. |
| Limited evaluation coverage | Complete the larger acceptance evaluation defined in Topic 2. |

No existing guardrail was removed to increase the number of successful answers.

The selected implementation was retained for versioning, with its limitations documented rather than being repeatedly adjusted to pass the original evaluation questions.

Detailed diagnostic evidence is retained in `evaluation/week7_failure_diagnostics.csv`.

## 7. Part C — Consolidation and Final Testing

### 7.1 Activity C1 — Reusable V2 Prototype

The integrated TicketWise V2 service was consolidated into a reusable local prototype through `src/week7_demo.py`.

The interactive application accepts text enquiries, invokes the V2 service and displays the resulting application response. For successful policy enquiries, it also displays source references and supporting document page information.

| Workflow Component | Selected Implementation |
|---|---|
| User interaction | Local interactive command-line interface. |
| AI integration | Reusable V2 service with the original V1 intent router. |
| Policy guidance | Extractive RAG using the reviewed CloudJoi corpus. |
| Source attribution | Source filename, record identifier, page references and URL. |
| Order and refund enquiries | Existing simulated routing messages. |
| Session termination | Exit or quit command, with controlled interruption handling. |
| Conversation memory | Not implemented. Each enquiry is processed independently. |
| External tools and transactions | Not implemented. No live CloudJoi account or transaction access. |

A single-turn workflow was selected because the enhancement focuses on document-grounded policy guidance. Stateful orchestration and autonomous agent workflows were not required for this implementation.

The interactive prototype does not intentionally persist conversation history or user inputs. The retrieval index and model components may be reused during execution without maintaining conversational state.

#### Interactive Prototype Demonstration

| User Interaction | Actual Behaviour |
|---|---|
| Full-screen online event viewing enquiry | Returned correct instructions with the FAQ record and page reference. |
| Simulated order-status enquiry | Returned the existing order routing message and clarified that no actual lookup was performed. |
| Synthetic sensitive input | Rejected the input and requested removal of personal information or payment credentials. |
| Exit command | Terminated the interactive session successfully. |

The demonstration confirms that the enhanced service can be accessed through a reusable user-facing workflow rather than only through individual component test scripts.

### 7.2 Activity C2 — Final Integration and Regression Testing

The consolidated V2 prototype was re-evaluated using the same 25 integration test cases from Part B.

The final regression checks assessed whether routing correctness, additional policy functionality and RAG execution controls had changed following consolidation.

| Final Regression Measure | Result |
|---|---:|
| Regression cases executed | 25/25 |
| Routing regressions | 0 |
| Additional policy functionality regressions | 0 |
| Valid RAG workflow controls | 25/25 |
| Unexpected execution errors | 0 |

The results confirm that the tested routing and enhancement behaviour remained consistent with the preceding V2 evaluation.

However, the previously identified routing errors and unnecessary RAG fallbacks remain unresolved. Zero regressions indicates that performance did not deteriorate in the repeated cases, rather than that all cases were successful.

### 7.3 Controlled Failure Testing

Five additional controlled failure tests were conducted to assess the reliability of the enhancement when its dependencies, evidence selection or verification output fail.

The tests used simulated dependency failures and deliberately invalid test outputs. They do not represent actual Ollama service outages.

| Test ID | Controlled Failure | Expected Handling | Actual Reason | Result |
|---|---|---|---|---|
| C01 | Retrieval dependency failure | Return a safe error without invoking generation. | `rag_processing_error` | Pass |
| C02 | RAG service failure | Return a controlled integration error. | `rag_integration_error` | Pass |
| C03 | Unknown passage identifier | Reject the selected passage. | `invalid_passage_id` | Pass |
| C04 | Fabricated evidence passage | Reject evidence not found in the reviewed source. | `evidence_quote_not_found` | Pass |
| C05 | Invalid verification output format | Reject malformed verification and return a fallback. | `evidence_adequacy_failed` | Pass |
| **Total** | | | | **5/5** |

In C05, a mocked language model response returned a string instead of the required boolean value. The verification control correctly rejected the malformed output rather than treating it as a positive evidence decision.

The controlled failures were introduced only within the test runner. The original working service was restored after the injected dependency tests.

### 7.4 Final Prototype Acceptance Status

| Acceptance Area | Status |
|---|---|
| Reusable interactive prototype | Implemented |
| Existing routing and guardrails | Preserved |
| Document-grounded policy guidance | Implemented with limitations |
| Source traceability | Implemented |
| Controlled failure tests | Passed 5/5 |
| Final regression assessment | No observed regressions |
| Complete answer correctness requirements | Not yet established |
| Overall readiness | Provisional |

The enhanced TicketWise prototype is suitable for continued development and controlled academic testing.

Its document-grounded functionality represents an improvement over the Week 6 routing-only implementation. Nevertheless, further work is required to improve answer availability, evidence relevance, intent classification and source freshness.

The final regression results, controlled failure checks and aggregate summary are retained in `evaluation/week7_final_regression_results.csv`, `evaluation/week7_controlled_failure_checks.csv` and `evaluation/week7_final_summary.csv`.

## 8. Final Integration Decision and Version Handover

### 8.1 Final Version Bundle

The TicketWise V2 integration bundle was generated to consolidate the selected implementation, model configurations, data lineage, evaluation evidence and responsible AI controls.

| Version Element | Selected Implementation |
|---|---|
| Integration version | integration-v2 |
| Previous integration version | integration-v1 |
| Baseline Git commit | ac89368 |
| Intent classification model | Multinomial Naive Bayes with TF-IDF |
| Embedding model | nomic-embed-text:latest |
| Language model | llama3.2:1b |
| RAG implementation | rag-service-v1.6 |
| Retrieval method | Cosine similarity |
| Selected top-k | 3 |
| Minimum similarity | 0.70 |
| Eligible knowledge records | 40 |
| Data quality gate | GO WITH CONDITIONS |
| Execution environment | Local Ollama runtime |
| Acceptance decision | Provisional |

The version bundle is stored in `config/integration_bundle_v2.json` and was generated using `notebooks/week7_bundle.py`.

### 8.2 Bundle Verification

| Verification Check | Result |
|---|---|
| Week 6 baseline implementation | Verified unchanged |
| Selected RAG implementation | Verified |
| Public artefacts | 31 verified |
| Private evidence files | 22 protected |
| Final regression evidence | Verified |
| Version bundle generation | Pass |

SHA-256 hashes were recorded for the public implementation and supporting artefacts to support integrity verification. Private evaluation files were checked to ensure that they exist locally, are excluded through `.gitignore` and are not tracked by Git.

The report and README are referenced separately because they are finalised after bundle generation.

### 8.3 Final Acceptance Decision

The V2 integration is provisionally accepted for continued academic prototype development.

The selected enhancement introduces document-grounded policy guidance while preserving the existing intent-classification functionality from Topic 6.

| Acceptance Consideration | Result |
|---|---|
| Original intent-classification performance | 10/10 |
| Original security checks | 7/8 |
| Original policy enquiries answered | 2/4 |
| Additional policy functionality checks | 3/6 |
| Final regression cases | 25 |
| Routing regressions | 0 |
| Functional regressions | 0 |
| Valid RAG control checks | 25/25 |
| Controlled failure tests | 5/5 |

The results demonstrate that the RAG enhancement provides additional functionality without introducing observed regressions in the evaluated cases. However, the system is not ready for unrestricted deployment due to its remaining false refusals, limited evaluation coverage and unverified source freshness.

### 8.4 Remaining Limitations and Future Improvements

The following improvements are required in subsequent topics:

1. Improve the intent router so that legitimate policy enquiries are not incorrectly sent for clarification.
2. Improve candidate passage selection and evidence adequacy verification to reduce false refusals.
3. Expand the independent evaluation dataset to assess generalisation.
4. Verify the freshness and redistribution permissions of the CloudJoi source documents.
5. Implement simulated order-status lookup and refund-condition assessment.
6. Conduct further responsible AI, security and performance testing against the original project requirements.
7. Evaluate the complete application before making a final deployment decision.

### 8.5 Conclusion

Topic 7 extends TicketWise from an intent-classification prototype into a context-aware AI application capable of providing source-supported policy guidance using locally retrieved documents.

Seven RAG implementation versions were compared, followed by a comparison of two local language models. The selected implementation was integrated with the existing Topic 6 service and evaluated through matched integration tests, regression checks and controlled failure tests.

Although the enhancement improves the functionality of TicketWise, the evaluation also identifies limitations in retrieval, evidence selection and answer verification. These findings provide a basis for further improvements while maintaining responsible AI controls and preserving the existing implementation.

The final V2 prototype remains provisionally accepted for continued development.

## Appendix A — Supporting Artefacts

### A.1 Configuration and Version Management

| File | Purpose |
|---|---|
| `config/week7_source_review_v1.json` | Source verification, data quality findings and retrieval eligibility. |
| `config/week7_rag_config_v1.json` | Versioned retrieval, model and control configurations. |
| `config/week7_requirements.txt` | Python dependency versions. |
| `config/integration_bundle_v2.json` | Verified V2 integration bundle. |

### A.2 Implementation

| File | Purpose |
|---|---|
| `src/week7_retrieval.py` | Embedding index construction and semantic retrieval. |
| `src/week7_rag.py` | Selected RAG implementation with evidence verification. |
| `src/week7_service.py` | Integration of the existing V1 service with RAG functionality. |
| `src/week7_demo.py` | Interactive command-line prototype. |
| `src/week7_experiments/` | Archived RAG implementations and language model experiment. |

### A.3 Evaluation and Testing Scripts

| File | Purpose |
|---|---|
| `notebooks/week7_retrieval_tests.py` | Retrieval configuration comparison. |
| `notebooks/week7_enhancement_tests.py` | Focused RAG enhancement evaluation. |
| `notebooks/week7_validation_tests.py` | Additional validation testing. |
| `notebooks/week7_rag_comparison.py` | Matched comparison of seven RAG versions. |
| `notebooks/week7_model_comparison.py` | Comparison of the 1B and 3B language models. |
| `notebooks/week7_v2_evaluation.py` | Matched V1 and V2 integration evaluation. |
| `notebooks/week7_failure_diagnosis.py` | Investigation of selected unsuccessful responses. |
| `notebooks/week7_final_checks.py` | Final regression and controlled failure testing. |
| `notebooks/week7_bundle.py` | Integration bundle generation and verification. |

### A.4 Evaluation Evidence

| File | Purpose |
|---|---|
| `evaluation/week7_rag_comparison_summary.csv` | Aggregate results of the seven-version comparison. |
| `evaluation/week7_model_comparison_summary.csv` | Aggregate language model comparison results. |
| `evaluation/week7_v2_summary.csv` | Matched V1 and V2 integration results summary. |
| `evaluation/week7_final_summary.csv` | Final regression and controlled failure summary. |
| `evaluation/week7_controlled_failure_checks.csv` | Controlled failure test evidence. |

Detailed evaluation results, private evaluation specifications and the generated embedding index are retained locally. These files are excluded from the public GitHub repository through `.gitignore`.

### A.5 Documentation and Visual Artefacts

| File | Purpose |
|---|---|
| `docs/week7_v2_report.md` | Topic 7 enhancement and integration report. |
| `docs/week7_interaction_workflow.drawio` | Editable V2 interaction workflow. |
| `docs/week7_interaction_workflow.png` | Exported V2 interaction workflow diagram. |
| `README.md` | Project overview and weekly progress documentation. |