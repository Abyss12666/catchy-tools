# 用真实任务验证下一步预测

在本目录用 Python 3.12 或 3.14 运行下方 PowerShell 示例。第一条是新预测，第二条演示导入历史记录。示例全为虚构，实际使用请更换数据库文件、编号、截止时间和证据引用。

1. 交付前用 `register` 写下一条可以明确判错的预测。用 `--evidence` 指向原始记录。已有原件的历史预测另加 `--imported-at`。
2. 收到第一条相关实质反馈后，核对原件，用 `resolve` 记录反馈时间和命中情况。猜中、创意采用、整稿采用、方向返工和探索分钟数可以不同。没收到反馈就保留未结。超期才收到的反馈只能给预测记 `unknown`。
3. 在工作流的例行复核中调用 `status`，读取 `prospective.pending`。`expired` 单列到期未反馈的记录。`imported` 是历史组，单独看。`scored` 只计明确命中和未中，没有可判结果时 `hit_rate` 为 `null`。

数据库用明文保存，放在仓库之外。命令历史也可能保留输入。使用简短代号和本地引用，保留原件供人工核对。工具不上传数据，也无法确认反馈来源或先后顺序。

# Local prediction ledger

Python 3.12 or 3.14, standard library only. Run in this folder. Use one private SQLite file outside the source tree. The PowerShell commands below use synthetic data.

```powershell
$db = Join-Path $env:LOCALAPPDATA 'pilot-demo.sqlite3'
python pilot.py --db $db register --id demo-1 --scope 'poster' --prediction 'Reviewer asks for larger title' --due-at '2099-01-10T12:00:00Z' --evidence note-1
python pilot.py --db $db register --id demo-2 --scope 'cover' --prediction 'Reviewer requests red' --due-at '2025-01-10T12:00:00Z' --evidence archive-2 --imported-at '2025-01-08T12:00:00Z'
python pilot.py --db $db resolve --id demo-2 --source reply-2 --observed-at '2025-01-09T12:00:00Z' --verdict miss --creative yes --first-draft no --rework unknown --explore-minutes 15
python pilot.py --db $db status
```

`--imported-at` is the original registration time attested by `--evidence`. Omit it for a new prospective registration. Always specify an ISO timestamp with timezone. Use a short opaque ID. Each registration accepts one prediction. Each resolution requires a feedback reference and the time of that feedback. Settle as soon as the first substantive feedback arrives, even before the deadline. An in-window observation may be entered after the deadline. Late observations can only have an unknown prediction verdict. Each other outcome can independently be `yes`, `no`, `unknown` or omitted. Exploration minutes can be a nonnegative integer, `unknown` or omitted.

## Reading the JSON

`status` opens an existing database in read-only mode. Success returns JSON with `as_of` in UTC and separate `prospective` and `imported` objects. Errors return exit code 2 on stderr. Each cohort has these ID lists.

- `pending` is still in the observation window without feedback. `expired` is past the deadline without feedback. `no_feedback` is their union. Count it once.
- `hit` and `miss` reflect the supplied verdict for feedback observed between registration and the deadline, inclusive. `unknown` covers feedback without a definite in-window verdict. Future observations and those before registration are rejected.
- `summary.scored` counts only hits plus misses. `summary.hit_rate` is hits divided by scored, or null when no verdicts qualify. All three yes/no metrics include unknowns even on unreviewed rows. The exploration mean uses known minutes only, including zero. One metric never supplies the answer for another.

Use `--creative` for creativity confirmed by feedback, `--first-draft` for adoption of the initial draft and `--rework` for a change of direction. Keep unsupported answers unknown. The program cannot check whether the single prediction is falsifiable, the source is authentic or the observation is the first substantive feedback. Check these against the original notes before entering the final outcome. Neither registration nor resolution can be replaced via the CLI.

## Local data

Use opaque IDs because status displays them. Scope, prediction and source references stay out of JSON output. SQLite stores them in plain text and command arguments can appear in shell history. Use short local references and keep private files, shell history and status output out of shared projects. There is no network step.

Run `python -B -m unittest -v test_pilot.py` for synthetic cases in temporary databases. If your Windows installation exposes the Python launcher, `py -3.14` can replace `python` in these commands.
