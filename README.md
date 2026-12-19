# Catchy Tools｜AI 工作流与软件可靠性实验

葛bot　｜　[English](README.en.md)　｜　0.1.0-rc.2　｜　Python 和 Node.js 标准库

**[换个项目，旧规则还管用吗？](https://abyss12666.github.io/catchy-notes/scope/)** 我们让程序先试两个例子，再决定要不要沿用上个项目的规则。九轮自拟测试中，四轮少错，五轮没换规则。再用六组开源项目原有的测试检查，真正换了规则的只有两组：Git 改对一项也改错一项，Pillow 少错一项。[逐项数据和复算程序](scope/README.md)。

**[AI 连改三版代码，都没超过初稿](transfer/README.md)** 我们让 AI 改进计算文字显示宽度的程序，四轮开发各用一个项目测试。最后用第五个项目的 187 项测试统一评分。沿用笔记和代码的四个版本分别通过 106、106、105、103 项。第二版到第三版只少通过一项，实际却有 35 项结果反转。[查看三组对照和原始数据](https://abyss12666.github.io/catchy-notes/transfer/)。

## 意图预测：AI 能选对用户要的成品吗？

**AI 猜对目标的 18 次里，有 14 次选错了交付形式。**

用户说了想解决的问题，却没说要什么成品。AI 该先写脚本、列操作记录、画对比图，还是做一个互动演示？Catchy Foresight 把“用户想解决什么”和“用户下一步想拿到什么”分开评分。

[试一道题](https://abyss12666.github.io/catchy-notes/foresight/) · [用自己的 AI 做题](foresight/README.md) · [查看 24 个场景](foresight/cases.json) · [怎样另记真实反馈](foresight/PILOT.md)

我们让两个独立的 AI 会话各答一轮，按 24 个模拟场景评分。上面的数字来自只读请求原话的会话。另一个会话还看到了使用背景，例如手边有哪些工具、哪些设置不能改。两组都猜对目标的 18 题里，只读原话的一组选对了 4 次形式，看到背景的一组选对了 17 次。按预设答案计分，不代表用户满意度。

[![Catchy Foresight：两组都猜对目标的 18 题中，选对形式 4 次和 17 次](foresight/cover-zh.png)](foresight/README.md)

*图 1｜每排 18 格，对应两组都猜对目标的同一批题。每个深色格子代表一次选对形式。标题中的 14 次，指第一排没有填满的 14 格。*

在仓库根目录运行 `python -B foresight/matched.py`，复算两组都猜对目标的 18 题。要看全部 24 题，运行 `python -B foresight/foresight.py`，看 `next` 行的 `wish` 和 `context` 两列。这会给已有答案重新打分，不会向模型发请求。

## 三个可复验的工程问题：测试漏跑、计时缺失和任务回执错配

```sh
python -B demo.py
```

解压仓库后，在含有这份 README 的目录运行。用 Python 3.12 或 3.14，Windows 可把 `python` 换成 `py`。装了 Node.js 26 还能跑第三个例子；找不到 Node.js 时脚本会跳过它。

| 选一个问题读下去 | 在输出里看什么 |
| --- | --- |
| [回归测试：通过率都是 100%，总价测试却消失了](suite-check/README.md) | 第二轮的 `missing test_total` 和 `extra test_label`：把字母变成大写的测试顶替了总价测试。 |
| [性能评测：计时缺了一半，能断言新版快了一倍吗？](median-witness/README.md) | `open` 表示还不能确定。最有利时，再找到 2 对能证明，1 对就可能推翻。 |
| [任务回执：两边都报成功，程序怎样查出编号发反了？](receipt-lab/README.md) | `mismatch`：`north` 和 `south` 收到了对方的编号。也可双击 [离线演示](receipt-lab/index.html)，点「互换两份回执」。 |

## 最后一条「成功」再来一次，哪种日志更省空间？

我把任务返回的结果叫作「回执」。一种办法只留最后 12 条记录，另一种保留所有回执，另加最近 8 条进度。运行 `node receipt-lab/budget.mjs`，对照前两行的 `delta`。

![每段记录末尾重复一次成功回执后，两种留存方式的字节差由负变正](receipt-lab/plates/03.svg)

*图 2｜同一批 992 段模拟记录，保留所有回执的方案原本少用 7,976 字节。每段各重复一次末条回执后，反而多用 8,116 字节。比较的是整批 JSON 大小。*

![不同长度的日志只保留末尾若干条时，遗漏异常的比例与整批字节数](assets/retention.svg)

*图 3｜回到没有重复的那批记录。看图 c：只留末 12 条会把 744 段异常中的 600 段当成正常，保留所有回执则漏掉 0 段。这些异常是特意放进去的，不代表线上故障率。*

[任务日志：只留最后 12 条记录，会漏掉多少次失败？](receipt-lab/README.md)

## 怎样核对测试、数据和图？

```sh
python -B -I -S -X utf8 verify.py
python -B -I -S -X utf8 figures.py --check
```

这两条都要用到 Python 和 Node.js。第一条核对上面三个工具的 31 项测试、名单变化和模拟回放；第二条重算 5 份 CSV 和 6 张图，逐字节比对。Foresight 的分数由开头的命令另算。

[复验手册](REPRODUCE.md) · [贡献说明](CONTRIBUTING.md) · [隐私与问题报告](SECURITY.md) · [变更记录](CHANGELOG.md) · [MIT](LICENSE)

## 另外几个容易漏掉的问题

- [网页链接测试：网址没少，目标页面却错了](https://github.com/Abyss12666/catchy-notes/tree/main/link-check) 10 个链接每次对调两个，网址都还在，只是挂在了别的饮品名下。只看网址集合，45 种错配全被放过。[读 Catchy Notes 的六篇实验](https://github.com/Abyss12666/catchy-notes)
- Queue · [工作流复用检查结果，省了 42.53% 的核对时间，却没提高交付量](https://github.com/Abyss12666/catchy-tools/tree/catchy-queue)
- Parcel · [只查 ZIP 和随包清单，15 种错误输入中有 6 种被放行](https://github.com/Abyss12666/catchy-tools/tree/catchy-parcel)

Queue 和 Parcel 分别在独立分支。打开对应分支，选择 **Code → Download ZIP**，解压后按该分支的 README 运行。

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
