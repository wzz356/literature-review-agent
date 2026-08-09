# Literature review: retrieval-augmented generation for medical question answering

## Introduction

This review synthesises 19 retained studies on **retrieval-augmented generation for medical question answering**. Rather than reproducing paper-by-paper summaries, it organises the corpus around recurring research mechanisms, compares the available findings and methods, and keeps evidence limitations visible throughout.

## Retrieval: research mechanisms and evidence

This theme comprises 13 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'retrieval'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P018, P012, P003, P016, P008, P004, P007, P005, P019, P011, P017, P015, P014]

Taken together, the studies point to related rather than identical observations: INTRODUCTION L ARGE language models (LLMs) have achieved remark- able success, though they still face significant limitations, especially in domain-specific or knowledge-intensive tasks [1], notably producing “hallucinations” [2] when handling queries beyond their training data or requiring current information. [P018]; To test the capability of RAG sys- tems to find related documents and answer the question accordingly, we build PubMedQA* by re- moving given contexts in the 500 expert-annotated test samples of PubMedQA following (Lála et al., 2023). [P012]; Utilizing OpenAI's GPT-4 Turbo model, we developed a customized LLM framework that incorporates retrieval augmented generation (RAG) and prompt engineering. [P003]

The methodological record also warrants comparison: 10 introduces an innovative method for integrating knowledge into white-box models via directive fine-tuning [75]. [P018]; LLM Method MIRAGE Benchmark Dataset Avg. [P012]; Utilizing OpenAI's GPT-4 Turbo model, we developed a customized LLM framework that incorporates retrieval augmented generation (RAG) and prompt engineering. [P003] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P003, P016, P008, P004, P007, P005, P017, P015, P014]

## Review: research mechanisms and evidence

This theme comprises 2 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'review'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P013, P010]

Taken together, the studies point to related rather than identical observations: Also, since traditional evaluation metrics often fall short of capturing the nuances of clinical language, there is a need to develop specialized metrics tailored to medical RG and VQA. [P013]; Gemini 1.5: Unlocking multimodal understanding across millions of tokens of context The roles are defined as below: • Core Contributor: Individual that had significant impact throughout the project. [P010]

The methodological record also warrants comparison: 3.5.2 Visual question answering VQA is another important visual-language understanding task, where the model needs to comprehend images or videos and the posed question to provide a relevant and accurate response (Antol… [P013]; When increasing from 1M tokens to 10M tokens, the model retains 99.2% recall. [P010] These differences caution against treating apparently similar findings as directly interchangeable.

## Clinical: research mechanisms and evidence

This theme comprises 3 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'clinical'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P001, P002, P006]

Taken together, the studies point to related rather than identical observations: We propose a human evaluation framework for model answers along multiple axes including factuality, comprehension, reasoning, possible harm and bias. [P001]; While specialist answers were still preferred overall, both specialists and generalists rated Med-PaLM 2 to be as safe as physician answers, demonstrating its growing potential in real-world medical applications. [P002]; CONCLUSIONS: Our results show the potential for LLMs with access to domain-specific corpora to be effective in clinical decision-making. [P006]

The methodological record also warrants comparison: We propose a human evaluation framework for model answers along multiple axes including factuality, comprehension, reasoning, possible harm and bias. [P001] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P001, P002, P006]

## Healthcare: research mechanisms and evidence

This theme comprises 1 studies concerned with studies whose extracted questions, methods, or findings repeatedly foreground 'healthcare'. The shared focus makes comparison possible, but the evidence remains tied to each study's stated setting and materials. [P009]

Taken together, the studies point to related rather than identical observations: Retrieval-augmented generation (RAG) is a well-suited technique for retrieving privacy-sensitive Electronic Health Records (EHR).It can serve as a key module of the healthcare copilot, helping reduce misdiagnosis for healthcare practitioners and patients.However, the diagnostic accuracy and specificity of existing heuristic-bas… [P009]

The methodological record also warrants comparison: Retrieval-augmented generation (RAG) is a well-suited technique for retrieving privacy-sensitive Electronic Health Records (EHR).It can serve as a key module of the healthcare copilot, helping reduce misdiagnosis for he… [P009] These differences caution against treating apparently similar findings as directly interchangeable.

Evidence qualification: Some records have abstract-only or incomplete evidence fields, which limits confident cross-study comparison. [P009]

## Conclusion and research agenda

Across the themes, the corpus documents several routes into the topic but provides uneven depth of evidence, methodological detail, and full-text availability. The most defensible agenda is therefore to strengthen thin themes and compare mechanisms across compatible designs, rather than infer a single general effect from heterogeneous studies.

## References

- [P001] Karan Singhal, Shekoofeh Azizi, Tao Tu, S. Sara Mahdavi, Jason Lee, Hyung Won Chung, Nathan Scales, Ajay Kumar Tanwani, Heather Cole-Lewis, Stephen Pfohl, Perry W. Payne, Martin Seneviratne, Paul Gamble, Christopher Kelly, Abubakr Babiker, Nathanael Schärli, Aakanksha Chowdhery, P. Mansfield, Dina Demner‐Fushman, Blaise Agüera y Arcas, Dale R. Webster, Greg S. Corrado, Yossi Matias, Katherine Chou, Juraj Gottweis, Nenad Tomašev, Yun Liu, Alvin Rajkomar, Joëlle Barral, Christopher Semturs, Alan Karthikesalingam, Vivek Natarajan (2023). Large language models encode clinical knowledge. Nature. https://doi.org/10.1038/s41586-023-06291-2
- [P002] K. K. Singhal, Tao Tu, Juraj Gottweis, Rory Sayres, Ellery Wulczyn, Mohamed Amin, Le Hou, Kevin Clark, Stephen Pfohl, Heather Cole-Lewis, Darlene Neal, Qazi Mamunur Rashid, Mike Schaekermann, Amy Wang, Dev Dash, Jonathan H. Chen, Nigam H. Shah, Sami Lachgar, P. Mansfield, Sushant Prakash, Bradley Green, Ewa Dominowska, Blaise Agüera y Arcas, Nenad Tomašev, Yun Liu, Renee Wong, Christopher Semturs, S. Sara Mahdavi, Joëlle Barral, Dale R. Webster, Greg S. Corrado, Yossi Matias, Shekoofeh Azizi, Alan Karthikesalingam, Vivek Natarajan (2025). Toward expert-level medical question answering with large language models. Nature Medicine. https://doi.org/10.1038/s41591-024-03423-7
- [P003] Simone Kresevic, Mauro Giuffrè, Miloš Ajčević, Agostino Accardo, Lory Saveria Crocè, Dennis Shung (2024). Optimization of hepatological clinical guidelines interpretation by large language models: a retrieval augmented generation-based framework. npj Digital Medicine. https://doi.org/10.1038/s41746-024-01091-y
- [P004] Yu He Ke, Liyuan Jin, Kabilan Elangovan, Hairil Rizal Abdullah, Nan Liu, Alex Tiong Heng Sia, Chai Rick Soh, Joshua Yi Min Tung, Jasmine Chiat Ling Ong, Chang‐Fu Kuo, Shaochun Wu, Vesela Kovacheva, Daniel Shu Wei Ting (2025). Retrieval augmented generation for 10 large language models and its generalizability in assessing medical fitness. npj Digital Medicine. https://doi.org/10.1038/s41746-025-01519-z
- [P005] Rui Yang, Yilin Ning, Emilia Keppo, Mingxuan Liu, Chuan Hong, Danielle S. Bitterman, Jasmine Chiat Ling Ong, Daniel Shu Wei Ting, Nan Liu (2025). Retrieval-augmented generation for generative artificial intelligence in health care. npj Health Systems. https://doi.org/10.1038/s44401-024-00004-1
- [P006] Cyril Zakka, Rohan Shad, Akash Chaurasia, Alex R. Dalal, Jennifer L. Kim, Michael Moor, Robyn Fong, C. Phillips, Kevin Alexander, Euan A. Ashley, Jack Boyd, Kathleen Boyd, Karen G. Hirsch, Curt Langlotz, Rita Lee, Joanna Melia, Joanna Nelson, Karim Sallam, Stacey Tullis, Melissa A. Vogelsong, John P. Cunningham, William Hiesinger (2024). Almanac — Retrieval-Augmented Language Models for Clinical Medicine. NEJM AI. https://doi.org/10.1056/aioa2300068
- [P007] Minbyul Jeong, Jiwoong Sohn, Mujeen Sung, Jaewoo Kang (2024). Improving medical reasoning through retrieval and self-reflection with retrieval-augmented large language models. Bioinformatics. https://doi.org/10.1093/bioinformatics/btae238
- [P008] Siru Liu, Allison B. McCoy, Adam Wright (2025). Improving large language model applications in biomedicine with retrieval-augmented generation: a systematic review, meta-analysis, and clinical development guidelines. Journal of the American Medical Informatics Association. https://doi.org/10.1093/jamia/ocaf008
- [P009] Xuejiao Zhao, Siyan Liu, Su-Yin Yang, Chunyan Miao (2025). MedRAG: Enhancing Retrieval-augmented Generation with Knowledge Graph-Elicited Reasoning for Healthcare Copilot. https://doi.org/10.1145/3696410.3714782
- [P010] Lameck Mbangula Amugongo, Pietro Mascheroni, Steven E. Brooks, Stefan Doering, Jan Seidel (2025). Retrieval augmented generation for large language models in healthcare: A systematic review. PLOS Digital Health. https://doi.org/10.1371/journal.pdig.0000877
- [P011] Shenglai Zeng, Jiankun Zhang, Pengfei He, Yiding Liu, Yue Xing, Xu Han, Jie Ren, Chang Yi, Shuaiqiang Wang, Dawei Yin, Jiliang Tang (2024). The Good and The Bad: Exploring Privacy Issues in Retrieval-Augmented Generation (RAG). https://doi.org/10.18653/v1/2024.findings-acl.267
- [P012] Guangzhi Xiong, Qiao Jin, Zhiyong Lu, Aidong Zhang (2024). Benchmarking Retrieval-Augmented Generation for Medicine. https://doi.org/10.18653/v1/2024.findings-acl.372
- [P013] Iryna Hartsock, Ghulam Rasool (2024). Vision-language models for medical report generation and visual question answering: a review. Frontiers in Artificial Intelligence. https://doi.org/10.3389/frai.2024.1430984
- [P014] Fnu Neha, Deepshikha Bhati, Deepak Kumar Shukla (2025). Retrieval-Augmented Generation (RAG) in Healthcare: A Comprehensive Review. AI. https://doi.org/10.3390/ai6090226
- [P015] Arunabh Bora, Heriberto Cuayáhuitl (2024). Systematic Analysis of Retrieval-Augmented Generation-Based LLMs for Medical Chatbot Applications. Machine Learning and Knowledge Extraction. https://doi.org/10.3390/make6040116
- [P016] Jing Miao, Charat Thongprayoon, Supawadee Suppadungsuk, Oscar A. Garcia Valencia, Wisit Cheungpasitporn (2024). Integrating Retrieval-Augmented Generation with Large Language Models in Nephrology: Advancing Practical Applications. Medicina. https://doi.org/10.3390/medicina60030445
- [P017] Di Jin, Eileen Pan, Nassim Oufattole, Wei‐Hung Weng, Hanyi Fang, Peter Szolovits (2020). PRAG: Paninian Retrieval-Augmented Generation for Safety-Critical Medical Question Answering. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2009.13081
- [P018] Yunfan Gao, Yun Xiong, Xinyu Gao, Kangxiang Jia, Jinliu Pan, Yuxi Bi, Yi Dai, Jiawei Sun, Wang, Meng, Wang, Haofen (2023). Retrieval-Augmented Generation for Large Language Models: A Survey. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2312.10997
- [P019] Penghao Zhao, Hailin Zhang, Qinhan Yu, Zhengren Wang, Yunteng Geng, Fangcheng Fu, L. Yang, Wentao Zhang, Jiang, Jie, Cui, Bin (2024). Retrieval-Augmented Generation for AI-Generated Content: A Survey. arXiv (Cornell University). https://doi.org/10.48550/arxiv.2402.19473
