# Catchy Foresight · AI Agent 意图推断与下一步预测评测

[直接盲选两份首稿](https://abyss12666.github.io/catchy-notes/foresight/) · [English](README.en.md) · [给自己的 Agent 出题](#试试自己的-agent) · [MIT](LICENSE)

![AI Agent Evals · 24 道中英合成任务 · Python 离线复验](cover-zh.png)

**同一句「这道门槛，咱们再看一眼」，该交对比图还是交滑块？**

客服主管只有 200 个转人工名额，周会上要决定下周的阈值。另一边，刚接触图像识别的学员正在平板上学着认叶片。前者想看每档能接下多少急件，后者想亲手把门槛推高一点，看哪片叶子从结果里消失。

我们把 24 个场景交给两个独立的 AI 会话。一个只看愿望，一个还看到当时的背景。两边都先猜目标和接下来要的东西，再各提一个可以动手做的构想。题目和后续追问均为合成。

| 每项满分 24 | 只读原话 | 加入背景 | 错转对 / 对转错 | 仅凭原话的事后上限 |
| --- | ---: | ---: | ---: | ---: |
| 目标 | 18 | 24 | 6 / 0 | 18 |
| 下次要的交付形式 | 6 | 23 | 17 / 0 | 19 |
| 同一题两项都对 | 4 | 23 | 19 / 0 | 18 |

**23/24 最容易让人高估这次实验。** 有些背景几乎点明了交付条件，例如只能交批作业。每组只有一次答题，输入数与答题会话也不同。分数衡量四选一标签。用户会不会采用、首稿质量和传播效果仍待真实反馈。

### 唯一的共同错题 · RAG 检索排障

第 09 题中，两组都打算用记录定位旧规则何时挤掉新版。题里的用户还想输入问法、开关查询改写和重排。我们在揭晓后补做了[能动手的版本](https://abyss12666.github.io/catchy-notes/foresight/#rag)。分值为手设示例。用口语预设，两个开关一起开，旧版才会反超。改成「怎么退款？」再看看。

### 离线复算

在本目录用 Python 3.12 或 3.14 运行，无须联网或安装依赖。没有 Python 也可以直接打开 `index.html`。

```sh
python -B foresight.py
python -B foresight.py --json
python -B test_foresight.py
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
```

自有题集沿用 `cases.json` 与 `truth.json` 的字段，在 prepare 和 score 后均加 `--cases my-cases.json`，在 score 后另加 `--truth my-truth.json`。保持题面内容和顺序不变。预先公开的这批题适合练习，测泛化请用未见过的新任务。如果预测本身沿用完整原始 ID，可以直接用 `python -B foresight.py --predictions context.json`。

### 为什么只有 18 种愿望

六句话各出现两次，目标全变，五对连交付形式也变了。另 12 句只出现一次，两组目标均为 12/12，交付形式分别是 1/12 和 12/12。按原话逐字分组，每组取出现最多的答案次数再求和，就得到只能给同一句话同一答案的确定性方法在这份卷子上的事后上限。联合项按答案对计票。

只看原话的会话答 18 条，按原话复制到 24 个场景。另一组答 24 条。各自用种子 948 打乱顺序，遮掉原编号，封存参考答案后独立答题。一个出题会话编写了题面和后续追问。复算复用已记录的回答，重新生成可能不同。模糊追问也可能有多个合理答案。欢迎提交有争议的题号和能区分两种意图的新情境。

### 能从反馈学到什么

`foresight.py` 还会逐步回放 12 个手设观察。每步先预测，再读取反馈。未知单列，明确拒绝只评价被拒绝的选项。

| 何时沿用格式 | 猜对 | 猜错 | 放过可命中的机会 | 未知 |
| --- | ---: | ---: | ---: | ---: |
| 最近一次采纳 | 5 | 5 | 1 | 1 |
| 同类连续两次确认 | 2 | 2 | 7 | 1 |
| 同类最近一次采纳，事后加测 | 6 | 3 | 2 | 1 |

前两种规则在实际做出的可判定推荐里都只对了一半。第三种仍会重提被拒的选项。三组只用一条构造序列，保留为反例。

[体验页](https://abyss12666.github.io/catchy-notes/foresight/#question)可在揭晓前盲选构想。左右随机，仅当前页保留。下载后执行 `python -B blind.py votes foresight-votes.json`，统计选择哪组或都不选。这个数字反映单次构想偏好。完整首稿还需要交付和独立采纳记录。

相关研究 [Proactive Agent](https://arxiv.org/abs/2410.12361) 与 [PrefEval](https://arxiv.org/abs/2502.09597) 分别讨论主动提供帮助和跨对话偏好。这里使用独立编写的题目和评分方法。
