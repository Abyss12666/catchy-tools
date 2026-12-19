# 先试两次再复用 / Two probes before reusing a rule

本机预先固定方案，不是第三方预注册。目标是预测另一款软件实际会给出什么结果，不评判软件设计的对错。两类任务有各自的旧工具库，跨领域沿用的是选择方法，不混用开关和取整逻辑。接口、版本与来源见 sources.json。每类先收录第一个项目作起点，不计成绩；其余依 cases.py 的顺序逐个加入，两类的末项单列。输入是自定的兼容性检查，不是用户请求数、线上频率或上游测试数量。所有项目使用同类的固定 12 个候选探针和另外 24 个评分输入。包含空格、大小写、无效值和正负半数；按数值比较整数，负零与零视为相同。没有排除失败项；意外异常中断实验。Django 测字段清洗，不测试浏览器勾选过程。Git 用隔离配置。

固定默认规则：只认大小写不敏感的 true/false，否则拒绝；取整向零截断。直接沿用：照搬上个项目。先试两次：默认规则和所有已完成项目作为候选；每次挑能让当前领先候选两两意见不同的对数最多的输入，平手取列表最前；查看目标值后为各候选累计一次命中或未命中；第二次仅在余下输入中挑选。最终按累计命中选整套规则，同分取最新项目，默认最旧。另报按表头两个探针与均匀随机选两个探针的对照；随机成绩穷举 66 对取期望，非实际多给决策器 64 次试错。每轮先写下并锁定选择、两次观测与全部预测，再执行评分输入，最后补齐其余探针供下轮复用和事后对照。隔离靠程序顺序，不是防作弊沙箱。只计算目标项目额外查询次数，不推断时间或模型费。

主判据：两类中分别比直接沿用、固定默认和均匀抽两个的期望少错，且两个末项分别不比直接沿用差，才称值得扩大试验；逐轮必须列出改对、改错。不合并两类来掩盖退步。检查次序敏感性：事后重排每类所有顺序，另报总分胜平负，不等于新增独立测量。没有测试模型训练、意图理解或用户满意度。

Local protocol, not externally preregistered. Run two independent streams in cases.py order. The first interface in each seeds an archive. Only the selection procedure crosses domains. For each new interface, predict 24 fixed outputs (disjoint from 12 probe inputs). Inputs are designed stress tests, not production frequencies. Compare a fixed literal parser / truncation, the last interface, and an archive including the default. Twice choose the first remaining probe maximizing pairwise disagreement among current leaders. Score all candidates on both observations; ties favor the most recent. Lock decisions before measuring test outputs. After scoring, enumerate all 66 probe pairs for the uniform baseline, compare the first pair and check all project permutations. Require fewer errors than the default, last and uniform baselines in each stream and no loss vs last on either final interface. A replay of interface behavior, not an experiment on people or model weights.
