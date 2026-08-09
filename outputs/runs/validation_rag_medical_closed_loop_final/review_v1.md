# Literature review: retrieval-augmented generation for medical question answering

## Introduction

This review synthesises 8 retained studies on **retrieval-augmented generation for medical question answering**. Rather than reproducing paper-by-paper summaries, it organises the corpus around recurring research mechanisms, compares the available findings and methods, and keeps evidence limitations visible throughout.

## System design and core mechanisms

This stream comprises 6 studies addressing **system design and core mechanisms**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P007, P006, P005, P001, P003, P008]

The directly traceable records provide complementary observations rather than one uniform result: Through experiments, we find that even the current best method can only achieve 36.7\%, 42.0\%, and 70.1\% of test accuracy on the English, traditional Chinese, and simplified Chinese questions, respectively. [P007]; Results in the medical domain revealed that Fine-tuning and RAG are crucial for improved performance, and that methodology Type A outperforms Type B. [P006]; Retrieval-Augmented Generation (RAG) enhances large language models (LLMs) by integrating external knowledge retrieval to improve factual consistency and reduce hallucinations. [P005]

The methodological record also warrants comparison: We implement both rule-based and popular neural methods by sequentially combining a document retriever and a machine comprehension model. [P007]; Results in the medical domain revealed that Fine-tuning and RAG are crucial for improved performance, and that methodology Type A outperforms Type B. [P006]; Persistent challenges are identified, including retrieval noise (irrelevant or low-quality retrieved information), domain shift (performance degradation when models are applied to data distributions different from their training set), generation latency, and limited explainabili… [P005] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P007, P006, P005, P001]

## Application contexts and task adaptation

This stream comprises 1 studies addressing **application contexts and task adaptation**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P002]

The directly traceable records provide complementary observations rather than one uniform result: CONCLUSIONS: Our results show the potential for LLMs with access to domain-specific corpora to be effective in clinical decision-making. [P002]

The methodological record also warrants comparison: BACKGROUND: Large language models (LLMs) have recently shown impressive zero-shot capabilities, whereby they can use auxiliary data, without the availability of task-specific training examples, to complete a variety of natural language tasks, such as summarization, dialogue gene… [P002] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P002]

## Evaluation, benchmarking, and performance

This stream comprises 1 studies addressing **evaluation, benchmarking, and performance**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P004]

The directly traceable records provide complementary observations rather than one uniform result: To test the capability of RAG sys- tems to find related documents and answer the question accordingly, we build PubMedQA* by re- moving given contexts in the 500 expert-annotated test samples of PubMedQA following (Lála et al., 2023). [P004]

## Research methods and evidence bases

This stream comprises 0 studies addressing **research methods and evidence bases**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. 

The retained records do not contain enough complete, reader-ready result statements to justify a substantive synthesis beyond this thematic scope.

## Conclusion and research agenda

Across the themes, the corpus documents several routes into the topic but provides uneven depth of evidence, methodological detail, and full-text availability. The most defensible agenda is therefore to strengthen thin themes and compare mechanisms across compatible designs, rather than infer a single general effect from heterogeneous studies.

## References

- [P001] Mohamed Abo El-Enen, Sally Saad, Taymoor Nazmy (2025). A survey on retrieval-augmentation generation (RAG) models for healthcare applications. Neural Computing and Applications. https://doi.org/10.1007/s00521-025-11666-9
- [P002] Cyril Zakka, Rohan Shad, Akash Chaurasia, Alex R. Dalal, Jennifer L. Kim, Michael Moor, Robyn Fong, C. Phillips, Kevin Alexander, Euan A. Ashley, Jack Boyd, Kathleen Boyd, Karen G. Hirsch, Curt Langlotz, Rita Lee, Joanna Melia, Joanna Nelson, Karim Sallam, Stacey Tullis, Melissa A. Vogelsong, John P. Cunningham, William Hiesinger (2024). Almanac — Retrieval-Augmented Language Models for Clinical Medicine. NEJM AI. https://doi.org/10.1056/aioa2300068
- [P003] Mujahid Quidwai, Alessandro Laganà (2024). A RAG Chatbot for Precision Medicine of Multiple Myeloma. medRxiv. https://doi.org/10.1101/2024.03.14.24304293
- [P004] Guangzhi Xiong, Qiao Jin, Zhiyong Lu, Aidong Zhang (2024). Benchmarking Retrieval-Augmented Generation for Medicine. https://doi.org/10.18653/v1/2024.findings-acl.372
- [P005] Fnu Neha, Deepshikha Bhati, Deepak Kumar Shukla (2025). Retrieval-Augmented Generation (RAG) in Healthcare: A Comprehensive Review. AI. https://doi.org/10.3390/ai6090226
- [P006] Arunabh Bora, Heriberto Cuayáhuitl (2024). Systematic Analysis of Retrieval-Augmented Generation-Based LLMs for Medical Chatbot Applications. Machine Learning and Knowledge Extraction. https://doi.org/10.3390/make6040116
- [P007] Di Jin, Eileen Pan, Nassim Oufattole, Wei‐Hung Weng, Hanyi Fang, Peter Szolovits (2020). PRAG: Paninian Retrieval-Augmented Generation for Safety-Critical Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2009.13081
- [P008] Jiwoong Sohn, Yein Park, Chanwoong Yoon, Sihyeon Park, Hyeon Seok Hwang, Mujeen Sung, Hyunjae Kim, Jaewoo Kang (2024). Rationale-Guided Retrieval Augmented Generation for Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2411.00300
