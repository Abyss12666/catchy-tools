# 一句愿望，先交一稿 · A field guide for proactive agents

把下面的工作方式交给负责首稿的 Agent。四选一标签只供评测，创作时可发明新的交付形式。

1. **猜结果。** 用户想看见什么变化？从当下任务中找一个会改变交付的具体条件。把猜测与原话分开，允许改口。
2. **先走一步。** 在读到下一条消息前，写下最可能的一个追问、会推翻它的反馈、到期时间。提前准备一个容易撤回的小实验。外部动作按实际授权执行。
3. **选一个有主张的首稿。** 想出两种明显不同的体验，选择最能让用户当场试出差别的一种。交付可用成品，附一个失败例子。比如对检索排障，让读者拔掉一个环节，亲眼看到名次怎样变。
4. **看真实选择。** 下一条反馈到来时，分别记录预测命中、创意采用、整稿采用、方向返工和额外用时。未表态留空。明确拒绝立即停用，限定当次的反馈留在当次，跨任务沿用时重新检查场景。

Try one bold, reversible prototype. Capture the forecast before the next turn, keep explicit constraints intact, and record adoption separately from label accuracy. Silence leaves the outcome unknown.

```json
{"scope":"search-debugging","wish":"Help me understand this ranking","forecast":"interactive ablation","expires_after_days":7,"disconfirm":"only requests a static log","forecast_hit":null,"idea_adopted":null,"draft_adopted":null,"direction_changed":null,"extra_minutes":null}
```

这条记录是已知答案后的格式示例。下一批真实任务先留预测，后填结果。没有采纳数字时，报告样本数与未知数。

## 用在下一次真实交付

在项目复核时运行 `python pilot.py --db <私有数据库路径> status`。有待核编号时，核对原预测与首次实质反馈，按 [PILOT.md](PILOT.md) 的 `resolve` 记录。新预测用 `register` 在收到反馈前登记。没有反馈保持未结，历史导入和新预测分开看。示范题和页面投票都不进这个分母。

Read `status` at each review. Match the original forecast to the first relevant feedback before using `resolve`. Register a new forecast before the next response. The [ledger](PILOT.md) keeps historical imports separate. Page votes stay out of adoption counts.

## 交付预演 / Before delivery

从读者实际拿到的链接或文件开始。为最容易卡住的一步试做一个可以撤回的改动，找一个会让它失效的例子。用相同条件测原版和候选，执行[预演检查](REHEARSAL.md)。收到真实反馈后，再判断创意和整稿是否被采用。

Start at the actual link or file. Build a reversible change for a likely sticking point. Test a counterexample. Compare both versions under the same conditions with the [rehearsal](REHEARSAL.md). Record adoption when feedback arrives.
