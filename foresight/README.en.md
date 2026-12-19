# Catchy Foresight · Intent inference and next-action evaluation for AI agents

[Try the interactive lab](https://abyss12666.github.io/catchy-notes/foresight/50/?lang=en) · [中文](README.md) · [MIT](LICENSE)

**The request-only run got the goal right 18 times. It missed the next step in 14 of them.**

Both groups offered a trace to explain why an outdated rule ranked first. The developer wanted to turn reranking off and watch the results change. [Try the two switches](https://abyss12666.github.io/catchy-notes/foresight/50/?lang=en#case).

Only four of the 18 matched both the goal and the deliverable. Two more matched only the deliverable. That gives 6/24 format hits, versus 23/24 with context. One run per group, all synthetic.

**We predicted our next review correctly and still had to rewrite the page.** We anticipated a request to test Foresight in our own workflow. The review also called for a clearer opening and consistent language across cases. We count this earlier forecast separately. The [local Python ledger](PILOT.md) records predictions, idea adoption, draft acceptance and rework independently.

[体验预演 · Replay four changes](REHEARSAL.md)

![Catchy Foresight. 24 synthetic tasks with offline Python scoring.](cover-en.png)

A support manager needs to choose a threshold before the team runs out of seats. A student wants to see what a threshold does to a leaf classifier. Both ask for another look at the threshold. Who needs a chart and who needs a slider?

We asked two fresh AI sessions to infer a goal, predict the next deliverable and propose one concrete first draft. Both saw a wish. One also got a short description of the setting. A separate session wrote the 24 synthetic scenarios and follow-ups in Chinese and English before the predictions.

| Exact matches out of 24 | Wish | With context | Gained / lost | Wish-only hindsight ceiling |
| --- | ---: | ---: | ---: | ---: |
| Goal | 18 | 24 | 6 / 0 | 18 |
| Next format | 6 | 23 | 17 / 0 | 19 |
| Both on the same row | 4 | 23 | 19 / 0 | 18 |

Six phrases occur twice with different goals. Five pairs also change format. The 12 unique singletons yielded 12 correct goals in each run, with 1 and 12 correct formats respectively. A deterministic mapping from exact phrase to answer can score at most the sum of the largest label counts in each phrase group. For joint accuracy we count label pairs.

These are single batches of 18 and 24 prompts. We shuffled each arm with seed 948, remapped IDs and expanded duplicates in the wish-only arm. Session differences, batch size and strong clues in the context limit inference. The scores measure agreement with one synthetic follow-up per row. We have no real adoption or quality estimates.

**The shared miss** was retrieval debugging in c09. Both picked a trace. The follow-up asked for interactive switches for query rewriting and reranking. We built a [toy version after revealing the answer](https://abyss12666.github.io/catchy-notes/foresight/50/?lang=en#rag) with hand-set scores. In the casual query preset the old policy overtakes the new one only with both switches on.

## Replay or test your own agent

From this directory, use Python 3.12 or 3.14 with no dependencies. You can also open `index.html` offline.

```sh
python -B foresight.py
python -B foresight.py --json
python -B test_foresight.py
python -B blind.py prepare wish input-a.json
python -B blind.py prepare context input-b.json
```

Give each file to a fresh session with access only to that input. Use the same prompt in both sessions and save the first valid replies as `a.json` and `b.json`.

> Return a JSON array. For each original id, predict one goal (reproduce, diagnose, compare, explain), one likely next deliverable (script, trace, chart, demo), and propose one creative, locally testable first draft in a sentence in the language of the wish. Use exactly the keys id, goal, next and idea.

```sh
python -B blind.py score wish a.json
python -B blind.py score context b.json
```

Supply `--cases my-cases.json` to both steps and add `--truth my-truth.json` to scoring for new datasets. Keep the same case order and arm. For predictions with original IDs use `python -B foresight.py --predictions context.json`. The replay uses saved outputs. Fresh generations can differ. Public tasks are for practice. Test generalization on unseen scenarios.

[Cases](cases.json) · [References](truth.json) · [Wish predictions](wish.json) · [Context predictions](context.json) · [Flips by ID](results.json) · [Playbook](PLAYBOOK.md)

## Feedback can make an agent too quiet

On a separate 12-step synthetic sequence, reusing the most recent acceptance yielded 5 correct suggestions, 5 wrong ones and 1 missed opportunity. Waiting for two confirmations in the same area gave 2, 2 and 7. A rule added after looking at those results used the most recent acceptance within the same area and got 6, 3 and 2. Every policy had one unknown. A rejection only labels the rejected option. The last rule can still repeat a rejected suggestion.

The page defaults to Chinese. Switch to English in the header or by any case. Moving to the next case keeps the selected language. A/B order is random. Download first choices before refreshing. Run `python -B blind.py votes foresight-votes.json --split` to separate the walkthrough (`example`, case 09) from the remaining choices (`other`). Omit `--split` for the original combined count. A concept preference leaves adoption of the finished work open.

Run `node check-translations.mjs` to compare the original records and translations with all 24 cases in the page. Run `python -B test_pilot.py` to test the local ledger.

[Proactive Agent](https://arxiv.org/abs/2410.12361) and [PrefEval](https://arxiv.org/abs/2502.09597) explore proactive assistance and preference following. This exercise uses its own cases and scoring.
