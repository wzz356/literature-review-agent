# Literature review: retrieval-augmented generation for medical question answering

## Introduction

This review synthesises 19 retained studies on **retrieval-augmented generation for medical question answering**. Rather than reproducing paper-by-paper summaries, it organises the corpus around recurring research mechanisms, compares the available findings and methods, and keeps evidence limitations visible throughout.

## Rag: research mechanisms and evidence

This theme comprises 7 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'rag'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P012, P006, P015, P010, P001, P008, P019]

Taken together, the studies point to related rather than identical observations: To test the capability of RAG sys- tems to find related documents and answer the question accordingly, we build PubMedQA* by re- moving given contexts in the 500 expert-annotated test samples of PubMedQA following (Lála et al., 2023). [P012]; The GPT4 LLM-RAG model with international guidelines generated answers within 20 s and achieved the highest accuracy, which was significantly better than human-generated responses (96.4% vs. [P006]; Results in the medical domain revealed that Fine-tuning and RAG are crucial for improved performance, and that methodology Type A outperforms Type B. [P015]

The methodological record also warrants comparison: LLM Method MIRAGE Benchmark Dataset Avg. [P012]; The GPT4 LLM-RAG model with international guidelines generated answers within 20 s and achieved the highest accuracy, which was significantly better than human-generated responses (96.4% vs. [P006]; Results in the medical domain revealed that Fine-tuning and RAG are crucial for improved performance, and that methodology Type A outperforms Type B. [P015] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P006, P015, P001]

## Retrieval: research mechanisms and evidence

This theme comprises 10 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'retrieval'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P003, P018, P007, P005, P013, P009, P016, P011, P017, P014]

Taken together, the studies point to related rather than identical observations: We propose a human evaluation framework for model answers along multiple axes including factuality, comprehension, reasoning, possible harm and bias. [P003]; INTRODUCTION L ARGE language models (LLMs) have achieved remark- able success, though they still face significant limitations, especially in domain-specific or knowledge-intensive tasks [1], notably producing “hallucinations” [2] when handling queries beyond their training data or requiring current information. [P018]; CONCLUSIONS: Our results show the potential for LLMs with access to domain-specific corpora to be effective in clinical decision-making. [P007]

The methodological record also warrants comparison: We propose a human evaluation framework for model answers along multiple axes including factuality, comprehension, reasoning, possible harm and bias. [P003]; 10 introduces an innovative method for integrating knowledge into white-box models via directive fine-tuning [75]. [P018]; Utilizing OpenAI's GPT-4 Turbo model, we developed a customized LLM framework that incorporates retrieval augmented generation (RAG) and prompt engineering. [P005] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P003, P007, P005, P016, P017, P014]

## Applications: research mechanisms and evidence

This theme comprises 1 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'applications'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P004]

Taken together, the studies point to related rather than identical observations: While specialist answers were still preferred overall, both specialists and generalists rated Med-PaLM 2 to be as safe as physician answers, demonstrating its growing potential in real-world medical applications. [P004]

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P004]

## Healthcare: research mechanisms and evidence

This theme comprises 1 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'healthcare'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P002]

Taken together, the studies point to related rather than identical observations: The findings of this survey exert a profound impact on spurring innovation in practical applications and addressing inherent challenges within the academic and medical communities. [P002]

The methodological record also warrants comparison: Our survey meticulously searched for papers with keywords such as “medical,” “clinical,” “healthcare,” and “LLMs” across various databases, including ACM and Google Scholar. [P002] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P002]

## Conclusion and research agenda

Across the themes, the corpus documents several routes into the topic but provides uneven depth of evidence, methodological detail, and full-text availability. The most defensible agenda is therefore to strengthen thin themes and compare mechanisms across compatible designs, rather than infer a single general effect from heterogeneous studies.

## References

- [P001] Mohamed Abo El-Enen, Sally Saad, Taymoor Nazmy (2025). A survey on retrieval-augmentation generation (RAG) models for healthcare applications. Neural Computing and Applications. https://doi.org/10.1007/s00521-025-11666-9
- [P002] Dandan Wang, Shiqing Zhang (2024). Large language models in medical and healthcare fields: applications, advances, and challenges. Artificial Intelligence Review. https://doi.org/10.1007/s10462-024-10921-0
- [P003] Karan Singhal, Shekoofeh Azizi, Tao Tu, S. Sara Mahdavi, Jason Lee, Hyung Won Chung, Nathan Scales, Ajay Kumar Tanwani, Heather Cole-Lewis, Stephen Pfohl, Perry W. Payne, Martin Seneviratne, Paul Gamble, Christopher Kelly, Abubakr Babiker, Nathanael Schärli, Aakanksha Chowdhery, P. Mansfield, Dina Demner‐Fushman, Blaise Agüera y Arcas, Dale R. Webster, Greg S. Corrado, Yossi Matias, Katherine Chou, Juraj Gottweis, Nenad Tomašev, Yun Liu, Alvin Rajkomar, Joëlle Barral, Christopher Semturs, Alan Karthikesalingam, Vivek Natarajan (2023). Large language models encode clinical knowledge. Nature. https://doi.org/10.1038/s41586-023-06291-2
- [P004] K. K. Singhal, Tao Tu, Juraj Gottweis, Rory Sayres, Ellery Wulczyn, Mohamed Amin, Le Hou, Kevin Clark, Stephen Pfohl, Heather Cole-Lewis, Darlene Neal, Qazi Mamunur Rashid, Mike Schaekermann, Amy Wang, Dev Dash, Jonathan H. Chen, Nigam H. Shah, Sami Lachgar, P. Mansfield, Sushant Prakash, Bradley Green, Ewa Dominowska, Blaise Agüera y Arcas, Nenad Tomašev, Yun Liu, Renee Wong, Christopher Semturs, S. Sara Mahdavi, Joëlle Barral, Dale R. Webster, Greg S. Corrado, Yossi Matias, Shekoofeh Azizi, Alan Karthikesalingam, Vivek Natarajan (2025). Toward expert-level medical question answering with large language models. Nature Medicine. https://doi.org/10.1038/s41591-024-03423-7
- [P005] Simone Kresevic, Mauro Giuffrè, Miloš Ajčević, Agostino Accardo, Lory Saveria Crocè, Dennis Shung (2024). Optimization of hepatological clinical guidelines interpretation by large language models: a retrieval augmented generation-based framework. npj Digital Medicine. https://doi.org/10.1038/s41746-024-01091-y
- [P006] Yu He Ke, Liyuan Jin, Kabilan Elangovan, Hairil Rizal Abdullah, Nan Liu, Alex Tiong Heng Sia, Chai Rick Soh, Joshua Yi Min Tung, Jasmine Chiat Ling Ong, Chang‐Fu Kuo, Shaochun Wu, Vesela Kovacheva, Daniel Shu Wei Ting (2025). Retrieval augmented generation for 10 large language models and its generalizability in assessing medical fitness. npj Digital Medicine. https://doi.org/10.1038/s41746-025-01519-z
- [P007] Cyril Zakka, Rohan Shad, Akash Chaurasia, Alex R. Dalal, Jennifer L. Kim, Michael Moor, Robyn Fong, C. Phillips, Kevin Alexander, Euan A. Ashley, Jack Boyd, Kathleen Boyd, Karen G. Hirsch, Curt Langlotz, Rita Lee, Joanna Melia, Joanna Nelson, Karim Sallam, Stacey Tullis, Melissa A. Vogelsong, John P. Cunningham, William Hiesinger (2024). Almanac — Retrieval-Augmented Language Models for Clinical Medicine. NEJM AI. https://doi.org/10.1056/aioa2300068
- [P008] Mujahid Quidwai, Alessandro Laganà (2024). A RAG Chatbot for Precision Medicine of Multiple Myeloma. medRxiv. https://doi.org/10.1101/2024.03.14.24304293
- [P009] Lameck Mbangula Amugongo, Pietro Mascheroni, Steven E. Brooks, Stefan Doering, Jan Seidel (2025). Retrieval augmented generation for large language models in healthcare: A systematic review. PLOS Digital Health. https://doi.org/10.1371/journal.pdig.0000877
- [P010] Peng Xia, Kangyu Zhu, Haoran Li, Hongtu Zhu, Yun Li, Gang Li, Linjun Zhang, Huaxiu Yao (2024). RULE: Reliable Multimodal RAG for Factuality in Medical Vision Language Models. https://doi.org/10.18653/v1/2024.emnlp-main.62
- [P011] Shenglai Zeng, Jiankun Zhang, Pengfei He, Yiding Liu, Yue Xing, Xu Han, Jie Ren, Chang Yi, Shuaiqiang Wang, Dawei Yin, Jiliang Tang (2024). The Good and The Bad: Exploring Privacy Issues in Retrieval-Augmented Generation (RAG). https://doi.org/10.18653/v1/2024.findings-acl.267
- [P012] Guangzhi Xiong, Qiao Jin, Zhiyong Lu, Aidong Zhang (2024). Benchmarking Retrieval-Augmented Generation for Medicine. https://doi.org/10.18653/v1/2024.findings-acl.372
- [P013] Iryna Hartsock, Ghulam Rasool (2024). Vision-language models for medical report generation and visual question answering: a review. Frontiers in Artificial Intelligence. https://doi.org/10.3389/frai.2024.1430984
- [P014] Fnu Neha, Deepshikha Bhati, Deepak Kumar Shukla (2025). Retrieval-Augmented Generation (RAG) in Healthcare: A Comprehensive Review. AI. https://doi.org/10.3390/ai6090226
- [P015] Arunabh Bora, Heriberto Cuayáhuitl (2024). Systematic Analysis of Retrieval-Augmented Generation-Based LLMs for Medical Chatbot Applications. Machine Learning and Knowledge Extraction. https://doi.org/10.3390/make6040116
- [P016] Jing Miao, Charat Thongprayoon, Supawadee Suppadungsuk, Oscar A. Garcia Valencia, Wisit Cheungpasitporn (2024). Integrating Retrieval-Augmented Generation with Large Language Models in Nephrology: Advancing Practical Applications. Medicina. https://doi.org/10.3390/medicina60030445
- [P017] Di Jin, Eileen Pan, Nassim Oufattole, Wei‐Hung Weng, Hanyi Fang, Peter Szolovits (2020). PRAG: Paninian Retrieval-Augmented Generation for Safety-Critical Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2009.13081
- [P018] Yunfan Gao, Yun Xiong, Xinyu Gao, Kangxiang Jia, Jinliu Pan, Yuxi Bi, Yi Dai, Jiawei Sun, Wang, Meng, Wang, Haofen (2023). Retrieval-Augmented Generation for Large Language Models: A Survey. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2312.10997
- [P019] Jiwoong Sohn, Yein Park, Chanwoong Yoon, Sihyeon Park, Hyeon Seok Hwang, Mujeen Sung, Hyunjae Kim, Jaewoo Kang (2024). Rationale-Guided Retrieval Augmented Generation for Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2411.00300
