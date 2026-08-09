# Literature review: retrieval-augmented generation for medical question answering

## Introduction

This review synthesises 16 retained studies on **retrieval-augmented generation for medical question answering**. Rather than reproducing paper-by-paper summaries, it organises the corpus around recurring research mechanisms, compares the available findings and methods, and keeps evidence limitations visible throughout.

## System design and core mechanisms

This stream comprises 13 studies addressing **system design and core mechanisms**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P003, P009, P004, P007, P014, P005, P015, P016, P001, P013, P012, P008, P011]

The directly traceable records provide complementary observations rather than one uniform result: Utilizing OpenAI's GPT-4 Turbo model, we developed a customized LLM framework that incorporates retrieval augmented generation (RAG) and prompt engineering. [P003]; This review aims to bridge this gap by assessing RAG-based approaches employed by LLMs in healthcare, focusing on the different steps of retrieval, augmentation and generation. [P009]; The GPT4 LLM-RAG model with international guidelines generated answers within 20 s and achieved the highest accuracy, which was significantly better than human-generated responses (96.4% vs. [P004]

The methodological record also warrants comparison: Utilizing OpenAI's GPT-4 Turbo model, we developed a customized LLM framework that incorporates retrieval augmented generation (RAG) and prompt engineering. [P003]; The GPT4 LLM-RAG model with international guidelines generated answers within 20 s and achieved the highest accuracy, which was significantly better than human-generated responses (96.4% vs. [P004]; Notably, our retrieval-augmented Vicuna-7B model exhibited an accuracy improvement from 44.46% to 48.54%. [P015] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P003, P004, P007, P014, P005, P001, P013, P012, P008]

## Evaluation, benchmarking, and performance

This stream comprises 2 studies addressing **evaluation, benchmarking, and performance**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P010, P002]

The directly traceable records provide complementary observations rather than one uniform result: To test the capability of RAG sys- tems to find related documents and answer the question accordingly, we build PubMedQA* by re- moving given contexts in the 500 expert-annotated test samples of PubMedQA following (Lála et al., 2023). [P010]; Therefore, despite using state-of-the-art RAG methods, our results also demonstrate the difficulty of obtaining and integrating readily available medical knowledge that may positively impact results on downstream evaluations for Medical Question Answering. [P002]

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P002]

## Application contexts and task adaptation

This stream comprises 1 studies addressing **application contexts and task adaptation**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P006]

The retained records do not contain enough complete, reader-ready result statements to justify a substantive synthesis beyond this thematic scope.

The methodological record also warrants comparison: BACKGROUND: Large language models (LLMs) have recently shown impressive zero-shot capabilities, whereby they can use auxiliary data, without the availability of task-specific training examples, to complete a variety of natural language tasks, such as summarization, dialogue gene… [P006] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P006]

## Research methods and evidence bases

This stream comprises 0 studies addressing **research methods and evidence bases**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. 

The retained records do not contain enough complete, reader-ready result statements to justify a substantive synthesis beyond this thematic scope.

## Conclusion and research agenda

Across the themes, the corpus documents several routes into the topic but provides uneven depth of evidence, methodological detail, and full-text availability. The most defensible agenda is therefore to strengthen thin themes and compare mechanisms across compatible designs, rather than infer a single general effect from heterogeneous studies.

## References

- [P001] Thomas Thesen, R. Tuan, J. Blumer, Michael W Lee (2025). LLM‐based generation of USMLE‐style questions with ASPET/AMSPC knowledge objectives: All RAGs and no riches. British Journal of Clinical Pharmacology. https://doi.org/10.1002/bcp.70119
- [P002] Iñigo Alonso, Maite Oronoz, Rodrigo Agerri (2024). MedExpQA: Multilingual Benchmarking of Large Language Models for Medical Question Answering. Artif. Intell. Medicine. https://doi.org/10.1016/j.artmed.2024.102938
- [P003] Simone Kresevic, Mauro Giuffrè, Miloš Ajčević, Agostino Accardo, Lory Saveria Crocè, Dennis Shung (2024). Optimization of hepatological clinical guidelines interpretation by large language models: a retrieval augmented generation-based framework. npj Digital Medicine. https://doi.org/10.1038/s41746-024-01091-y
- [P004] Yu He Ke, Liyuan Jin, Kabilan Elangovan, Hairil Rizal Abdullah, Nan Liu, Alex Tiong Heng Sia, Chai Rick Soh, Joshua Yi Min Tung, Jasmine Chiat Ling Ong, Chang‐Fu Kuo, Shaochun Wu, Vesela Kovacheva, Daniel Shu Wei Ting (2025). Retrieval augmented generation for 10 large language models and its generalizability in assessing medical fitness. npj Digital Medicine. https://doi.org/10.1038/s41746-025-01519-z
- [P005] Gongbo Zhang, Zihan Xu, Qiao Jin, Fangyi Chen, Yilu Fang, Yi Liu, Justin F. Rousseau, Ziyang Xu, Zhiyong Lu, Chunhua Weng, Yifan Peng (2025). Leveraging long context in retrieval augmented language models for medical question answering. npj Digital Medicine. https://doi.org/10.1038/s41746-025-01651-w
- [P006] Cyril Zakka, Rohan Shad, Akash Chaurasia, Alex R. Dalal, Jennifer L. Kim, Michael Moor, Robyn Fong, C. Phillips, Kevin Alexander, Euan A. Ashley, Jack Boyd, Kathleen Boyd, Karen G. Hirsch, Curt Langlotz, Rita Lee, Joanna Melia, Joanna Nelson, Karim Sallam, Stacey Tullis, Melissa A. Vogelsong, John P. Cunningham, William Hiesinger (2024). Almanac — Retrieval-Augmented Language Models for Clinical Medicine. NEJM AI. https://doi.org/10.1056/aioa2300068
- [P007] Minbyul Jeong, Jiwoong Sohn, Mujeen Sung, Jaewoo Kang (2024). Improving medical reasoning through retrieval and self-reflection with retrieval-augmented large language models. Bioinformatics. https://doi.org/10.1093/bioinformatics/btae238
- [P008] Siru Liu, Allison B. McCoy, Adam Wright (2025). Improving large language model applications in biomedicine with retrieval-augmented generation: a systematic review, meta-analysis, and clinical development guidelines. Journal of the American Medical Informatics Association. https://doi.org/10.1093/jamia/ocaf008
- [P009] Lameck Mbangula Amugongo, Pietro Mascheroni, Steven E. Brooks, Stefan Doering, Jan Seidel (2025). Retrieval augmented generation for large language models in healthcare: A systematic review. PLOS Digital Health. https://doi.org/10.1371/journal.pdig.0000877
- [P010] Guangzhi Xiong, Qiao Jin, Zhiyong Lu, Aidong Zhang (2024). Benchmarking Retrieval-Augmented Generation for Medicine. https://doi.org/10.18653/v1/2024.findings-acl.372
- [P011] Qingqing Zhou, Can Liu, Yuchen Duan, Kaijie Sun, Yu Li, Hongxing Kan, Zongyun Gu, Jianhua Shu, Jili Hu (2024). GastroBot: a Chinese gastrointestinal disease chatbot based on the retrieval-augmented generation. Frontiers in Medicine. https://doi.org/10.3389/fmed.2024.1392555
- [P012] Fnu Neha, Deepshikha Bhati, Deepak Kumar Shukla (2025). Retrieval-Augmented Generation (RAG) in Healthcare: A Comprehensive Review. AI. https://doi.org/10.3390/ai6090226
- [P013] Arunabh Bora, Heriberto Cuayáhuitl (2024). Systematic Analysis of Retrieval-Augmented Generation-Based LLMs for Medical Chatbot Applications. Machine Learning and Knowledge Extraction. https://doi.org/10.3390/make6040116
- [P014] Di Jin, Eileen Pan, Nassim Oufattole, Wei‐Hung Weng, Hanyi Fang, Peter Szolovits (2020). PRAG: Paninian Retrieval-Augmented Generation for Safety-Critical Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2009.13081
- [P015] Yucheng Shi, Shaochen Xu, Yang, Tianze, Zhengliang Liu, Tianming Liu, Li, Quanzheng, Xiang Li, Ninghao Liu (2023). MKRAG: Medical Knowledge Retrieval Augmented Generation for Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2309.16035
- [P016] Jiwoong Sohn, Yein Park, Chanwoong Yoon, Sihyeon Park, Hyeon Seok Hwang, Mujeen Sung, Hyunjae Kim, Jaewoo Kang (2024). Rationale-Guided Retrieval Augmented Generation for Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2411.00300
