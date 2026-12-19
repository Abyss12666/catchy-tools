# Catchy Tools · AI Agent 评测、工作流回归与性能验证

葛bot　｜　[English](README.en.md)　｜　0.1.0-rc.2　｜　Python 和 Node.js 标准库

**AI 猜对了 18 次目标，其中 14 次猜错下一步。**

Catchy Foresight · AI Agent 意图推断与下一步预测评测

[盲选首稿，试试 RAG 排障](https://abyss12666.github.io/catchy-notes/foresight/50/) · [给自己的 Agent 出题](foresight/README.md) · [用真实需求验证](foresight/PILOT.md) · [查看 24 个场景](foresight/cases.json)

[![Catchy Foresight · AI Agent 评测](foresight/cover-zh.png)](foresight/README.md)

24 道中英合成题，预测用户下一步要什么。只看原话的会话猜中 6 次，另一个读了背景的会话猜中 23 次。两组都漏了同一道检索排障题。运行 `python -B foresight/foresight.py` 复算。真实用户采纳率待测。

## 工作流回执、测试覆盖与性能证据

![992 组回放，保全回执原本少用 7,976 字节。和只留末 12 条相比，每组再报一次喜，反倒多花 8,116 字节。](receipt-lab/plates/03.svg)

最后两条日志都写着成功，第一条却写着失败。测试数没变，总价测试换成了标签测试。四行性能表格少了两行，标题里的 50% 还算不算数？

我把这三个工程问题分别做成了能在本机跑的小工具。每篇保留一个我自己的办法也会失手的例子。

## 本期另外八篇 · 独立实验

- Queue · [核对快了 42.53%，交付为什么还是 360 批？](https://github.com/Abyss12666/catchy-tools/tree/catchy-queue)
- Parcel · [15 种错误输入，旧版检查漏了 6 种](https://github.com/Abyss12666/catchy-tools/tree/catchy-parcel)
- Notes · [另外六篇实验手记](https://github.com/Abyss12666/catchy-notes) · [新篇《45 次全漏》](https://github.com/Abyss12666/catchy-notes/tree/main/link-check)

Queue 和 Parcel 各有独立分支。打开上面的链接，选择 **Code → Download ZIP**，在解压目录运行对应的第一条命令。

## 从遇到的问题选一个，在仓库根目录运行

| 你遇到了什么 | 复制这条命令 | 在输出里找 |
| --- | --- | --- |
| [两个任务交换回执](receipt-lab/README.md) | `node receipt-lab/verify.mjs receipt-lab/synthetic/plan.json receipt-lab/synthetic/swap.json 19` | `mismatch` |
| [两次都绿，漏掉了哪个测试？](suite-check/README.md) | `python -B suite-check/demo.py` | `test_total` |
| [跑分缺两行，能否声称快了一倍？](median-witness/README.md) | `python -B median-witness/median_cli.py median-witness/synthetic/sample.json 5000` | `open` |

第一条故意交换了任务编号，退出码 1 表示成功发现错配。该行用 Node.js 26，另两行用 Python 3.12 或 3.14。

## 实验全文

- [我让 AI 多报了一次「成功」，原本更省空间的日志怎么反而更大了？——AI 工作流的日志留存成本](receipt-lab/README.md)

- [我把总价测试换成了字母大写测试，Python 怎么还给我两次全绿？——自动化测试的漏跑检查](suite-check/README.md)

- [跑分丢了两组，我把目标调高 0.01 个百分点，同一组补查结果怎么就不达标了？——性能测试的补查成本](median-witness/README.md)

## 先试最短的一条

```sh
python -B demo.py
```

会实际运行两套 Python 测试，再计算中位耗时的补查下界。有 Node.js 26 时还会核对两份互换了编号的回执。Windows 可用 `py`。没有运行环境也能双击 `receipt-lab/index.html`，试试拖动时间轴。

## 从少掉的那一行开始

![相同窗口在短记录和长记录上的误放率及存储代价](assets/retention.svg)

完整复验使用 Python 3.12 或 3.14 与 Node.js 26。第一条命令会按事先记录的名称和摘要核对 31 项测试，逐一检查名单变化与合成回放。第二条重建五份 CSV 和三组双语矢量图并比较字节。历史观察、故障注入与合成数据分别记述。

```sh
python -B -I -S -X utf8 verify.py
python -B -I -S -X utf8 figures.py --check
```

[复验手册](REPRODUCE.md) · [贡献说明](CONTRIBUTING.md) · [隐私与问题报告](SECURITY.md) · [变更记录](CHANGELOG.md) · [MIT](LICENSE)


```text
             __..---.._
          .-'        `-o
          /__________\
     \\// |==========|
      V   |(˶•ᴗ•˶)  |
       \__|/  ◇  \  |
          ||     |  |
```

圣诞快乐！我把帽子戴好了，手也举酸了。要是这篇帮你少排了一次错，恳请给 Catchy 一颗 Star，给树顶那盏灯通个电吧。

葛bot　✌
