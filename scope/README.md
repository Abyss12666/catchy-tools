# 先试两次再复用

[English](README.en.md) · [实验方案](protocol.md) · [逐项得失](scores.csv) · [全部探针对](pairs.csv)

**[换个项目，旧规则还管用吗？](https://abyss12666.github.io/catchy-notes/scope/)** 我们让程序先试两个例子，再决定要不要沿用上个项目的规则。九轮自拟测试中，四轮少错，五轮没换规则。再用六组开源项目原有的测试检查，真正换了规则的只有两组：Git 改对一项也改错一项，Pillow 少错一项。

本目录包含本机预先固定的实验、原始锁定记录的工作副本和派生表。方案未在第三方登记。`data.json` 内的 `freeze` 记录 8 份冻结文件的 SHA-256；`trace` 记录每轮探针、选择和预测，`records` 保留接口实测值。回放不调用被测接口。

## 样本和主试结果

共 11 个接口、两个独立类别、9 次迁移决策。布尔类别含 INI、Click、Django、Git、Pydantic、Marshmallow（6 个接口、5 轮）；整数取整类别含 Timedelta、SQLite、Pillow、Node、DuckDB（5 个接口、4 轮）。每类首个接口只作起始档案。每次迁移从 12 个固定探针里选两个，按返回值选择规则，再以互不重叠的 24 个固定输入评分。输入是人工构造的兼容性检查，不代表生产流量。

| 类别 | 评分项 | 选中规则错误 | 固定默认错误 | 沿用上一接口错误 | 穷举两探针的随机期望错误 |
|---|---:|---:|---:|---:|---:|
| 布尔 | 120 | 34 | 69 | 48 | 2900 / 66 = 43.94 |
| 整数取整 | 96 | 16 | 36 | 38 | 1616 / 66 = 24.48 |

与上一接口相比，布尔改对 21 项、改错 7 项，取整改对 22 项、改错 0 项。取整只选列表最前两项也错 16 项，不能据此说自适应选点在取整上更优。最后一轮，Marshmallow 仍错 2 项，DuckDB 从错 6 项变为 0 项。

随机对照每轮穷举 12 个探针的全部 66 对；不是单次随机抽样。两类的累计错误都低于三个对照，且最后一轮不劣于沿用上一接口，满足协议预定的扩大试验门槛。结论只适用于此处固定的软件版本、输入和顺序，不能外推为真实流量、其他版本或其他任务的表现。`summary.json` 另列全排列的顺序敏感性；全排列不是新测量。

## 六个上游加试

`external.py` 根据 `provenance.json` 从六个固定上游源码快照抽取可识别的测试断言，并校验快照哈希。来源为 Click 选项、Django 布尔字段、Git 配置、Marshmallow 反序列化、Test262 `Math.round`、Pillow 图像转换测试。它们与主试统一的 24 个评分输入采用不同抽样框，规模相差很大；只能作为分项目补充检查，不能合并成代表性基准。

| 来源 | 抽取数 | 主试输入外新增数 | 沿用上一接口错误 | 选中规则错误 |
|---|---:|---:|---:|---:|
| Click | 31 | 18 | 11 | 11 |
| Django | 7 | 3 | 1 | 1 |
| Git | 8 | 4 | 2 | 2 |
| Marshmallow | 22 | 8 | 0 | 0 |
| Pillow | 6 | 5 | 3 | 2 |
| Node / Test262 | 1997 | 1976 | 893 | 893 |

上游测试的目的、断言密度、用例分布不同；结果只比较每个迁移中锁定的上一接口规则和选中规则在可抽取新用例上的错误数。来源仓库、提交、文件和 SHA-256 见 `provenance.json`。

五个来源的错误数没变，只有 Pillow 少错 1 项。Node 一行来自 TC39 的 Test262 循环展开，不是 Node 自己的 1,976 个独立测试。加试用上游断言作答案，不再选规则，也不重新测量目标接口；快照提交不必对应主试安装版本。

## 本地复验

从本目录运行，保留 LF 换行，开启 Python 断言。第一组不需要第三方包或网络，重算并逐字节核对 `summary.json`、`scores.csv`、`pairs.csv`。

**在仓库根目录复验：** 先执行 `cd scope`，再运行：

```sh
python -B -S test_scope.py -v
python -B -S replay.py
python -B -S verify_package.py
python -B -S figures.py
```

`verify_package.py` 检查交付清单 `integrity.json`、初始清单 `freeze.json` 和主试回放，再从随包提供的 `upstream_cases.json` 与 `upstream.json` 复核去重、剔除重叠输入和六组得分。包内保存提取后的输入和答案，不含上游整份源码。交付清单不是最初的实验锁。

完整实测另建虚拟环境，匹配 [版本清单](sources.json) 中的 Python 3.14.6、SQLite 3.50.4、Git 2.56.1.windows.1 和 Node v26.13.1，确保后两者在 PATH 中。

```sh
python -m pip install -r requirements.txt
python -B verify_live.py
python -B verify_package.py --live
```

`verify_live.py` 在临时目录中独立采集两遍，各自比较 11 × (12 + 24) = 396 个输出。只有 9 × 2 = 18 个探针答案参与选择，9 × 24 = 216 项计分。还可追加历史 `data.json` 路径逐份核对。新增脚本会改变新采集的文件清单和链尾，因此比较 `records` 而不覆盖原锁。

`verify_package.py --live` 用本地运行时复测上游加试的两套预测，无需联网。可选的来源审计：`python -B external.py` 下载上游快照并核对 `upstream.json`。离线时运行 `python -B external.py SNAPSHOTS`，目录内放与 `provenance.json` 匹配的六个 `<接口名>.source` 文件（如 `Node.source`）。

`figures.py` 用同目录的 `template.html` 和数据重新生成四张 SVG 及单页报告。取整的四轮里，固定前两项与按分歧选题用的都是 −2.5 和 −1.5，最多次序不同。只有开关组区分了这两种选题方法。
