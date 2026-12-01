# Orchestration patterns

Choose the smallest shape that does the job. Every extra call adds latency, cost, a place to fail, and something else to score.

## The four shapes

| Shape | Use when | Watch out for |
|---|---|---|
| **One prompt** | One job, one kind of input. Most features. | Doing two jobs in one prompt (write and check, classify and answer) |
| **Router** | Inputs fall into a few kinds that need different instructions or different models | A router that misroutes silently. Score the router on its own. |
| **Pipeline** | Fixed steps, each with a clear output: extract, then draft, then verify | Errors in step 1 carried through. Check each step's output before the next. |
| **Agent loop** | The steps truly cannot be known in advance (open-ended research, multi-file code changes) | Runaway cost and time, loops that never stop, hard to score. Needs every cap. |

Move up a shape only when the smaller one fails for a reason the bigger shape fixes. "It would be more elegant" is not a reason.

## Split verification from generation

A model is a weak judge of its own answer in the same call. Separate them.

1. **Code checks first.** Length, format, schema, required fields, banned phrases, links resolving, numbers adding up. Free, instant, never wrong about what they check.
2. **A separate judge call** only for what code cannot see (invented facts, tone, whether the answer fits this input and not any input). One yes/no question per check, with the input and the answer side by side.
3. **Then act on the result**: ship, retry with the failure reason, fall back, or hand to a person.

The judge is a model too, and judges disagree. In our same-model sales-email study, a strict judge passed between 19% and 69% of the emails from four set-ups, while a lenient judge from another lab passed between 78% and 83% of the same emails. The lenient judge mostly let through inferred pain stated as fact and two-part asks. Decide how strict your checks are on purpose, write the edge cases into the check, and spot-read the judge's calls.

## Model-tier routing by cost per passing answer

Price per token is not the price of the job.

```
cost per passing answer = (cost per 1,000 answers ÷ 1,000) ÷ pass rate
```

Both numbers come from running the step on your own cases, which is testing rather than prompt writing (Spring Prompt does it; see "Next step" in `SKILL.md`). When designing:

- Use the cheapest model that clears the bar on each step, not one model for everything.
- Re-tune the prompt on the model you route to. A prompt tuned for one model does not carry over: in our sales-email study, the best Claude Opus 5.5 prompt passed between 2 and 11 of 16 tuning cases on five fast models. After improving the prompt on the fast models themselves, GPT-6 Luna passed 69% of the held-out cases against 67% for Opus, at $0.24 per 1,000 emails instead of $19.46.
- Keep the expensive model where it earns its price, not where its reputation puts it.

## Caps

Every call and every loop gets limits. Pick numbers, write them down.

| Cap | Typical starting point | When it is hit |
|---|---|---|
| Per-call timeout | A few times the median latency you measured | Retry once, then fall back |
| Retries | 2 or 3, with backoff, only on rate limits, timeouts and 5xx | Fall back |
| Loop steps | The most steps a good run has needed, plus a margin | Stop and return what you have, flagged |
| Tokens or money per request | From your measured cost per request, times a margin | Stop, fall back to a cheaper path |
| Total spend per day | From expected traffic | Alert a person |

Never retry on a failed check by sending the same prompt again unchanged. Either retry with the failure reason added, or fall back.

## Fallbacks

In order of preference: a cheaper or more reliable model with the same prompt (if the prompt has been tested on it), a simpler path (a template, a canned answer), a handover to a person with what is known so far. Log every fallback; a rising fallback rate is the earliest sign that a prompt or a model has drifted.

## What to log on every call

Prompt version, model ID, settings, input, output, each check's result, latency, tokens, cost, retries, fallbacks. This is what lets you see real failures, improve the prompt from them, and catch drift after a model update.

## Design hand-off template

```
Job: <one sentence>
Shape: one prompt | router | pipeline | agent loop, because <reason>
Calls:
  1. <name>: model <id>, prompt <file>, checks <list>, timeout <s>
  2. ...
Caps: retries <n>, max steps <n>, budget <$ per request>, daily alert <$>
Fallback: <what happens when a cap or check fails>
Cost estimate: <$ per 1,000 requests>, from <measured on N cases | provider prices × token counts>
Not yet tested: <list>
```
