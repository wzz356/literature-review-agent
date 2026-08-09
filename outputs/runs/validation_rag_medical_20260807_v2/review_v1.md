# Literature review: retrieval-augmented generation for medical question answering

## Introduction

This review synthesises 28 retained studies on **retrieval-augmented generation for medical question answering**. Rather than reproducing paper-by-paper summaries, it organises the corpus around recurring research mechanisms, compares the available findings and methods, and keeps evidence limitations visible throughout.

## And: research mechanisms and evidence

This theme comprises 15 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'and'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P004, P005, P013, P026, P002, P006, P017, P022, P007, P023, P021, P010, P025, P028, P019]

Taken together, the studies point to related rather than identical observations: We propose a human evaluation framework for model answers along multiple axes including factuality, comprehension, reasoning, possible harm and bias. [P004]; While specialist answers were still preferred overall, both specialists and generalists rated Med-PaLM 2 to be as safe as physician answers, demonstrating its growing potential in real-world medical applications. [P005]; Grounded Com- positional Semantics for Finding and Describing Images with Sentences. [P013]

The methodological record also warrants comparison: We propose a human evaluation framework for model answers along multiple axes including factuality, comprehension, reasoning, possible harm and bias. [P004]; A survey of research on text simpliﬁcation. [P013]; 10 introduces an innovative method for integrating knowledge into white-box models via directive fine-tuning [75]. [P026] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P004, P005, P002, P006, P022, P007, P023, P021, P019]

## Rag: research mechanisms and evidence

This theme comprises 6 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'rag'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P011, P016, P015, P018, P001, P027]

Taken together, the studies point to related rather than identical observations: Updated information about this survey can be found at: https://advanced-recommender-systems.github.io/RAG-Meets-LLMs/ [P011]; To test the capability of RAG sys- tems to find related documents and answer the question accordingly, we build PubMedQA* by re- moving given contexts in the 500 expert-annotated test samples of PubMedQA following (Lála et al., 2023). [P016]; A.2 Ablation Studies In this section, we present additional ablation studies on the impact of components of the RAG system when extracting private data from the retrieval datasets. [P015]

The methodological record also warrants comparison: Given the powerful abilities of RAG in providing the latest and helpful auxiliary information, Retrieval-Augmented Large Language Models (RA-LLMs) have emerged to harness external and authoritative knowledge bases, rath… [P011]; LLM Method MIRAGE Benchmark Dataset Avg. [P016]; 3 School of Artificial Intelligence, Jilin University 4 International Center of Future Science, Jilin University 5 Engineering Research Center of Knowledge-Driven Human-Machine Intelligence, MOE, China Abstract Retrieva… [P015] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P011, P018, P001]

## Models: research mechanisms and evidence

This theme comprises 4 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'models'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P003, P012, P020, P014]

Taken together, the studies point to related rather than identical observations: We propose a new paradigm for medical AI, which we refer to as generalist medical AI (GMAI). [P003]; Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context The roles are defined as below: • Core Contributor: Individual that had significant impact throughout the project. [P012]; We mention that LLMs could help improve patient care, accelerate medical research, and optimize the efficiency of healthcare systems such as assisted diagnosis. [P020]

The methodological record also warrants comparison: When increasing from 1M tokens to 10M tokens, the model retains 99.2% recall. [P012]; Bleu: a method for automatic evaluation of machine translation. [P014] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P003, P020]

## Language: research mechanisms and evidence

This theme comprises 2 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'language'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P008, P009]

Taken together, the studies point to related rather than identical observations: CONCLUSIONS: Our results show the potential for LLMs with access to domain-specific corpora to be effective in clinical decision-making. [P008]; We believe the proposed PMC-LLaMA model can promote further development of foundation models in medicine, serving as a medical trainable basic generative language backbone; (2) we conduct thorough ablation studies to demonstrate the effectiveness of each proposed component, demonstrating how different training data and model sc… [P009]

The methodological record also warrants comparison: In this article, we describe the procedure for building a powerful, open-source language model specifically designed for medicine applications, termed as PMC-LLaMA. [P009] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P008, P009]

## Large: research mechanisms and evidence

This theme comprises 1 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'large'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P024]

Taken together, the studies point to related rather than identical observations: It helps improve fine-tuning perfor- mance for downstream tasks that bind the task to one of the up- stream training modes. [P024]

The methodological record also warrants comparison: This MoD style of training outperforms the T5 model on many benchmarks. [P024] These differences caution against treating apparently similar findings as directly interchangeable.

## Conclusion and research agenda

Across the themes, the corpus documents several routes into the topic but provides uneven depth of evidence, methodological detail, and full-text availability. The most defensible agenda is therefore to strengthen thin themes and compare mechanisms across compatible designs, rather than infer a single general effect from heterogeneous studies.

## References

- [P001] Mohamed Abo El-Enen, Sally Saad, Taymoor Nazmy (2025). A survey on retrieval-augmentation generation (RAG) models for healthcare applications. Neural Computing and Applications. https://doi.org/10.1007/s00521-025-11666-9
- [P002] Dandan Wang, Shiqing Zhang (2024). Large language models in medical and healthcare fields: applications, advances, and challenges. Artificial Intelligence Review. https://doi.org/10.1007/s10462-024-10921-0
- [P003] Michael Moor, Oishi Banerjee, Zahra Shakeri Hossein Abad, Harlan M. Krumholz, Jure Leskovec, Eric J. Topol, Pranav Rajpurkar (2023). Foundation models for generalist medical artificial intelligence. Nature. https://doi.org/10.1038/s41586-023-05881-4
- [P004] Karan Singhal, Shekoofeh Azizi, Tao Tu, S. Sara Mahdavi, Jason Lee, Hyung Won Chung, Nathan Scales, Ajay Kumar Tanwani, Heather Cole-Lewis, Stephen Pfohl, Perry W. Payne, Martin Seneviratne, Paul Gamble, Christopher Kelly, Abubakr Babiker, Nathanael Schärli, Aakanksha Chowdhery, P. Mansfield, Dina Demner‐Fushman, Blaise Agüera y Arcas, Dale R. Webster, Greg S. Corrado, Yossi Matias, Katherine Chou, Juraj Gottweis, Nenad Tomašev, Yun Liu, Alvin Rajkomar, Joëlle Barral, Christopher Semturs, Alan Karthikesalingam, Vivek Natarajan (2023). Large language models encode clinical knowledge. Nature. https://doi.org/10.1038/s41586-023-06291-2
- [P005] K. K. Singhal, Tao Tu, Juraj Gottweis, Rory Sayres, Ellery Wulczyn, Mohamed Amin, Le Hou, Kevin Clark, Stephen Pfohl, Heather Cole-Lewis, Darlene Neal, Qazi Mamunur Rashid, Mike Schaekermann, Amy Wang, Dev Dash, Jonathan H. Chen, Nigam H. Shah, Sami Lachgar, P. Mansfield, Sushant Prakash, Bradley Green, Ewa Dominowska, Blaise Agüera y Arcas, Nenad Tomašev, Yun Liu, Renee Wong, Christopher Semturs, S. Sara Mahdavi, Joëlle Barral, Dale R. Webster, Greg S. Corrado, Yossi Matias, Shekoofeh Azizi, Alan Karthikesalingam, Vivek Natarajan (2025). Toward expert-level medical question answering with large language models. Nature Medicine. https://doi.org/10.1038/s41591-024-03423-7
- [P006] Simone Kresevic, Mauro Giuffrè, Miloš Ajčević, Agostino Accardo, Lory Saveria Crocè, Dennis Shung (2024). Optimization of hepatological clinical guidelines interpretation by large language models: a retrieval augmented generation-based framework. npj Digital Medicine. https://doi.org/10.1038/s41746-024-01091-y
- [P007] Yu He Ke, Liyuan Jin, Kabilan Elangovan, Hairil Rizal Abdullah, Nan Liu, Alex Tiong Heng Sia, Chai Rick Soh, Joshua Yi Min Tung, Jasmine Chiat Ling Ong, Chang‐Fu Kuo, Shaochun Wu, Vesela Kovacheva, Daniel Shu Wei Ting (2025). Retrieval augmented generation for 10 large language models and its generalizability in assessing medical fitness. npj Digital Medicine. https://doi.org/10.1038/s41746-025-01519-z
- [P008] Cyril Zakka, Rohan Shad, Akash Chaurasia, Alex R. Dalal, Jennifer L. Kim, Michael Moor, Robyn Fong, C. Phillips, Kevin Alexander, Euan A. Ashley, Jack Boyd, Kathleen Boyd, Karen G. Hirsch, Curt Langlotz, Rita Lee, Joanna Melia, Joanna Nelson, Karim Sallam, Stacey Tullis, Melissa A. Vogelsong, John P. Cunningham, William Hiesinger (2024). Almanac — Retrieval-Augmented Language Models for Clinical Medicine. NEJM AI. https://doi.org/10.1056/aioa2300068
- [P009] Chaoyi Wu, Weixiong Lin, Xiaoman Zhang, Ya Zhang, Weidi Xie, Yanfeng Wang (2024). PMC-LLaMA: toward building open-source language models for medicine. Journal of the American Medical Informatics Association. https://doi.org/10.1093/jamia/ocae045
- [P010] Mujahid Quidwai, Alessandro Laganà (2024). A RAG Chatbot for Precision Medicine of Multiple Myeloma. medRxiv. https://doi.org/10.1101/2024.03.14.24304293
- [P011] Wenqi Fan, Yujuan Ding, Liangbo Ning, Shijie Wang, Hengyun Li, Dawei Yin, Tat‐Seng Chua, Qing Li (2024). A Survey on RAG Meeting LLMs: Towards Retrieval-Augmented Large Language Models. https://doi.org/10.1145/3637528.3671470
- [P012] Lameck Mbangula Amugongo, Pietro Mascheroni, Steven E. Brooks, Stefan Doering, Jan Seidel (2025). Retrieval augmented generation for large language models in healthcare: A systematic review. PLOS Digital Health. https://doi.org/10.1371/journal.pdig.0000877
- [P013] Albert Gatt, Emiel Krahmer (2018). Survey of the State of the Art in Natural Language Generation: Core tasks, applications and evaluation. Journal of Artificial Intelligence Research. https://doi.org/10.1613/jair.5477
- [P014] Peng Xia, Kangyu Zhu, Haoran Li, Hongtu Zhu, Yun Li, Gang Li, Linjun Zhang, Huaxiu Yao (2024). RULE: Reliable Multimodal RAG for Factuality in Medical Vision Language Models. https://doi.org/10.18653/v1/2024.emnlp-main.62
- [P015] Shenglai Zeng, Jiankun Zhang, Pengfei He, Yiding Liu, Yue Xing, Xu Han, Jie Ren, Chang Yi, Shuaiqiang Wang, Dawei Yin, Jiliang Tang (2024). The Good and The Bad: Exploring Privacy Issues in Retrieval-Augmented Generation (RAG). https://doi.org/10.18653/v1/2024.findings-acl.267
- [P016] Guangzhi Xiong, Qiao Jin, Zhiyong Lu, Aidong Zhang (2024). Benchmarking Retrieval-Augmented Generation for Medicine. https://doi.org/10.18653/v1/2024.findings-acl.372
- [P017] Iryna Hartsock, Ghulam Rasool (2024). Vision-language models for medical report generation and visual question answering: a review. Frontiers in Artificial Intelligence. https://doi.org/10.3389/frai.2024.1430984
- [P018] Fnu Neha, Deepshikha Bhati, Deepak Kumar Shukla (2025). Retrieval-Augmented Generation (RAG) in Healthcare: A Comprehensive Review. AI. https://doi.org/10.3390/ai6090226
- [P019] Andrew Brown, Muhammad Roman, Barry Devereux (2025). A Systematic Literature Review of Retrieval-Augmented Generation: Techniques, Metrics, and Challenges. Big Data and Cognitive Computing. https://doi.org/10.3390/bdcc9120320
- [P020] Khalid Nassiri, Moulay A. Akhloufi (2024). Recent Advances in Large Language Models for Healthcare. BioMedInformatics. https://doi.org/10.3390/biomedinformatics4020062
- [P021] Arunabh Bora, Heriberto Cuayáhuitl (2024). Systematic Analysis of Retrieval-Augmented Generation-Based LLMs for Medical Chatbot Applications. Machine Learning and Knowledge Extraction. https://doi.org/10.3390/make6040116
- [P022] Jing Miao, Charat Thongprayoon, Supawadee Suppadungsuk, Oscar A. Garcia Valencia, Wisit Cheungpasitporn (2024). Integrating Retrieval-Augmented Generation with Large Language Models in Nephrology: Advancing Practical Applications. Medicina. https://doi.org/10.3390/medicina60030445
- [P023] Di Jin, Eileen Pan, Nassim Oufattole, Wei‐Hung Weng, Hanyi Fang, Peter Szolovits (2020). PRAG: Paninian Retrieval-Augmented Generation for Safety-Critical Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2009.13081
- [P024] Humza Naveed, Asad Ullah Khan, Shi Qiu, Muhammad Saqib, Saeed Anwar, Muhammad Usman, Akhtar, Naveed, Nick Barnes, Ajmal Mian (2023). A Comprehensive Overview of Large Language Models. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2307.06435
- [P025] Lei Huang, Weijiang Yu, Weitao Ma, Wei‐Hong Zhong, Zhangyin Feng, Haotian Wang, Qianglong Chen, Weihua Peng, Xiaocheng Feng, Bing Qin, Ting Liu (2023). A Survey on Hallucination in Large Language Models: Principles, Taxonomy, Challenges, and Open Questions. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2311.05232
- [P026] Yunfan Gao, Yun Xiong, Xinyu Gao, Kangxiang Jia, Jinliu Pan, Yuxi Bi, Yi Dai, Jiawei Sun, Wang, Meng, Wang, Haofen (2023). Retrieval-Augmented Generation for Large Language Models: A Survey. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2312.10997
- [P027] Jiwoong Sohn, Yein Park, Chanwoong Yoon, Sihyeon Park, Hyeon Seok Hwang, Mujeen Sung, Hyunjae Kim, Jaewoo Kang (2024). Rationale-Guided Retrieval Augmented Generation for Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2411.00300
- [P028] Haoyu Han, Yu Wang, Harry Shomer, Kai Guo, Jiayuan Ding, Lei, Yongjia, Mahantesh Halappanavar, Ryan A. Rossi, Subhabrata Mukherjee, Xianfeng Tang, Qi He, Zhigang Hua, Bo Long, Tong Zhao, Neil Shah, Amin Javari, Yinglong Xia, Jiliang Tang (2024). Retrieval-Augmented Generation with Graphs (GraphRAG). arXiv (Cornell University). https://doi.org/10.48550/arxiv.2501.00309
