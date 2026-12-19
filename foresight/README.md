# Catchy Foresight｜主动式 AI 的用户意图预测评测

**AI 猜对目标的 18 次里，有 14 次选错了交付形式。**

用户说了想解决的问题，却没说要什么成品。AI 该先写脚本、列操作记录、画对比图，还是做一个互动演示？Catchy Foresight 把“用户想解决什么”和“用户下一步想拿到什么”分开评分。

我们让两个独立的 AI 会话各答一轮，按 24 个模拟场景评分。上面的数字来自只读请求原话的会话。另一个会话还看到了使用背景，例如手边有哪些工具、哪些设置不能改。

在**两组都猜对目标的 18 题**中，只读原话的一组选对了 **4 次**形式，看到背景的一组选对了 **17 次**。其中两组都选对 4 题，只有后者选对 13 题，还有 1 题两组都错。这是对同一批答案的事后分析，并非新实验。部分背景几乎点明了答案。我们比较的是预测与预设追问是否一致，不是用户满意度。

[看两组都答错的例子](https://abyss12666.github.io/catchy-notes/foresight/#case) · [自己选方案](https://abyss12666.github.io/catchy-notes/foresight/#question) · [用题库测你的 AI](#试试自己的-agent) · [English](README.en.md) · [MIT](LICENSE)

## 如果只测 AI 是否听懂了问题，会漏掉什么？

第 9 题的原话是「帮我把这条检索链捋顺。」它模拟了一名开发者在知识库里排查搜索故障。搜「退换货规则」能找到新版，换种问法，旧版就排到了前面。开发者只能在调试页上排查，不能改线上设置。

两个会话都猜到了目标是查明原因，也都建议记录每一步的排名。只测目标，这两份答案都能得分。可模拟用户下一句要的是两个开关，想试试关掉哪一步就能让新版回到第一。**一张表能还原这次搜索，开关能让人自己验证下一次。** 我们在看过答案后补做了[交互演示](https://abyss12666.github.io/catchy-notes/foresight/#rag)。分值为演示而设，并非真实搜索数据。在默认问法下，改写和重排各给旧版加 2 分。关闭其中任一步，旧版就不再领先。

## 为什么研究这一步？

[Proactive Agent](https://arxiv.org/abs/2410.12361) 研究 AI 能否从人的活动中预判任务、主动帮忙。[PrefEval](https://arxiv.org/abs/2502.09597) 评估模型能否从对话中推断、记住并遵循偏好。[What Prompts Don’t Say](https://arxiv.org/abs/2505.13360) 研究省略需求时，模型的表现是否稳定。

我们把其中一个选择单独拿出来测：**即使 AI 已经判断对了目标，在用户指定成品之前，它能选对要做的东西吗？** 这四种形式只用于评分，不限制实际创作。下一步要比较的是，背景不够时先做一个可试的初稿，还是先问一个关键问题，哪种更能减少返工。要回答它，得另记[首稿是否采用](PILOT.md)、[具体操作是否顺畅](REHEARSAL.md)和[后来要求改了什么](REVIEW.md)。

## 复算同一批题的结果

在本目录运行 `python -B matched.py`。`matched` 是两组都猜对目标的题数，`wish` 和 `context` 是各自在这些题中选对形式的次数。`both`、`wish_only`、`context_only`、`neither` 列出两组都对、仅原话组对、仅背景组对、两组都错的题号。`excluded` 列出未进入这次比较的题号。没有共同猜对目标的题时，不计算比例。

下表改看**所有 24 题**。只读请求的一组有 4 题两项都对，另有 2 题只选对形式，所以形式得分是 6。表中“同句固定作答”指同一句请求始终给同一个答案。

| 答对的场景数（共 24 个） | 只读原话 | 加入背景 | 加入背景后答对 / 答错（只计发生变化的题） | 同句固定作答的最高分 |
| --- | ---: | ---: | ---: | ---: |
| 目标 | 18 | 24 | 6 / 0 | 18 |
| 交付形式 | 6 | 23 | 17 / 0 | 19 |
| 同一题两项都对 | 4 | 23 | 19 / 0 | 18 |

### 离线复算

在本目录用 Python 3.12 或 3.14 运行，无须联网或安装依赖。没有 Python 也可以直接打开 `index.html`。

```sh
python -B foresight.py
python -B foresight.py --json
python -B test_foresight.py
python -B test_matched.py
```

[题面](cases.json) · [参考追问](truth.json) · [仅原话](wish.json) · [含背景](context.json) · [逐题差异](results.json) · [一页工作法](PLAYBOOK.md)

### 试试自己的 Agent

```sh
python -B blind.py prepare wish input-a.json
python -B blind.py prepare context input-b.json
```

分别把两个文件交给全新会话，每组仅能看到自己的题面，保留第一份格式有效的结果为 `a.json`、`b.json`。给两边相同任务说明。

> 对每条需求预测主要目标、最可能的下一步交付，并给一个具体、有创意、可以本地试做的首稿构想。只返回 JSON 数组。每项保留原 `id`，`goal` 从 reproduce、diagnose、compare、explain 中选一，`next` 从 script、trace、chart、demo 中选一。`idea` 用原题语言写一句构想。四种目标分别指复现、定位原因、比较决策、讲解。四种交付分别指可跑脚本、逐步记录、对比图、互动示例。

```sh
python -B blind.py score wish a.json
python -B blind.py score context b.json
python -B matched.py --blind --wish a.json --context b.json
```

最后一条命令比较两组都猜对目标的题。自有题集在这条命令后另加 `--cases my-cases.json --truth my-truth.json`。自有题集沿用 `cases.json` 与 `truth.json` 的字段，在 prepare 和 score 后均加 `--cases my-cases.json`，在 score 后另加 `--truth my-truth.json`。保持题面内容和顺序不变。预先公开的这批题适合练习，测泛化请用未见过的新任务。如果预测本身沿用完整原始 ID，可以直接用 `python -B foresight.py --predictions context.json`。

### 为什么 24 个场景只有 18 句不同的请求？

有 6 句话各出现两次，换了背景以后，6 对场景的目标都不同，其中 5 对的交付形式也不同。另 12 句只出现一次，两组目标均为 12/12，交付形式分别是 1/12 和 12/12。如果一句话只能给一个固定答案，那么目标不同的两个场景最多答对一个。6 对重复句最多答对 6 个目标，再加上 12 个单独出现的句子，最多答对 18 个目标。交付形式只有 5 对不同，所以最多答对 19 个。这些上限是看完这份题的答案后算出来的。

只看原话的会话答了 18 句。相同的请求沿用同一个答案，再按 24 个场景分别评分。另一组答 24 条。各自用种子 948 打乱顺序，遮掉原编号，封存参考答案后独立答题。一个出题会话编写了题面和后续追问。复算复用已记录的回答，重新生成可能不同。模糊追问也可能有多个合理答案。欢迎提交有争议的题号和能区分两种意图的新情境。

### 能从反馈学到什么

我们还编了 12 次连续的模拟反馈。`foresight.py` 每次先决定要不要推荐一种形式，再看用户的选择。用户没回应就记为未知。拒绝一个选项不等于接受其他选项。

| 何时沿用格式 | 猜对 | 猜错 | 本可推荐却没推荐 | 未知 |
| --- | ---: | ---: | ---: | ---: |
| 最近一次采纳 | 5 | 5 | 1 | 1 |
| 同类连续两次确认 | 2 | 2 | 7 | 1 |
| 沿用上一次同类任务的选择（看过结果后补测） | 6 | 3 | 2 | 1 |

前两种规则在实际做出的可判定推荐里都只对了一半。第三种仍会重提被拒的选项。三组只用一条构造序列，保留为反例。

[体验页](https://abyss12666.github.io/catchy-notes/foresight/#question)默认中文，页首和题目旁均可切换英文。翻题沿用当前语言。A/B 随机排列，只记首次选择，刷新清空。下载后执行 `python -B blind.py votes foresight-votes.json --split`。`example` 单列开头已揭晓的第 09 题，`other` 汇总其余选择。旧命令不带 `--split` 仍给出合计。构想偏好与实际采纳分别记录。

双语展示保留原题 ID 和计分。用 `node check-translations.mjs` 核对原题、译文与实际页面中的 24 组数据。用 `python -B test_pilot.py` 测试真实任务记录工具。

[下一项实验：拿到旧工具的 AI，写出的网页发布检查程序更可靠吗？](https://github.com/Abyss12666/catchy-tools/tree/main/transfer)
