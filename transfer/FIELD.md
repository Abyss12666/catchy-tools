# 真实需求记录 / Clarify or draft?

只纳入可以回退、验收条件能事先写下的开放需求。先登记任务类别、正确性检查、时间窗、预算和允许的交互。需要额外授权或事实不明确且可能造成不可逆影响的任务不参加。先问组只问一个会改变成品的关键问题，收到答复再动手；先做组先交可试用的完整初稿。用户已指定方式的案例仅作观察，不替其随机选择。若两种方式都可行，在同类项目内预排随机顺序，保留未答、超时和偏离记录。不要为凑样本强行提问。

以一次真实请求为单位。首次明确接受且无需修改为 accepted；明确要求修改为 rework，记录到截止时要求的修改轮次。没有明确反馈记 pending。另记正确性检查、交互轮数、等待与制作时间、可核成本和反馈来源；不能用接受代替正确。180 人的[澄清问题研究](https://arxiv.org/abs/2611.01087)中，提问伴随更强的被理解感，也伴随更多原样接受的错误回答。该研究并未比较这里的两个创作流程。

Use only reversible, open-ended requests. Log eligibility, quality criteria, budget and allocation before work begins. In the ask arm, wait for an answer to one material question. In the draft arm, show a usable first version. Separate observational cases from randomized ones; use separate local files per cohort. Report acceptance, independent quality checks, revisions, interaction time, waiting time and verified costs separately. No reply is not acceptance.

`python -B track.py path-to-private-records.json` reads a local JSON array. The program summarizes only recorded decisions and revision rounds. The denominator excludes pending cases; `null` means no evaluable replies. Reviewers verify provenance and correctness separately. Synthetic example / 虚构示例：

```json
[{"id":"one","evidence":"brief-1","arm":"draft"},
 {"id":"two","evidence":"brief-2","arm":"ask","result":"rework","feedback":"reply-2","revisions":1}]
```
