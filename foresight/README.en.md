# Catchy Foresight · An open benchmark for intent prediction in proactive AI

**The AI identified the goal in 18 cases. It picked the wrong format in 14 of them.**

If someone describes a problem without asking for a specific output, should an agent write a script, show a trace, draw a chart or build an interactive demo? Catchy Foresight scores the goal and the choice of output separately.

We scored two separate AI sessions on 24 synthetic scenarios, one run each. The headline describes the request-only session. The other session saw context such as available tools and settings the user could not change.

On the **same 18 cases where both sessions got the goal right**, the request-only session predicted the format correctly **4 times**, the other **17 times**. Both matched 4, only the second matched 13, and both missed 1. This is a post-hoc breakdown of saved predictions, not a new trial. Some contexts nearly spell out the answer. The scores measure agreement with scripted follow-ups, not satisfaction.

[Explore the shared miss](https://abyss12666.github.io/catchy-notes/foresight/?lang=en#case) · [Try a case](https://abyss12666.github.io/catchy-notes/foresight/?lang=en#question) · [Test your agent](#replay-or-test-your-own-agent) · [中文](README.md) · [MIT](LICENSE)

## What would a goal-only score miss?

In case 09 a developer is debugging a knowledge base. Searching for “return policy” finds the latest version. Asking conversationally ranks the old one first. The developer can use a debug page but cannot change production settings.

Both sessions identified a debugging task. Both proposed tracking rankings at each step. But the scripted follow-up asked for two switches to try new queries with rewriting or reranking off. **A table explains one search. Switches let the developer test the next one.** We built the [interactive example](https://abyss12666.github.io/catchy-notes/foresight/?lang=en#rag) after seeing the answer. Its scores are illustrative. With the default query, only the combination of rewriting and reranking puts the old policy first.

## Where this fits

[Proactive Agent](https://arxiv.org/abs/2410.12361) studies anticipating tasks from human activity. [PrefEval](https://arxiv.org/abs/2502.09597) tests how models infer, remember and follow preferences. [What Prompts Don’t Say](https://arxiv.org/abs/2505.13360) studies reliability when requirements are left unstated.

We ask a narrower question: even when an agent has the goal right, can it choose what to make before the user specifies it? The four formats constrain scoring, not creative work. A question for real deployments: when context falls short, does one clarifying question or a working draft save more revisions? Track [acceptance](PILOT.md), [usability](REHEARSAL.md) and [revision requests](REVIEW.md) separately.

## Check the breakdown

Run `python -B matched.py` here. `matched` counts cases where both sessions identified the goal; `wish` and `context` count correct formats within those cases. `both`, `wish_only`, `context_only` and `neither` list IDs by format outcome. `excluded` lists the rest. An empty overlap yields counts, not percentages.

The table below covers **all 24 cases**. Four correct on both dimensions plus two correct only on format give the first session six format matches.

| Exact matches out of 24 | Wish | With context | Changed from wrong to right / right to wrong | Maximum if identical requests always get identical answers |
| --- | ---: | ---: | ---: | ---: |
| Goal | 18 | 24 | 6 / 0 | 18 |
| Next format | 6 | 23 | 17 / 0 | 19 |
| Both on the same row | 4 | 23 | 19 / 0 | 18 |

Six phrases occur twice with different goals. Five pairs also change format. The 12 requests that appear only once yielded 12 correct goals in each run, with 1 and 12 correct formats respectively. A deterministic mapping from exact phrase to answer can score at most the sum of the largest label counts in each phrase group. For joint accuracy we count label pairs.

These are single batches of 18 and 24 prompts. We shuffled each arm with seed 948, remapped IDs and expanded duplicates in the wish-only arm. Session differences, batch size and strong clues in the context limit inference. The scores measure agreement with one synthetic follow-up per row. We have no real adoption or quality estimates.

## Replay or test your own agent

From this directory, use Python 3.12 or 3.14 with no dependencies. You can also open `index.html` offline.

```sh
python -B foresight.py
python -B foresight.py --json
python -B test_foresight.py
python -B test_matched.py
python -B blind.py prepare wish input-a.json
python -B blind.py prepare context input-b.json
```

Give each file to a fresh session with access only to that input. Use the same prompt in both sessions and save the first valid replies as `a.json` and `b.json`.

> Return a JSON array. For each original id, predict one goal (reproduce, diagnose, compare, explain), one likely next deliverable (script, trace, chart, demo), and propose one creative, locally testable first draft in a sentence in the language of the wish. Use exactly the keys id, goal, next and idea.

```sh
python -B blind.py score wish a.json
python -B blind.py score context b.json
python -B matched.py --blind --wish a.json --context b.json
```

The last command compares formats on goal-matched cases. For your own dataset also pass `--cases my-cases.json --truth my-truth.json` to that command. Supply `--cases my-cases.json` to both steps and add `--truth my-truth.json` to scoring for new datasets. Keep the same case order and arm. For predictions with original IDs use `python -B foresight.py --predictions context.json`. The replay uses saved outputs. Fresh generations can differ. Public tasks are for practice. Test generalization on unseen scenarios.

[Cases](cases.json) · [References](truth.json) · [Wish predictions](wish.json) · [Context predictions](context.json) · [Flips by ID](results.json) · [Playbook](PLAYBOOK.md)

## Feedback can make an agent too quiet

On a separate 12-step synthetic sequence, reusing the most recent acceptance yielded 5 correct suggestions, 5 wrong ones and 1 missed opportunity. Waiting for two confirmations in the same area gave 2, 2 and 7. A rule added after looking at those results used the most recent acceptance within the same area and got 6, 3 and 2. Every policy had one unknown. A rejection only labels the rejected option. The last rule can still repeat a rejected suggestion.

The page defaults to Chinese. Switch to English in the header or by any case. Moving to the next case keeps the selected language. A/B order is random. Download first choices before refreshing. Run `python -B blind.py votes foresight-votes.json --split` to separate the walkthrough (`example`, case 09) from the remaining choices (`other`). Omit `--split` for the original combined count. A concept preference leaves adoption of the finished work open.

Run `node check-translations.mjs` to compare the original records and translations with all 24 cases in the page. Run `python -B test_pilot.py` to test the local ledger.

[Next experiment: does access to an existing tool improve a release checker?](https://github.com/Abyss12666/catchy-tools/tree/main/transfer)
