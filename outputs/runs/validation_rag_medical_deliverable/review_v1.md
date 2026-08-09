# Literature review: retrieval-augmented generation for medical question answering

## Introduction

This review synthesises 15 retained studies on **retrieval-augmented generation for medical question answering**. Rather than reproducing paper-by-paper summaries, it organises the corpus around recurring research mechanisms, compares the available findings and methods, and keeps evidence limitations visible throughout.

## System design and core mechanisms

This stream comprises 12 studies addressing **system design and core mechanisms**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P002, P009, P014, P007, P003, P006, P004, P008, P015, P013, P012, P011]

The directly traceable records provide complementary observations rather than one uniform result: Utilizing OpenAI's GPT-4 Turbo model, we developed a customized LLM framework that incorporates retrieval augmented generation (RAG) and prompt engineering. [P002]; This review aims to bridge this gap by assessing RAG-based approaches employed by LLMs in healthcare, focusing on the different steps of retrieval, augmentation and generation. [P009]; OBJECTIVE: The objectives of this study are to synthesize findings from recent research of retrieval-augmented generation (RAG) and large language models (LLMs) in biomedicine and provide clinical development guidelines to improve effectiveness. [P007]

The methodological record also warrants comparison: Utilizing OpenAI's GPT-4 Turbo model, we developed a customized LLM framework that incorporates retrieval augmented generation (RAG) and prompt engineering. [P002]; In this article, we showcase the creation of a specialized ChatGPT model integrated with a RAG system, tailored to align with the KDIGO 2023 guidelines for chronic kidney disease. [P014]; Searches were performed in 3 databases (PubMed, Embase, PsycINFO) using terms related to "retrieval augmented generation" and "large language model," for articles published in 2023 and 2024. [P007] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P002, P014, P007, P003, P006, P004, P008, P015, P013, P012]

## Evaluation, benchmarking, and performance

This stream comprises 2 studies addressing **evaluation, benchmarking, and performance**. Their comparability arises from a shared analytical role rather than a shared search term; the interpretation therefore remains bounded by each study's setting and evidence base. [P010, P001]

The directly traceable records provide complementary observations rather than one uniform result: To test the capability of RAG sys- tems to find related documents and answer the question accordingly, we build PubMedQA* by re- moving given contexts in the 500 expert-annotated test samples of PubMedQA following (Lála et al., 2023). [P010]; Therefore, despite using state-of-the-art RAG methods, our results also demonstrate the difficulty of obtaining and integrating readily available medical knowledge that may positively impact results on downstream evaluations for Medical Question Answering. [P001]

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P001]

## Application contexts and task adaptation

This stream comprises 1 study addressing **application contexts and task adaptation**. Its placement reflects a shared analytical role rather than a shared search term; interpretation therefore remains bounded by that study's setting and evidence base. [P005]

The retained records do not contain enough complete, reader-ready result statements to justify a substantive synthesis beyond this thematic scope.

The methodological record also warrants comparison: BACKGROUND: Large language models (LLMs) have recently shown impressive zero-shot capabilities, whereby they can use auxiliary data, without the availability of task-specific training examples, to complete a variety of natural language tasks, such as summarization, dialogue generation, and question answering. [P005] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P005]

## Conclusion and research agenda

Across the themes, the corpus documents several routes into the topic but provides uneven depth of evidence, methodological detail, and full-text availability. The most defensible agenda is therefore to strengthen thin themes and compare mechanisms across compatible designs, rather than infer a single general effect from heterogeneous studies.

## References

- [P001] Iñigo Alonso, Maite Oronoz, Rodrigo Agerri (2024). MedExpQA: Multilingual benchmarking of Large Language Models for Medical Question Answering. Artificial Intelligence in Medicine. https://doi.org/10.1016/j.artmed.2024.102938
- [P002] Simone Kresevic, Mauro Giuffrè, Miloš Ajčević, Agostino Accardo, Lory Saveria Crocè, Dennis Shung (2024). Optimization of hepatological clinical guidelines interpretation by large language models: a retrieval augmented generation-based framework. npj Digital Medicine. https://doi.org/10.1038/s41746-024-01091-y
- [P003] Yu He Ke, Liyuan Jin, Kabilan Elangovan, Hairil Rizal Abdullah, Nan Liu, Alex Tiong Heng Sia, Chai Rick Soh, Joshua Yi Min Tung, Jasmine Chiat Ling Ong, Chang‐Fu Kuo, Shaochun Wu, Vesela Kovacheva, Daniel Shu Wei Ting (2025). Retrieval augmented generation for 10 large language models and its generalizability in assessing medical fitness. npj Digital Medicine. https://doi.org/10.1038/s41746-025-01519-z
- [P004] Rui Yang, Yilin Ning, Emilia Keppo, Mingxuan Liu, Chuan Hong, Danielle S. Bitterman, Jasmine Chiat Ling Ong, Daniel Shu Wei Ting, Nan Liu (2025). Retrieval-augmented generation for generative artificial intelligence in health care. npj Health Systems. https://doi.org/10.1038/s44401-024-00004-1
- [P005] Cyril Zakka, Rohan Shad, Akash Chaurasia, Alex R. Dalal, Jennifer L. Kim, Michael Moor, Robyn Fong, C. Phillips, Kevin Alexander, Euan A. Ashley, Jack Boyd, Kathleen Boyd, Karen G. Hirsch, Curt Langlotz, Rita Lee, Joanna Melia, Joanna Nelson, Karim Sallam, Stacey Tullis, Melissa A. Vogelsong, John P. Cunningham, William Hiesinger (2024). Almanac — Retrieval-Augmented Language Models for Clinical Medicine. NEJM AI. https://doi.org/10.1056/aioa2300068
- [P006] Minbyul Jeong, Jiwoong Sohn, Mujeen Sung, Jaewoo Kang (2024). Improving medical reasoning through retrieval and self-reflection with retrieval-augmented large language models. Bioinformatics. https://doi.org/10.1093/bioinformatics/btae238
- [P007] Siru Liu, Allison B. McCoy, Adam Wright (2025). Improving large language model applications in biomedicine with retrieval-augmented generation: a systematic review, meta-analysis, and clinical development guidelines. Journal of the American Medical Informatics Association. https://doi.org/10.1093/jamia/ocaf008
- [P008] Xuejiao Zhao, Siyan Liu, Su-Yin Yang, Chunyan Miao (2025). MedRAG: Enhancing Retrieval-augmented Generation with Knowledge Graph-Elicited Reasoning for Healthcare Copilot. https://doi.org/10.1145/3696410.3714782
- [P009] Lameck Mbangula Amugongo, Pietro Mascheroni, Steven E. Brooks, Stefan Doering, Jan Seidel (2025). Retrieval augmented generation for large language models in healthcare: A systematic review. PLOS Digital Health. https://doi.org/10.1371/journal.pdig.0000877
- [P010] Guangzhi Xiong, Qiao Jin, Zhiyong Lu, Aidong Zhang (2024). Benchmarking Retrieval-Augmented Generation for Medicine. https://doi.org/10.18653/v1/2024.findings-acl.372
- [P011] Qingqing Zhou, Can Liu, Yuchen Duan, Kaijie Sun, Yu Li, Hongxing Kan, Zongyun Gu, Jianhua Shu, Jili Hu (2024). GastroBot: a Chinese gastrointestinal disease chatbot based on the retrieval-augmented generation. Frontiers in Medicine. https://doi.org/10.3389/fmed.2024.1392555
- [P012] Fnu Neha, Deepshikha Bhati, Deepak Kumar Shukla (2025). Retrieval-Augmented Generation (RAG) in Healthcare: A Comprehensive Review. AI. https://doi.org/10.3390/ai6090226
- [P013] Arunabh Bora, Heriberto Cuayáhuitl (2024). Systematic Analysis of Retrieval-Augmented Generation-Based LLMs for Medical Chatbot Applications. Machine Learning and Knowledge Extraction. https://doi.org/10.3390/make6040116
- [P014] Jing Miao, Charat Thongprayoon, Supawadee Suppadungsuk, Oscar A. Garcia Valencia, Wisit Cheungpasitporn (2024). Integrating Retrieval-Augmented Generation with Large Language Models in Nephrology: Advancing Practical Applications. Medicina. https://doi.org/10.3390/medicina60030445
- [P015] Di Jin, Eileen Pan, Nassim Oufattole, Wei‐Hung Weng, Hanyi Fang, Peter Szolovits (2020). PRAG: Paninian Retrieval-Augmented Generation for Safety-Critical Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2009.13081
