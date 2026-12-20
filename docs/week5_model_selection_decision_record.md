# TicketWise | Model selection decision record

**Lavinia Mary A/P Ebenazer Arulraj · A24AI0044 · 20 December 2026**

**Provisional decision.** Use MultinomialNB for the next routing prototype. All three models correctly routed ten enquiries. The small sample leaves their relative accuracy uncertain.

## 1. Decision context and traceability

TicketWise must decide which component should handle a CloudJoi enquiry. A general refund question belongs with policy guidance. A customer asking whether their own booking qualifies needs a controlled refund check. The word “refund” alone cannot determine the action.

Under O2 and O3, Week 2 requires at least 90% correct tool selection over 20 enquiries. For this smaller screen I set a minimum of 9/10. The router accepts English text and returns one of three labels.

| Label | Downstream action | Requirement |
|---|---|---|
| policy | Consult official guidance and cite evidence | FR1, FR2, RAI1 |
| order | Look up a simulated booking | FR4, NFR3 |
| refund | Check individual conditions and explain organiser authority | FR5, RAI4 |

The Week 2 architecture keeps scope checks and record validation separate. The router cannot approve refunds, access accounts or generate answers.

### Data boundary

The Week 3 V1 output and its manifest are in the same directory.

- `data/pipeline_v1/documents/prepared_text.jsonl`
- `data/pipeline_v1/documents/pipeline_manifest.json`

The manifest SHA-256 matches both that output and the Week 4 file `data/prepared_chunks_clean.jsonl`. The audit passed with conditions for academic development. All 41 records passed structural checks. Three uncertain records still need comparison with the PDFs. Page references are missing, refund coverage needs review and source dates and redistribution rights remain unverified.

Only synthetic enquiries and fictitious identifiers were used. FAQ topics 005, 010, 011 and 007 informed the four policy cases. No source text was supplied during prediction. Keep original documents and personal data out of the test.

<!-- page -->

## 2. Build, buy, adopt or adapt

**Build.** A handwritten keyword router is easy to inspect, but a single keyword can occur in all three routes. Building a language model from scratch exceeds the available data and compute.

**Buy.** A hosted model could handle varied wording. Provider handling, usage charges and permission to transmit data would need review. This narrow decision can be tested locally.

**Adopt and adapt.** Use scikit-learn locally and fit the classifiers on 24 synthetic examples, eight per route. A shared TF-IDF vectoriser converts each question into weighted word features. This gives the application a predictable label interface without an external service.

## 3. Candidate evidence

All three candidates are scikit-learn 1.8.0 estimators developed by the scikit-learn contributors. I checked the installed package metadata, class imports and actual predictions on 20 December 2026. The package declares BSD-3-Clause. Retain applicable notices when redistributing the software. This licence does not grant rights over CloudJoi material.

| ID | Model and local Python access | Classification method |
|---|---|---|
| A | LogisticRegression from linear_model | Linear class scores with probability estimates |
| B | MultinomialNB from naive_bayes | Class-specific word weights for non-negative features |
| C | LinearSVC from svm | Linear decision margins |

**Official references** (class documentation, accessed 20 December 2026). The installed version and runner determine the tested configuration.

- [A · LogisticRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LogisticRegression.html)
- [B · MultinomialNB](https://scikit-learn.org/stable/modules/generated/sklearn.naive_bayes.MultinomialNB.html)
- [C · LinearSVC](https://scikit-learn.org/stable/modules/generated/sklearn.svm.LinearSVC.html)
- [Project licence](https://github.com/scikit-learn/scikit-learn/blob/1.8.0/COPYING)

All were fitted and tested. Public benchmark scores are N.V. because no matched TicketWise routing benchmark was established. General language benchmarks do not measure these specific actions.

<!-- page -->

## 4. Seven-axis comparison

The first six rows use the package, runner and measured results. Operational effort is an inference from the mechanisms. N.V. means unverified.

| Axis | A · Logistic | B · Naive Bayes | C · Linear SVC |
|---|---|---|---|
| Privacy | Local CPU | Local CPU | Local CPU |
| Lineage | BSD-3, same 24 items | BSD-3, same 24 items | BSD-3, same 24 items |
| Performance | 10/10 | 10/10 | 10/10 |
| Function | Label and probability | Label and probability | Label and margin |
| Control | Refit coefficients | Update counts | Refit boundary |
| Cost proxy | 23.92 ms fit | 1.95 ms fit | 2.18 ms fit |
| Operations | Validate calibration | Monitor vocabulary | Extra calibration for probabilities |

All routes avoid metered API calls. A single fit includes potential library startup effects. The timing difference cannot establish a cost advantage. Monetary TCO is N.V. because CPU rates, energy use and maintenance time were unavailable. Labelling, monitoring and periodic retraining remain ongoing work.

## 5. Hard filters

| Constraint | A | B | C |
|---|---|---|---|
| Local access and permitted synthetic inputs | Pass | Pass | Pass |
| No credentials requested, RAI3 | Pass | Pass | Pass |
| Three valid action labels | Pass | Pass | Pass |
| Pre-run eligibility | Yes | Yes | Yes |
| Routing screen, pending before execution | Pass | Pass | Pass |
| End-to-end acceptance | Untested | Untested | Untested |

All three qualified for the same component test. Quality was the first priority, followed by ease of maintenance and inference time. NFR1 requires at least 90% of 30 complete responses within ten seconds. The timings here cover only routing. The full 20-case tool-selection test, missing-information handling (NFR4), scope refusal (RAI2), grounding and tool execution remain open.

<!-- page -->

## 6. Private mini evaluation

Set v1 contains four policy, three order and three refund questions. The Week 2 controlled-tools decision defines the expected action. Score one point for an exact match to the requested action. Explicit requests override incidental words. Errors score zero. Labels were fixed before fitting and excluded from prediction. The ten cases were held out from training and tuning.

Python 3.12.16, scikit-learn 1.8.0, NumPy 2.3.5 and SciPy 1.17.0 ran on Linux, AMD EPYC 9V74 CPU. Each pipeline used default word TF-IDF and estimator defaults with seed 42 where supported. One sequential pass per model timed vectorisation and prediction per question using a monotonic performance counter. No network, retrieval, tool calls or fitting entered inference time.

| Model | Attempted / completed / scored | Errors | Correct | Median / max ms |
|---|---|---|---|---|
| A | 10 / 10 / 10 | 0 | 10/10 | 0.277 / 0.589 |
| B | 10 / 10 / 10 | 0 | 10/10 | 0.256 / 0.360 |
| C | 10 / 10 / 10 | 0 | 10/10 | 0.264 / 0.405 |

Each achieved 100% coverage and 100% accuracy on planned and completed cases. Each scored 4/4 policy, 3/3 order and 3/3 refund. No errors occurred, including on a negated refund request. Shared vocabulary may inflate accuracy. Unseen wording, mixed languages and multiple simultaneous requests remain risks.

## 7. Selection and trade-offs

B is provisional. Its simple count updates and lowest observed median favour a first prototype. The timing gap is too small to establish superiority. A remains an alternative if validated confidence estimates become important.

## 8. Adaptation

Keep the fitted baseline. Add input validation and a clarification path before tool dispatch. Test unseen wording before changing features. Prompting and PEFT do not apply to this classifier. Reserve retrieval for downstream policy answers.

## 9. Revisit triggers

Below 18/20 correct routes, review confusions and retest all three on fresh cases. If p90 exceeds ten seconds, profile the full workflow. Pause affected data use if permissions or the quality gate change. Reconsider B if independent trials favour another candidate.

## 10. Decision version

Version 1.0 · Lavinia Mary · 20 December 2026 · Review pending. Evidence includes Week 2 requirements, evaluation criteria and ADRs, Week 4 quality report, Week 5 runner, private JSON and results CSV.
