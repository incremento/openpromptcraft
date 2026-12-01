# Human-sounding voice

For prompts whose output has to read like a person wrote it: replies, outreach, support answers, product copy. Everything below comes from one study we ran in November 2026 on AI-assisted Reddit replies (a person reads, approves and posts every one by hand). It is one study on one detector, so treat it as evidence about voice, not a law.

## Set-up

- **Detector:** `tropa-mini` (`wasitaigeneratedcom/tropa-mini-ai-text-detector`), open weights, Apache 2.0, run locally. AI score = 1 minus its probability of "human". We tried six local detectors; most were unusable on short comments, and one scored every hand-written comment on the account at 60% to 98% AI.
- **Baseline:** hand-written replies from the same account scored 0.2%. 119 real comments from the same subreddits scored a median of 0.4%.
- **Bar:** under 25% AI.
- **Threads:** 8 for tuning, 17 held back.
- **Models:** Claude Opus 5.5, Gemini 4 Neon, GPT-6.2 Sol, Grok 4.7.
- **Scoring:** every score is the mean over 20 random bundles of four replies.

## Finding 1: score in bundles, not one by one

On the 17 held-out threads, the old prompt's replies scored 6.3% AI one at a time. The same replies, four at a time, scored 95.3%.

One short reply gives little away. Four replies from the same prompt share a shape (same length, same opener pattern, same closing line), and the shape is the tell. That is also how a reader sees them: clicking a profile shows several at once. So check outputs in bundles, or check for sameness directly (repeated openers, identical lengths, the same structure every time).

## Finding 2: try the model before rewriting the prompt

Same old prompt, 17 held-out threads:

| | Old prompt | Final prompt (v10) |
|---|---:|---:|
| Gemini 4 Neon | 95.3% | 40.2% |
| Claude Opus 5.5 | 22.8% | **1.7%** |

Switching model took the score from 95.3% to 22.8%. The prompt work took Opus from 22.8% to 1.7% (median 0.4%, every bundle under 25%, worst bundle 20.0%).

## Finding 3: bad prompt changes hurt every model

Each version, on the same 8 tuning threads (bundle mean AI score; one run per cell):

| Version | Change | Opus 5.5 | Gemini 4 Neon | GPT-6.2 Sol | Grok 4.7 |
|---|---|---:|---:|---:|---:|
| v0 | Old prompt | 20.5% | 96.2% | 99.2% | 78.3% |
| v1 | Add real examples | 80.2% | 98.3% | 37.4% | 71.0% |
| v2 | "You're replying from your phone" | 12.1% | 50.6% | 43.5% | 0.4% |
| v3 | Drop the phone line | 88.3% | 96.0% | 98.9% | 65.8% |
| v4 | Forced lowercase | 2.8% | 59.5% | 95.0% | 27.6% |
| v5 | Longer examples from our own comments | 21.0% | 55.3% | 10.8% | 22.7% |
| v6 | Minimal rules, raw examples | 54.8% | 97.8% | 21.8% | 34.6% |
| v7 | Phone line back, ban stock openers | 14.4% | 39.1% | 95.1% | 17.3% |
| v8 | Cut jargon, allow longer replies | 8.2% | 71.4% | 99.9% | 6.3% |
| v9 | Stop one sentence early | 0.4% | 9.3% | 15.5% | 0.4% |
| v10 | Fewer questions, new examples (shipped) | 3.0% | 20.5% | 19.4% | 26.6% |

Gemini ran at temperature 0.85 for v0 to v6, everything else at 0.95. Neighbouring rounds swing by tens of points between single runs on 8 threads: read the shape, not small gaps.

- Two sensible-sounding changes (adding real examples, dropping one framing line) took the best model from 20.5% to 80.2% and 88.3%. A good model does not make a prompt change safe.
- GPT-6.2 Sol's 99.9% was on the v8 prompt only, where it wrote curly quotes and the detector read the text as "humanised". On v10 it is 19.4%. Quote it with the round, or not at all.

## Finding 4: one rule worked on all four models

v9 was the only round where all four came in under 25%. The rule: make one concrete point tied to the post, leave the obvious "why" unsaid, and **stop one sentence earlier than feels complete**. Most of what made the drafts read as AI was the extra sentence explaining a point the reader already had.

Before:

> Good call splitting reads and writes. The replica lag is the real thing to watch here. Also worth adding read-your-own-writes routing, otherwise users think their profile edit failed.

After:

> Watch out for replica lag right after someone saves a form, if their next page load hits the replica they think it broke and click submit five times

## Finding 5: the v9 to v10 single-metric trap

v9 had the best score of the study, 0.4% on Opus. Then we read the replies: 5 of 8 asked the poster a question. One or two is natural; five in eight reads like fishing for a reply. And the examples covered the same topics as some test threads, which flattered the score.

v10 defaulted to a plain statement, allowed a genuine question in at most 1 reply in 5, and swapped the examples for unrelated topics. It scored 3.0% on the tuning threads and 1.7% on the held-out ones. We shipped v10. Chasing the detector alone would have shipped the version that kept asking questions.

## What real comments look like (and drafts did not)

From 119 real comments next to 25 of our old drafts:

- 68% of real comments were one paragraph; 92% of our drafts were two.
- Real comments ran from about 24 to 117 words; ours were stuck between 40 and 52.
- Ours followed one pattern: agree with the poster, explain, close on a neat line about the consequence.

Turn these into prompt rules, and into the yes/no questions you ask when reviewing drafts: one paragraph, length varies, no opener that agrees with or praises the poster, no closing question added to keep the thread going.

## How to write it into a prompt

1. **Plain phrasing.** Write the way a person talks to a colleague. Cut jargon the reader does not use.
2. **No spotlight opener.** Do not open by agreeing with, praising or restating the other person. Start with the point.
3. **No wrap-up moral.** Do not close on a neat line about the consequence or a lesson.
4. **One point, then stop a sentence early.** The v9 rule (Finding 4).
5. **No forced closing question.** Default to a plain statement; a genuine question now and then is fine (Finding 5).
6. **Let shape vary.** Mostly one paragraph, with length that follows the point rather than a fixed range.
7. **Examples, if any, on unrelated topics** and varied in length, because the model copies them (Finding 3, v1).
8. **Never fake it.** No deliberate typos, forced lowercase or slang the writer would not use. Forced lowercase (v4) lowered the detector score, but it is a disguise, not a voice, and v9 beat it on every model without it.
9. **Try a second model** before another round of rewriting (Finding 2).
10. **Keep a person reading** every draft that goes out under someone's name.

## What an AI-detector score is not

A low score means "does not read as obviously AI to one open detector". It is not "undetectable". `tropa-mini`'s model card says it is tuned for English text of 50+ words and gives more false positives on short, simple prose. Newer models' text gets caught less than older text. Use it as one check on voice, beside the others, for writing you will put your own name to. It is not a way round anyone's rules on AI content.

## Checking it

Reading one reply at a time will not show the tell; reading several side by side, and checking them against your own tone rules, will. Measuring it properly (scoring every answer, in bundles, on held-out inputs, with an AI-detector check beside your other checks) is testing, which this skill does not do. Spring Prompt runs the same detector as a free Human-sounding check beside your other checks: see "Next step" in `SKILL.md`.
