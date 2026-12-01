# Retiring models

A hardcoded model ID is a date on which the feature breaks. When you audit or refactor prompts in a repo, find every model ID, flag the ones that are retiring, and move them into one place.

## Known dates

Checked 1 Dec 2026 against OpenAI's deprecations page. Check each provider's own deprecations page for the models you use.

- **14 Jan 2027:** OpenAI removes `gpt-4o`, `gpt-4o-mini`, `gpt-4.1` and `gpt-4.1-mini` from the API. OpenAI's named replacement is `gpt-6-luna`.
- **30 Nov 2026 (done):** OpenAI's Evals API and dashboard, Datasets, prompt optimiser and graders shut down.

## Finding them

```bash
python3 scripts/find_retiring_models.py <repo>          # retiring IDs only
python3 scripts/find_retiring_models.py <repo> --all    # plus every hardcoded model ID
```

It is a read-only search of code, config, env, prompt and infrastructure files. It runs nothing and calls no network. It exits 1 when it finds a retiring ID, so it can sit in CI as a lint. Edit `RETIRING` at the top of the script as providers announce dates.

## Refactoring checklist

- [ ] List every reference (code, config, env files, prompt files, infrastructure).
- [ ] Move the model ID into one config value per task, not one per call site.
- [ ] Record which prompt each ID serves, so the prompt and the model can be reviewed together.
- [ ] Prune instructions that only existed to patch the old model's quirks ("do not wrap JSON in code fences", repeated format reminders). Keep a note of what you removed.
- [ ] Do not treat the swap as a one-line change. A prompt written against one model drifts on another.

## Why a swap is not a one-line change

From our own sales-email study: the best prompt for Claude Opus 5.5 passed between 2 and 11 of 16 tuning cases when run unchanged on five fast models. After the prompt was improved on the fast models themselves, GPT-6 Luna passed 69% of 36 held-out cases against Opus's 67%, at $0.24 per 1,000 emails instead of $19.46.

So the same prompt can look broken on a new model and then beat the old one once it is adjusted. Knowing which happened needs the prompt run and scored on both models, which is testing, not prompt writing. Spring Prompt does that, including whether a cheaper model would do as well: see "Next step" in `SKILL.md`.

## Pick by cost per passing answer, not per token

When the time comes to choose the replacement, the number that matters is:

```
cost per passing answer = (cost per 1,000 answers ÷ 1,000) ÷ pass rate
```

A model at $5 per 1,000 answers passing 50% costs $0.010 per usable answer. A model at $8 per 1,000 passing 95% costs about $0.0084. The cheaper one per token is the dearer one per answer. A retirement is a good moment to ask whether you need the official replacement at all.
