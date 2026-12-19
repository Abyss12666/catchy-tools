# Does an existing tool help an AI write a more reliable release checker?

[中文](README.md) · [Try the disagreement](https://abyss12666.github.io/catchy-notes/transfer/?lang=en) · [Brief](BRIEF.txt) · [Plan](PROTOCOL.md)

**No extra fault was caught in this trial.** Two fresh AI sessions each wrote one checker. Both rejected all 12 faulty snapshots and accepted all four valid ones. That is one coding task with 16 prewritten tests, not 16 independent experiments.

A page can load successfully while still serving yesterday’s copy. We wanted to match each URL to its expected status and content digest. We distilled three previous mistakes — swapped destinations, repeated records, and confusing Booleans with integers — into a [whole-row comparator](bag.py). It keeps types and multiplicity while ignoring outer row order.

[A](a.py) received the brief alone. [B](b.py) also saw the helper and used it to check its own work, not as a runtime dependency. Each had the same default configuration, one submission and at most four shell calls. We could not independently verify backend model identity or cost. Perfect scores leave no room to measure an improvement.

On a tie we chose A for live checks because it validates both inputs with one shared function. The live check needs only URL, status and digest. B remains in the replay as a control. This is a maintenance decision, not a score advantage.

After reading both submissions, we changed a simulated optional offset from `0.0` to `-0.0`. A accepted it. B retained the helper’s distinction and rejected it. Should numeric equality suffice, or must the sign survive? The brief never said. This is an exploratory probe, not a scored test or proof of causation.

The checkers also accepted a batch of four actual page responses and rejected a copy with an old digest deliberately substituted offline. [Snapshots](snapshots.json) are separate from the 16 tests. No user feedback is inferred.

## Replay locally

Python 3.12 or 3.14, standard library only, from this directory. No network or model calls. The first command scores both files. The second reports acceptance, not correctness. The third compares captured and modified records. Use fresh hidden cases for a new study. [MIT](../LICENSE).

```sh
python -B replay.py
python -B probe.py
python -B snapshots.py
python -B -m unittest discover -v
```

## How far can the evidence take us?

* [AFlow, Table 1](https://arxiv.org/html/2410.10762v1): the same GPT-4o-mini executor averaged 72.8 with direct answers and 80.3 with optimized workflows across six datasets. Claude 3.5 Sonnet performed the additional search.
* [Darwin Gödel Machine, section 4](https://arxiv.org/html/2505.22954v1): after 80 iterations, the initial and selected agents solved 14.2% and 30.7% on full Polyglot. Search used a subset of 50, so the full set was not entirely unseen.
* [LATM, Table 2](https://arxiv.org/html/2305.17126v1): GPT-4 made and used its own tools. Dyck language accuracy rose from 63.6% to 87.5%, while five-object deduction fell from 88.8% to 86.6%. Each task had 240 test instances.
* [SkillsBench, Table 3](https://arxiv.org/html/2602.12670v1): over 84 tasks, Codex with GPT-5.2 scored 30.6% unaided, 44.7% with curated skills and 25.0% with skills written on the spot. This is not longitudinal practice.

None establishes unlimited growth. These are different experiments, not a leaderboard. Our next question is whether to clarify or deliver a draft first. See [field protocol](FIELD.md); no user outcome is claimed.
