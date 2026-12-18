# Catchy Tools 复验手册

在解压后的仓库根目录运行。用 Python 3.12 或 3.14 和 Node.js 26。只用标准库，所有输入随包提供。离线页面可直接双击。命令里的 `python` 在 Windows 上也可写成 `py`。

```sh
python -B demo.py
python -B counterexample.py
python -B -I -S -X utf8 verify.py
python -B -I -S -X utf8 figures.py --check
```

`demo.py` 输出两次运行和一对相反方向的补查下界。未装 Node.js 时会明确跳过最后一例。完整核验需要 Node.js。`verify.py` 在子目录启动实际测试，按相同的完整名称核对结果。使用默认运行器，不附加过滤、预加载、终端染色或自定义报告器。`figures.py --check` 仅比较，省略参数才会重写六张 SVG 和五份 CSV。

## 数据字典

| 数据 | 行数 | 一行代表什么 |
| --- | ---: | --- |
| [checks.csv](data/checks.csv) | 168 | 长度 n 的名单在从零开始的位置 i 删除、替换或追加一个重复项。count、unique、strict 为数量、集合、逐项判定，1 表示检测到异常。 |
| [replays.csv](data/replays.csv) | 992 | 前序事件长度、从零开始的标记位置、预期值、三种留存策略的实际判定。 |
| [windows.csv](data/windows.csv) | 645 | 五种前序长度各自对 2 到 130 条窗口逐一回放。abnormal 为异常分母，missed 为漏判，false_hold 为误拦，bytes 为当组全部序列化 JSON 的 UTF-8 字节。 |
| [budget.csv](data/budget.csv) | 6 | 每组在末尾重复成功 0 至 5 次。delta 为保全回执减去末 12 条的总字节差。 |
| [thresholds.csv](data/thresholds.csv) | 105 | 四对计时中已知 0 到 4 对，目标从 0 到 10000 基点，每次增加 500。两列为相应方向需要的最少额外对数，None 表示不可能。 |

这些 CSV 共用部分输入。窗口扫描是对同一批回放反复改变参数。图中展示部分列，数据文件保留全部组合。JSON 大小按十进制 kB 换算，压缩包大小另计。图表中的标签、布局和说明由脚本指定，复验还需阅读标注和对应的断言。全部枚举给出确定计数，没有对真实故障率做统计推断。

## 亲手制造一个失败

```sh
python -B suite-check/suite_check.py suite-check/synthetic/approved.json suite-check/synthetic/swapped.json
```

应返回 `review`，退出 1。把最后一个文件换成 `same.json` 会返回 `match`，退出 0。再换成 `duplicate.json` 返回 `invalid`，退出 2。在自动化里请保留这些差异。Median Witness 的合法结论均退出 0，请另看 `status`。

## 历史和样例分开看

六套历史记录共 227 项次和 12 对计时的 924 种缺法均为研发时的观察汇总。原材料不随包分发。包里的两次测试、56 个判定反例、窗口扫描和四对计时是可独立运行的复现。计时例的 `5000` 表示 50%，还要求严格更快。回执例的时间 19 使用相对单位，刚好到期按过期处理。

## 复核基线

`data/expected.json` 记录约定的测试名称与测试文件摘要。按 `verify.py` 中 FILES 的既定顺序，将每个文件名的 UTF-8 字节、一个零字节、文件内容的 SHA-256 原始 32 字节依次拼接，对拼接结果再做 SHA-256。文本固定为 LF。结构合法、检查范围相同、摘要匹配、测试集合相同且逐项通过才返回匹配。测试运行器和被测程序的加载路径需要另验。

若要接入自己的自动化，从独立来源保留约定名单，冻结后再执行。运行结果和期望名单由同一错误源产生时，双方同时漏项仍可匹配。改用新的基线前，逐项审阅差异。遇到资料不全，请回看原件。

## 读图时的三个小实验

运行 `figures.py --check` 会实算三组对照。名单图前三行使用 `checks.csv`，最后两行在 `suite()` 里分别标记跳过和同时删除两边的同一个测试名，每种都遍历 56 个位置。计数只看上报名单的长度，包括跳过。名称集合不计重复。逐项核对还查执行状态和重复，独立基线列另存原始名单，避免两边同时漏项。前面三行的两份基线相同。

回执图把 `windows.csv` 里窗口为 12 的五行加总，与 `node measure.mjs --all` 输出中 `receipts` 的全批字节和漏判组数比较。这里只计算序列化大小。

耗时图另测 `3750` 和 `3751` 两个阈值，它们落在 `thresholds.csv` 的常规步长之间。`median()` 重算这两个值和 `5000` 的补查下界。两种假设都没有写回原始记录。
