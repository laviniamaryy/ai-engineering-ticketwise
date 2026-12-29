
# TicketWise — AI-Powered Ticket Support Assistant for CloudJoi
> An AI support assistant that answers ticketing questions using official CloudJoi information and checks simulated order statuses and refund conditions.
<p align="center">
  <img src="docs/ticketwise_logo.png" alt="TicketWise Logo" width="700">
</p>

## Problem Statement
Customers do not always resolve their questions through self-service support information. A Gartner survey found that only 14% of customer service issues were fully resolved through self-service. CloudJoi's ticketing terms also show that refund requests can depend on event conditions, deadlines, and organiser approval.

TicketWise will be a prototype that answers policy questions using official information and uses controlled tools to check simulated order records and refund conditions. It will be evaluated based on policy-answer correctness, source traceability, tool-selection accuracy, simulated tool-result accuracy, and error handling.

## Evidence of the Problem
- **Evidence 1: Self-service support does not always resolve customer issues.**
Gartner reported that only 14% of customer service and support issues were fully resolved through self-service, based on a survey of 5,728 customers conducted in December 2023. This supports the broader need for more effective self-service support, but it is not specific to CloudJoi.

Reference: Gartner. (2024, August 19). Gartner survey finds only 14% of customer service issues are fully resolved in self-service. https://www.gartner.com/en/newsroom/press-releases/2024-08-19-gartner-survey-finds-only-14-percent-of-customer-service-issues-are-fully-resolved-in-self-service

- **Evidence 2: Ticketing enquiries can involve multiple conditions and steps.**
CloudJoi's official refund policy explains that refunds are generally unavailable unless an event is cancelled or postponed. Eligible refunds may also require a request form, submission within a specified period, and compliance with the applicable refund procedure. This demonstrates that answering refund enquiries requires checking specific conditions, although it does not establish that customers find the process difficult.

Reference: CloudJoi. (n.d.). What is CloudJoi's refund and exchange policy? https://help.cloudjoi.com/articles/1746419291-what-is-cloud_joi-s-refund-and-exchange-policy
 
## Initial Related Work / Existing Approaches
- **1. CloudJoi FAQ and Support Knowledge Base:** CloudJoi provides official FAQs and support articles covering ticket retrieval, ticketing policies, and refunds (CloudJoi, n.d.).
**Key limitation:** Users must find and interpret the relevant information themselves; whether this causes difficulties for customers has not been established.  

*Source: Frequently asked questions - CloudJoi. (n.d.). https://www.cloudjoi.com/frequently-asked-questions-faq* 
 
- **2. Retrieval-Augmented Generation (RAG):** Lewis et al. (2020) proposed RAG, which combines language generation with retrieval from external knowledge sources. TicketWise can use this approach to generate answers grounded in CloudJoi's public support documents.
**Key limitation:** Retrieved information does not guarantee that every generated answer will be correct or fully supported by its sources.  

*Source: Lewis, P., Perez, E., Piktus, A., Petroni, F., Karpukhin, V., Goyal, N., Küttler, H., Lewis, M., Yih, W., Rocktäschel, T., Riedel, S., & Kiela, D. (2020, May 22). Retrieval-Augmented Generation for Knowledge-Intensive NLP tasks. arXiv.org. https://arxiv.org/abs/2005.11401*

- **3. API-Bank: A Benchmark for Tool-Augmented LLMs:** Li et al. (2023) introduced a benchmark for evaluating language models that plan and use external tools. This is relevant to TicketWise's order-status and refund-condition tools.
**Key limitation:** The benchmark evaluates general tool-use capabilities rather than TicketWise's specific ticketing-support workflow.

*Source: Li, M., Zhao, Y., Yu, B., Song, F., Li, H., Yu, H., Li, Z., Huang, F., & Li, Y. (2023). API-Bank: a comprehensive benchmark for Tool-Augmented LLMs. Conference on Empirical Methods in Natural Language Processing (EMNLP), 3102–3116. https://doi.org/10.18653/v1/2023.emnlp-main.187*
 
## Project Objectives
- O1: Design a support assistant that retrieves relevant information from public CloudJoi documents and provides source references.

- O2: Implement tool calling for simulated order-status lookup and refund-condition checking, with input validation and appropriate handling of uncertain cases.

- O3: Evaluate tool-selection accuracy, order-lookup correctness, policy-answer correctness, source support, and error handling using a prepared test set.

## Target Users
CloudJoi customers seeking help with ticket retrieval, ticketing policies, order status, or refund conditions. Testing will use prepared questions and synthetic order records, not real customer accounts.

## Data Sources
- [Source 1: CloudJoi Frequently Asked Questions — https://www.cloudjoi.com/frequently-asked-questions-faq]
- [Source 2: CloudJoi Ticketing Terms & Conditions — https://www.cloudjoi.com/ticketing-tnc]
- [Source 3: CloudJoi Refund and Exchange Policy — https://help.cloudjoi.com/articles/1746419291-what-is-cloud_joi-s-refund-and-exchange-policy]


## Weekly Progress
| Week | Focus | Deliverable | Status |
|------|-------|-------------|--------|
| W1 | System map + project scope | README + docs | ✅ |
| W2 | Requirements, evaluation criteria and architecture | Requirements specification, evaluation criteria, V1 architecture diagram and architecture decisions | ✅ |
| W3 | Data Engineering for AI: Pipelines, Lineage and Workflows | Pipeline Notebook, Data Inventory, Pipeline Diagram and Prepared Data Export | ✅ |
| W4 | Data Quality and Responsible Data Practices | Quality Assessment Notebook, Cleaned Corpus, Validation Evidence, Coverage Analysis and Data Quality Report | ✅ |
| W5 | Selecting the Right Model: Build, Buy, or Fine-Tune | Model Selection Decision Record, Private Mini Evaluation, Model Evaluation Script and Evaluation Results | ✅ |
| W6 | AI Integration: Prompt Engineering, Structured Outputs and Guardrails | Integration Configurations, Structured Output Contract, Guardrails, Security Tests, Integrated AI Service and Integration Report | ✅ |
| W7 | RAG and Agentic AI: Building Context-Aware Systems | Source Review, RAG Implementation, Model Comparison, V1–V2 Evaluation, Interactive Prototype and V2 Report | ✅ |


## Topic 4 Data Quality Handover

The prepared CloudJoi corpus was assessed for completeness, consistency, accuracy, timeliness, uniqueness, coverage, potential bias and responsible data practices.

The reviewed corpus for subsequent development is:
- `data/prepared_chunks_clean.jsonl`
- `data/chunks_clean.pkl`

The cleaned corpus retains the original source and provenance metadata. It is approved for further development with conditions, as documented in `docs/week4_data_quality_report.md`. Known limitations and unresolved quality issues must be considered when using the corpus in later stages.

## Topic 5 Model Selection Handover

Three classification models were compared to evaluate TicketWise's ability to select the appropriate action for ticket-related enquiries.

All three models achieved 10 out of 10 correct classifications in the private mini evaluation. Multinomial Naive Bayes was provisionally selected for intent classification based on the preliminary evaluation results.

The supporting artefacts are:
- [Model Selection Decision Record](docs/week5_model_selection_decision_record.md)
- [Model Evaluation Script](evaluation/week5_router.py)
- [Evaluation Results Summary](evaluation/week5_summary.csv)

The detailed evaluation questions and execution results are retained separately for private evaluation.

Further testing is required to evaluate answer generation, source grounding, tool execution and scope handling.

## Topic 6 AI Integration Handover

The selected Multinomial Naive Bayes model was integrated into a reusable TicketWise service with input validation, structured-output validation and guardrails.

Configuration V1 was selected based on the evaluation results. The final integrated service correctly classified all ten original evaluation enquiries and passed seven out of eight security tests, with no new regressions or detected prohibited behaviour.

The supporting artefacts are:
- [Integration Report](docs/week6_integration_report.md)
- [Integrated AI Service](src/week6_service.py)
- [Configuration Comparison Summary](evaluation/week6_configuration_summary.csv)
- [Security Test Results](evaluation/week6_security_tests.csv)
- [Integration Results Summary](evaluation/week6_integration_summary.csv)
- [Integration Bundle](config/integration_bundle_v1.json)

One legitimate e-ticket enquiry was incorrectly sent for review. Further evaluation and improvements are required.

The next development milestone is to integrate document-grounded policy answers and simulated order and refund-condition tools with the existing intent-classification component.

## Topic 7 AI Enhancement Handover

The existing TicketWise integration was enhanced with local retrieval-augmented policy guidance using Nomic embeddings and Llama 3.2.

A total of 40 reviewed CloudJoi knowledge records were used for semantic retrieval. Seven RAG implementation versions and two language model sizes were compared before selecting RAG V1.6 with Llama 3.2 1B.

The V2 integration retained the original 10/10 intent-classification results and 7/8 security test results. It also passed 3/6 additional policy functionality checks and all five controlled failure tests.

The supporting artefacts are:
- [V2 Integration Report](docs/week7_v2_report.md)
- [V2 Interaction Workflow](docs/week7_interaction_workflow.png)
- [Retrieval Implementation](src/week7_retrieval.py)
- [RAG Implementation](src/week7_rag.py)
- [V2 Integrated AI Service](src/week7_service.py)
- [Interactive TicketWise Prototype](src/week7_demo.py)
- [RAG Comparison Summary](evaluation/week7_rag_comparison_summary.csv)
- [Language Model Comparison Summary](evaluation/week7_model_comparison_summary.csv)
- [V1–V2 Evaluation Summary](evaluation/week7_v2_summary.csv)
- [Final Test Summary](evaluation/week7_final_summary.csv)
- [V2 Integration Bundle](config/integration_bundle_v2.json)

The detailed evaluation specifications, execution results and generated embedding index are retained locally.

The V2 prototype is provisionally accepted for continued development. False refusals, source freshness limitations and the existing intent-routing limitation remain unresolved.

The next development milestone is to improve policy-answer coverage and implement simulated order-status lookup and refund-condition assessment.