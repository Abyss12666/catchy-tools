# 体验预演 / Workflow rehearsal

```sh
python rehearsal.py plan.json
python -B -m unittest -v test_rehearsal
```

用 UTF-8 JSON 为每项任务写下同一指标的两次实测值、目标、主动尝试的可逆改动、交付物、反例和回退步骤。示例数字仅演示格式。
Use UTF-8 JSON. Choose one metric per task and record both measurements, a target, a reversible idea, the deliverable, a counterexample and a rollback step. Illustrative data only.

```json
{
  "tasks": [
    {
      "id": "find-export",
      "task": "Find the export command",
      "metric": "clicks",
      "direction": "lower",
      "target": 2,
      "baseline": {"value": 4, "evidence": "runs/before.json", "key": "clicks"},
      "candidate": {"value": 2, "evidence": "runs/after.json", "key": "clicks", "passed": true},
      "idea": "Pin Export next to the file name",
      "artifact": "preview.html",
      "counterexample": "A read-only file must still hide Export",
      "rollback": "Remove the pinned action and restore the menu item"
    }
  ]
}
```

所有路径相对计划所在目录，须指向其内非空本地文件。同一任务的基线和候选证据内容必须不同。`lower` 要求候选值小于基线且不超过目标，`higher` 反向。相同任务或相同证据对重复计数会报错。
Paths are relative to the plan directory and must reference nonempty local files beneath it. Baseline and candidate must differ in content. `lower` requires a strict decrease to the target or below. `higher` requires a strict increase to the target or above. Duplicate tasks or evidence pairs fail.

可选 `key` 将 `value` 与证据 JSON 的同名顶层数值核对。示例文件分别含 `{"clicks":4}` 和 `{"clicks":2}`。省略 `key` 时仅核对文件和内容是否重复，数值取自计划。`candidate.passed` 可选，填 `false` 表示试跑失败。创意、反例、回退只检查是否填写，工具不执行这些步骤。
With `key`, the value must match a top-level JSON number in the evidence. Use `{"clicks":4}` and `{"clicks":2}` for the example. Without a key, the tool checks the files and compares their contents but trusts the supplied values. Set `candidate.passed` to `false` to flag a failed run. The tool checks that an idea, counterexample and rollback are recorded. It never executes them.

`improved` 包含有改善但未达标的有效任务，`passed` 只计达标的任务。`issues` 形如 `[{"task":1,"code":"target_missed"}]`，序号 0 指整个计划。
`improved` includes valid improvements that missed the target. `passed` counts improvements that met it. Issue 0 refers to the whole plan.

标准输出只含汇总和按任务序号（从 1 开始）列出的错误码。`adoption` 和 `human_visual` 永远为 `unknown`。退出码 0 全部通过，1 有任务失败，2 计划无法读取或结构错误。
Stdout contains counts and issue codes indexed by one-based task number. `adoption` and `human_visual` always remain `unknown`. Exit 0 for a clean run, 1 for failed tasks, 2 for invalid or unreadable input.

```json
{"ok":true,"total":1,"passed":1,"failed":0,"improved":1,"adoption":"unknown","human_visual":"unknown","issues":[]}
```

## 四条真实需求 / Four requests from this project

运行 `python -B rehearsal.py trials.json`，核对存档中的测量值、目标和文件。四条需求来自同一产品，这些数据不能说明用户是否喜欢或采用新版。

| 检查项 / Check | 前 / Before | 后 / After |
|---|---:|---:|
| 从网站首页首屏直达评测页的链接数 / headline links | 0 | 1 |
| 英文答题区最高与最低的高度差 / height spread (CSS px) | 354.48 | 0 |
| 英文原题配中文小字 / subtitled prompts | 0/12 | 12/12 |
| 翻题后中文题意从有到无或从无到有的次数 / language changes | 22/24 | 0/24 |

在 390 × 844 的 Chrome 模拟窗口中点首页入口，核对标题。英文题依次看 24 个已选状态，取最高与最低差值。中文版逐题比对原题和译文。连续阅读用更早的混排版本作为历史基线，从第 07 题开始翻 24 次，按原题或下方译文判断。这一项上一版已修复。脚本核对留存记录，复测浏览器需用原始页面重做操作。

Run `python -B rehearsal.py trials.json` for a replay of the recorded comparisons. In a 390 × 844 Chrome viewport, follow the link from the site home, compare 24 answered cases and match the translated prompts. The last comparison uses the earlier mixed-language release, starting at case 07. The previous version had already addressed it. To repeat the browser checks use the original pages. Adoption and visual approval remain separate.
