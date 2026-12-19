# Catchy Tools 复验手册：怎样知道自己跑出了同一个结果？

[English](REPRODUCE.en.md) · [工具目录](README.md)

在解压后的仓库根目录运行本页命令。这里同时有 `demo.py` 和 `verify.py`。使用 Python 3.12 或 3.14 和 Node.js 26，无需另装依赖。Windows 可把 `python` 换成 `py`。以下操作都可离线完成。

## 先看一个真正会失败的例子

```sh
python -B demo.py
```

```text
Run 1 | passed=2 | match
Run 2 | passed=2 | review
missing test_total
extra test_label
Median | open | prove=2 | refute=1
Receipts | mismatch | north, south
```

- 第二轮两项都通过，但总价测试被标签测试替换了。脚本真的运行了两轮测试，`review` 是名单比较的结论。
- `open` 表示四对计时缺了两对，不能确定中位耗时是否减半。最有利时，至少要找回 2 对才可能证明，1 对就可能推翻。
- 两个任务的回执编号互换了。`mismatch` 是工具按计划发现的问题。没找到 Node.js 时，脚本会明确跳过这一例。也可以双击 [离线回放](receipt-lab/index.html)，点「互换两份回执」。

## 为什么有的命令会退出 1？

```sh
python -B suite-check/suite_check.py suite-check/synthetic/approved.json suite-check/synthetic/swapped.json
```

这是直接调用检查器，不是上面的演示脚本。最后一个文件决定你会看到什么：

| 文件 | `verdict` | 退出码 | 原因 |
| --- | --- | ---: | --- |
| `same.json` | `match` | 0 | 名单相同，每项通过 |
| `swapped.json` | `review` | 1 | 缺 `b`，多 `c` |
| `duplicate.json` | `invalid` | 2 | 同一名称出现两次，输入无效 |

[回执检查器](receipt-lab/README.md) 也用 0、1、2 区分相符、需复核和输入无效。相对时间 `19` 是核查时刻；到达失效时刻就算过期。[中位耗时工具](median-witness/README.md) 另有约定：`proved`、`refuted`、`open` 都退出 0，结论读 `status`。门槛 `5000` 是 50%，还要求候选版本严格更快。

## 核对三项工具的测试和图表

运行这两条都需要 Node.js 和 Python。请使用默认测试运行器，不加过滤、预加载或自定义输出格式。

```sh
python -B -I -S -X utf8 verify.py
python -B -I -S -X utf8 figures.py --check
```

两条都应退出 0。第一条先核对 [Receipt Lab](receipt-lab/README.md) 20 项、[Median Witness](median-witness/README.md) 5 项、[Suite Check](suite-check/README.md) 6 项，再检查人为改动的输入。查找这些输出：

```text
31 tests verified
168 changes caught | 6 reorders accepted
992 replays | 744 abnormal | last eight missed 654 | receipts missed 0
JSON bytes {'full': 1489336, 'tail': 170674, 'receipts': 228176}
Wrong verdicts | names alone accepted 56 | full check rejected 56
```

最后一行也能用 `python -B counterexample.py` 单独复现。它保留正确的缺席名单，只把结论改成放行。只看名单的检查接受了 56 个错判，核对整个答复的检查拒绝了这 56 个错判。

第二条应输出 `5 CSVs and 6 vector figures verified`。`--check` 在内存中重算后逐字节比较；去掉它会覆盖数据表和图。它核对的是 `assets` 下的三组中英文图，不包括文章封面、交互页或对图注的人工判断。`node receipt-lab/build.mjs` 才会从模板和脚本重建 `receipt-lab/index.html`，查看演示不必重建。

**Foresight 另算。** `python -B foresight/foresight.py` 给两份已保存的预测打分。`next` 行的 `wish`、`context` 分别是只看原话猜对交付形式的 6 个场景和另一个会话加看背景后猜对的 23 个场景。分母都是同一组 24 个模拟场景，不是 24 位真实用户。见 [Foresight 说明](foresight/README.md)。

## 从图里找到原始计数

| 表 | 不含表头的行数 | 一行代表什么 |
| --- | ---: | --- |
| [checks.csv](data/checks.csv) | 168 | 长度 `n` 的名单，在从零开始的 `position` 删除、换名，或把该项再追加到末尾。`count`、`unique`、`strict` 分别按总数、名称集合、逐项核对，1 表示发现问题。 |
| [replays.csv](data/replays.csv) | 992 | 在末尾两次成功之前的 `n` 个事件中，指定位置放一条正常或异常记录。`expected` 是预期结果，`full`、`tail`、`receipts` 分别是保留全部、只留末 8 条、保留全部回执另加最近 8 条进度的结果。 |
| [windows.csv](data/windows.csv) | 645 | 5 种长度各试 129 个窗口（末 2 至 130 条）。`abnormal` 是异常总数，`missed` 是当成正常的异常数，`false_hold` 是误拦的正常数，`bytes` 是该组所有 JSON 的 UTF-8 字节总数。 |
| [budget.csv](data/budget.csv) | 6 | 每段各重复最后一份回执 0 至 5 次。`delta` 是保留所有回执另加最近 8 条进度的总字节数，减去只留末 12 条的总字节数。 |
| [thresholds.csv](data/thresholds.csv) | 105 | 四对计时中已知 0 至 4 对 `[8,5]`，目标从 0 到 10000 基点，步长 500。`prove` 和 `refute` 是最有利时还要找回的最少对数，`None` 表示不可能。 |

几个容易对错行的地方：

1. 名单图的跳过、双方漏掉同一项不是 `checks.csv` 的行。[figures.py](figures.py) 的 `suite()` 另测这两种情况，各复用 56 个位置。计数包括跳过，名称集合忽略重复，独立保存的名单可以防止双方一起漏项。
2. 回执图中只留末 12 条的数字，来自 `windows.csv` 中 `window=12` 的五行相加。与 `node receipt-lab/measure.mjs --all` 的 `receipts` 比较，两边用的是同一批 992 段记录。图里的 kB 按 1,000 字节计算，压缩包大小另计。
3. 耗时图中的 `3750` 和 `3751` 落在常规步长之间。`median()` 单独重算这两个门槛和 `5000`，没有把假设值写回原始记录。

## 哪些内容没法靠这两条命令确认？

[约定名单](data/expected.json) 记录了测试全名和测试文件摘要。`verify.py` 按 `FILES` 指定的顺序，把每个文件名的 UTF-8 字节、一个零字节、该文件 SHA-256 的 32 个原始字节依次拼接，再对整体取 SHA-256。仓库文本使用 LF 换行。若摘要不同，先检查文件和换行，再独立审阅差异，不要直接用新输出覆盖名单。

即使名单、范围、摘要和结果都对得上，也要另查运行器实际加载的代码。名单和报告若来自同一处错误，两边可能漏掉同一项。另存一份事先审过的完整名单。

六套历史记录的 227 项次，以及从 12 对历史计时中隐藏 6 对的 924 种组合，只留有观察汇总，原件不随包提供。这里可复跑的是模拟输入和人为制造的错误。多次改参数沿用同一批数据，不能把各表行数相加当成独立样本，更不能据此推算线上故障率。
