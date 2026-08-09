# Literature review: retrieval-augmented generation for medical question answering

## Introduction

This review synthesises 10 retained studies on **retrieval-augmented generation for medical question answering**. Rather than reproducing paper-by-paper summaries, it organises the corpus around recurring research mechanisms, compares the available findings and methods, and keeps evidence limitations visible throughout.

## System design and core mechanisms

This stream comprises 7 studies addressing **system design and core mechanisms**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P004, P008, P002, P010, P009, P007, P006]

The directly traceable records provide complementary observations rather than one uniform result: SUMMARY: Recent proprietary large language models (LLMs), such as GPT-4, have achieved a milestone in tackling diverse challenges in the biomedical domain, ranging from multiple-choice questions to long-form generations. [P004]; Through experiments, we find that even the current best method can only achieve 36.7\%, 42.0\%, and 70.1\% of test accuracy on the English, traditional Chinese, and simplified Chinese questions, respectively. [P008]; Retrieval-augmented generation (RAG) is a pivotal innovation that improves the accuracy and relevance of LLM responses by integrating LLMs with a search engine and external sources of knowledge. [P002]

The methodological record also warrants comparison: Using three major medical question-answering benchmark datasets, experimental results of Self-BioRAG demonstrate significant performance gains by achieving a 7.2% absolute improvement on average over the state-of-the-art open-foundation model with a parameter size of 7B or less. [P004]; We implement both rule-based and popular neural methods by sequentially combining a document retriever and a machine comprehension model. [P008]; Specifically, we propose a map-reduce strategy, BriefContext, to combat the "lost-in-the-middle" issue without modifying the model weights. [P002] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P004, P008, P002, P009, P007, P006]

## Evaluation, benchmarking, and performance

This stream comprises 2 studies addressing **evaluation, benchmarking, and performance**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P005, P001]

The directly traceable records provide complementary observations rather than one uniform result: To test the capability of RAG sys- tems to find related documents and answer the question accordingly, we build PubMedQA* by re- moving given contexts in the 500 expert-annotated test samples of PubMedQA following (Lála et al., 2023). [P005]; However, while impressive, the required quality bar for medical applications remains far from being achieved. [P001]

The methodological record also warrants comparison: Data, code, and fine-tuned models will be made publicly available.1 [P001] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P001]

## Application contexts and task adaptation

This stream comprises 1 studies addressing **application contexts and task adaptation**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P003]

The directly traceable records provide complementary observations rather than one uniform result: CONCLUSIONS: Our results show the potential for LLMs with access to domain-specific corpora to be effective in clinical decision-making. [P003]

The methodological record also warrants comparison: BACKGROUND: Large language models (LLMs) have recently shown impressive zero-shot capabilities, whereby they can use auxiliary data, without the availability of task-specific training examples, to complete a variety of natural language tasks, such as summarization, dialogue gene… [P003] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P003]

## Research methods and evidence bases

This stream comprises 0 studies addressing **research methods and evidence bases**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. 

The retained records do not contain enough complete, reader-ready result statements to justify a substantive synthesis beyond this thematic scope.

## Conclusion and research agenda

Across the themes, the corpus documents several routes into the topic but provides uneven depth of evidence, methodological detail, and full-text availability. The most defensible agenda is therefore to strengthen thin themes and compare mechanisms across compatible designs, rather than infer a single general effect from heterogeneous studies.

## References

- [P001] Iñigo Alonso, Maite Oronoz, Rodrigo Agerri (2024). MedExpQA: Multilingual benchmarking of Large Language Models for Medical Question Answering. Artificial Intelligence in Medicine. https://doi.org/10.1016/j.artmed.2024.102938
- [P002] Gongbo Zhang, Zihan Xu, Qiao Jin, Fangyi Chen, Yilu Fang, Yi Liu, Justin F. Rousseau, Ziyang Xu, Zhiyong Lu, Chunhua Weng, Yifan Peng (2025). Leveraging long context in retrieval augmented language models for medical question answering. npj Digital Medicine. https://doi.org/10.1038/s41746-025-01651-w
- [P003] Cyril Zakka, Rohan Shad, Akash Chaurasia, Alex R. Dalal, Jennifer L. Kim, Michael Moor, Robyn Fong, C. Phillips, Kevin Alexander, Euan A. Ashley, Jack Boyd, Kathleen Boyd, Karen G. Hirsch, Curt Langlotz, Rita Lee, Joanna Melia, Joanna Nelson, Karim Sallam, Stacey Tullis, Melissa A. Vogelsong, John P. Cunningham, William Hiesinger (2024). Almanac — Retrieval-Augmented Language Models for Clinical Medicine. NEJM AI. https://doi.org/10.1056/aioa2300068
- [P004] Minbyul Jeong, Jiwoong Sohn, Mujeen Sung, Jaewoo Kang (2024). Improving medical reasoning through retrieval and self-reflection with retrieval-augmented large language models. Bioinformatics. https://doi.org/10.1093/bioinformatics/btae238
- [P005] Guangzhi Xiong, Qiao Jin, Zhiyong Lu, Aidong Zhang (2024). Benchmarking Retrieval-Augmented Generation for Medicine. https://doi.org/10.18653/v1/2024.findings-acl.372
- [P006] Fnu Neha, Deepshikha Bhati, Deepak Kumar Shukla (2025). Retrieval-Augmented Generation (RAG) in Healthcare: A Comprehensive Review. AI. https://doi.org/10.3390/ai6090226
- [P007] Arunabh Bora, Heriberto Cuayáhuitl (2024). Systematic Analysis of Retrieval-Augmented Generation-Based LLMs for Medical Chatbot Applications. Machine Learning and Knowledge Extraction. https://doi.org/10.3390/make6040116
- [P008] Di Jin, Eileen Pan, Nassim Oufattole, Wei‐Hung Weng, Hanyi Fang, Peter Szolovits (2020). PRAG: Paninian Retrieval-Augmented Generation for Safety-Critical Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2009.13081
- [P009] Yucheng Shi, Shaochen Xu, Yang, Tianze, Zhengliang Liu, Tianming Liu, Li, Quanzheng, Xiang Li, Ninghao Liu (2023). MKRAG: Medical Knowledge Retrieval Augmented Generation for Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2309.16035
- [P010] Jiwoong Sohn, Yein Park, Chanwoong Yoon, Sihyeon Park, Hyeon Seok Hwang, Mujeen Sung, Hyunjae Kim, Jaewoo Kang (2024). Rationale-Guided Retrieval Augmented Generation for Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2411.00300
