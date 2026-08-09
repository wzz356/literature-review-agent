# 实验 1 错误案例

## E1-1：自由生成的伪多样（方案 A）

方案 A 的 5 条查询中，4 条是同一布尔结构的连接词微调
（`AND resilience` / `AND (resilience OR resilient OR disruption)` /
`AND ("risk management" OR resilience)`），平均两两 Jaccard 达 0.575。
检索结果高度重叠，去重后仅 26 篇唯一论文，低于 30 篇门槛。
"生成了 5 条查询"不等于"覆盖了 5 个侧面"——这是分面拆解方案要解决的核心失效模式。

## E1-2：高被引排序稀释前 10 相关率（三方案共有）

按（有摘要、被引数、年份）排序后，三个方案的前 10 名都被高被引通用文献占据
（如 "Artificial Intelligence: Multidisciplinary perspectives..."、
"Digital Twin: Values, Challenges and Enablers"），严格的术语组代理指标
仅判 1/10 相关。这说明：**检索阶段的高召回必须以独立的相关性筛选阶段兜底**，
排序靠前不代表相关——生产系统的 LLM 筛选 + 确定性护栏正是这一分工。
该代理指标对本实验三方案无区分度，如实报告而不作为选择依据。

## E1-3：反馈轮的新增查询质量良好但边际递减

反馈轮针对初检薄弱面补充了同义词扩展
（`digital shadow`、`supply network`、`vulnerability`）与方法定向
（强化学习、仿真建模）查询，新增 7 篇唯一论文；但第 3 条新增查询与 B 集合中的
仿真方法查询已部分重叠，显示无约束反馈会迅速收敛到重复——支持生产系统
"补检至多两轮、无新增即停"的有界设计。
