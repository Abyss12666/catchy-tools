# Three AI revisions. None beat the first draft.

[中文](README.md) · [Interactive report](https://abyss12666.github.io/catchy-notes/transfer/?lang=en) · [Predictions](width/results.csv) · [Inputs and targets](width/rows.json) · [Original protocol in Chinese](width/protocol.md)

**Does giving the next AI session notes and a working program help it make fewer mistakes on a different project?** Not in this trial. The initial version passed 106 tests on a fifth project; the last passed 103. Between V2 and V3, one fewer pass hid 35 changed outcomes: 17 gains and 18 losses.

![Successive versions passed 106, 106, 105 and 103 of 187 tests](width/timeline-en.svg)

**Fig. 1.** Notes plus code only. Zoomed vertical axis. Each point is one submitted program, not an average.

## Study 54 · Four rounds and a fifth project for evaluation

In a terminal, “你” can take up as much room as “AI”. A width error makes tables misalign. We asked AI sessions to write a Python text-width function. Four projects supplied tests for feedback in sequence. Only after locking all programs did we score them against 187 tests from unicode-width. These are real upstream tests, not user acceptance data or contributions to those projects.

| Same fifth project | Fresh | Notes | Notes + code |
|---|---:|---:|---:|
| V1 (one shared program) | 106/187 | shared | shared |
| V2 | 102/187 | 102/187 | 106/187 |
| V3 | 106/187 | 103/187 | 105/187 |
| V4 | 104/187 | 101/187 | 103/187 |

We required the last group to improve at every step and finish ahead of both alternatives. Neither happened. In the final round it was one behind starting fresh and two ahead of notes alone. This does not establish that reuse generally hurts.

![Gains of 0, 17 and 0 versus losses of 0, 18 and 2](width/changes-en.svg)

**Fig. 2.** Matched by test ID for the notes-plus-code group. Fail to pass on the right; pass to fail on the left.

| Development project | Fresh | Notes | Notes + code |
|---|---:|---:|---:|
| Rich | 23/24 | shared | shared |
| x/ansi | 22/23 | 22/23 | 22/23 |
| go-runewidth | 45/50 | 45/50 | 45/50 |
| string-width | 270/366 | 269/366 | 263/366 |

Compare within each row only. Ten independent sessions, one shared start and three per subsequent round. Each received the same [brief](width/task.txt). Two got cumulative [notes](width/notes.txt) from completed rounds; one of them also got its previous program. Sessions were instructed not to inspect external material. The coordinator could see source files and summarized prior errors. Isolation was by instruction, and public tests may appear in pretraining. Limit: 5,000 bytes and three shell calls. In round 3 the first submission was recovered unchanged from the wrong folder. Self-tests were unconfirmed for the first and third submissions; original programs were scored centrally. Backend, cost and time were not independently matched. We did not measure changes in model weights.

## What if we separate the edits?

V3 fixed both earlier failures. Changing only how halfwidth Japanese voicing marks were counted improved x/ansi from 22/23 to 23/23, but `ﾊﾟｸﾞ` then took two columns instead of the required four on `rust:43`. Changing only joiner handling brought Rich from 23/24 to 24/24 but produced 17 gains and 17 losses on unicode-width, leaving the total unchanged. This [diagnostic](width/probe.csv) was designed after seeing the results. It is not another blind test. Next question: can checking whether an old rule fits the new project before adopting it prevent such regressions?

## Reproduce study 54

Run in `transfer/width` with Python 3.14 (tested on 3.14.6, Unicode 16.0), standard library only. Only the last command needs a network. This replays programs, not model sessions.

```sh
python -B reproduce.py
python -B test_results.py
python -B isolate.py
python -B plots.py
python -B reproduce.py --upstream
```

We extracted 682 literal cases from [five pinned sources](width/sources.json), removing [32 duplicates](width/duplicates.json), five with conflicting targets. We kept the first occurrence of each decoded input: 650 inputs, not independent projects. Go single-byte C1 controls map to corresponding code points. Project-specific handling of controls or glyphs can conflict with the common brief; a pass only means agreement with one test. [Attribution and licenses](width/NOTICE.txt). `source_line` identifies source and line. `new` is the current development project; `hold` is the fifth project. `seed` is the shared start; `a`, `b`, `c` follow the three columns. See [summary](width/summary.json) and [plot generator](width/plots.py).

---

## Study 53 · Does an existing tool help an AI write a more reliable release checker?

[中文](README.md) · [Try the disagreement](https://abyss12666.github.io/catchy-notes/transfer/?lang=en#previous) · [Brief](BRIEF.txt) · [Plan](PROTOCOL.md)

**No extra fault was caught in this trial.** Two fresh AI sessions each wrote one checker. Both rejected all 12 faulty snapshots and accepted all four valid ones. That is one coding task with 16 prewritten tests, not 16 independent experiments.

A page can load successfully while still serving yesterday’s copy. We wanted to match each URL to its expected status and content digest. We distilled three previous mistakes — swapped destinations, repeated records, and confusing Booleans with integers — into a [whole-row comparator](bag.py). It keeps types and multiplicity while ignoring outer row order.

[A](a.py) received the brief alone. [B](b.py) also saw the helper and used it to check its own work, not as a runtime dependency. Each had the same default configuration, one submission and at most four shell calls. We could not independently verify backend model identity or cost. Perfect scores leave no room to measure an improvement.

On a tie we chose A for live checks because it validates both inputs with one shared function. The live check needs only URL, status and digest. B remains in the replay as a control. This is a maintenance decision, not a score advantage.

After reading both submissions, we changed a simulated optional offset from `0.0` to `-0.0`. A accepted it. B retained the helper’s distinction and rejected it. Should numeric equality suffice, or must the sign survive? The brief never said. This is an exploratory probe, not a scored test or proof of causation.

The checkers also accepted a batch of four actual page responses and rejected a copy with an old digest deliberately substituted offline. [Snapshots](snapshots.json) are separate from the 16 tests. No user feedback is inferred.

### Replay locally

Python 3.12 or 3.14, standard library only, from this directory. No network or model calls. The first command scores both files. The second reports acceptance, not correctness. The third compares captured and modified records. Use fresh hidden cases for a new study. [MIT](../LICENSE).

```sh
python -B replay.py
python -B probe.py
python -B snapshots.py
python -B -m unittest discover -v
```

### How far can the evidence take us?

* [AFlow, Table 1](https://arxiv.org/html/2410.10762v1): the same GPT-4o-mini executor averaged 72.8 with direct answers and 80.3 with optimized workflows across six datasets. Claude 3.5 Sonnet performed the additional search.
* [Darwin Gödel Machine, section 4](https://arxiv.org/html/2505.22954v1): after 80 iterations, the initial and selected agents solved 14.2% and 30.7% on full Polyglot. Search used a subset of 50, so the full set was not entirely unseen.
* [LATM, Table 2](https://arxiv.org/html/2305.17126v1): GPT-4 made and used its own tools. Dyck language accuracy rose from 63.6% to 87.5%, while five-object deduction fell from 88.8% to 86.6%. Each task had 240 test instances.
* [SkillsBench, Table 3](https://arxiv.org/html/2602.12670v1): over 84 tasks, Codex with GPT-5.2 scored 30.6% unaided, 44.7% with curated skills and 25.0% with skills written on the spot. This is not longitudinal practice.

None establishes unlimited growth. These are different experiments, not a leaderboard. Our next question is whether to clarify or deliver a draft first. See [field protocol](FIELD.md); no user outcome is claimed.
