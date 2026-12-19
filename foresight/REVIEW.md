# AI 能在交付前发现用户不喜欢的地方吗？

**这次看截图，没能猜到用户要改什么。** 我们找了设备首页、任务工作台和离线记录整理工具的 4 份旧稿。一个没看过后续反馈的 AI 先按需求逐项检查，再想象自己第一次打开页面，每种方法每稿最多提一个问题。两次判断来自同一个会话，并不独立。

在能把旧稿和下一轮明确要求对应起来的 **3 份** 里，两种检查都没有指出对应的改动。第 4 份只有后面版本的反馈，不能拿来给这一稿打分。下面是概括后的记录，不含原始截图或对话。

| 旧稿 | 按需求检查可见内容 | 模拟第一次使用 | 后续实际要求（每稿取一个重点） |
|---|---|---|---|
| 设备首页 | 看不出状态对应哪台设备 | 品牌名和项目名容易混淆 | 保留上半部，恢复原版下半部的布局和字体 |
| 任务工作台 | 找不到选择文件的入口 | 想直接看到哪个文件有变化 | 不能确定反馈指向这一稿，不计分 |
| 记录整理工具第一稿 | 仅凭截图无法检查离线运行 | 想先看导出结果示例 | 更换整体视觉风格 |
| 记录整理工具第二稿 | 没发现缺项 | 担心按钮会重复粘贴 | 加强主图的远近层次和网格细节 |

**漏掉真实要求，不代表其他建议就是错的。** 用户没提到的建议记为「未证实」，只有反馈明确相反才算「被否定」。这是从历史材料中挑出的例子。选题者知道部分结果，评审只看到了摘要和截图。不能用它推算真实预测准确率。

## 换两份旧稿再试

另一位 AI 评审只看截图和简短任务描述。它在另一版设备首页指出大字标抢走了注意力，和后续要求缩小字标指向同一问题，但它建议的是增加设备操作栏，**改法没有猜对**。在任务工具的引导版里，它说首页像找不同游戏，建议去掉看图练习、直接让人记第一条任务。后续记录确实要求撤下练习，让用户直接记任务。这两份是看过结果后挑的反例，没有两种检查的配对记录，不并入上表。

**下一次怎样做？** 看界面先让评审说出「我在这里能做什么，第一步点哪里」，再与用户的任务比较。遇到纯审美选择，保留同尺寸对照，让用户自己决定。不要把检查者的喜好当成用户意见。

## 在自己的项目里复算

```sh
python -B review.py review-guesses.json review-feedback.json
python -B test_review.py
```

脚本只按人工归类的标签计数，不读截图，不自动理解反馈。先保存每份旧稿的编号 `sample` 和两个判断 `basic`、`walk`；没有具体判断填 `null`。另存对应版本的实际要求 `asked` 和明确否定的意见 `rejected`，两者都没有时不写这份反馈。原文由另一人核对，只有指向同一位置和同一问题才给同一标签。保留版本，别用下一稿的反馈补上一稿。

输出中 `reviewed` 是有对应反馈的稿数，`pending` 是暂时不能判断的稿号。两种方法分开统计：`matched` 命中，`contradicted` 被明确否定，`unconfirmed` 没有证实，`abstained` 没提具体问题。`missed_requests` 按遗漏的实际要求计数，不是按稿数计数。可复算的是这份人工标注的统计，不能由公开文件独立验证私人反馈。

## Can a screenshot review predict what a user will ask to change?

An AI reviewer saw four earlier screenshots across three projects, with short briefs but no later feedback. It checked the stated requirements, then imagined a first visit. Neither pass anticipated the selected revision for any of the three drafts with attributable feedback. The remaining draft lacked a version-specific response. The same reviewer did both passes. These selected historical examples are not a prospective benchmark.

On two additional, deliberately selected drafts, another reviewer spotted an oversized wordmark but suggested adding controls instead of shrinking the type. It also correctly proposed replacing a picture exercise with direct task entry. We kept both examples out of the paired comparison.

The commands above replay manually coded labels only. For each draft ID (`sample`), enter one issue per method (`basic`, `walk`) or `null` to abstain. Record requested changes in `asked` and explicit disagreements in `rejected`. Omit feedback for unreviewed drafts. Silence is not a rejection. `missed_requests` counts requested changes, not drafts. Neither the original private images nor the feedback are distributed.
