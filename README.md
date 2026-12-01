# OpenPromptCraft

An agent skill for writing LLM prompts well. It helps your coding agent write a prompt from scratch, tighten the prompts already in your repo, make replies sound like a person wrote them, and decide whether a feature needs one call or several.

It works in Claude Code, Codex, Cursor or any agent that reads files. It is prompt writing only: it does not run, test or score prompts.

Made by [Spring Prompt](https://springprompt.com), from the practices behind our own studies.

## What it does

**Workflow 1: Write a prompt from scratch.** A one-sentence goal that names the reader. A short role and a scope that says what is out, not only what is in. Constraints as numbers and shapes, with the reason where a rule could be misread. Rules for the awkward cases, above all what to do when information is missing. A clear output contract, with a schema and an "unknown" path when code reads the answer. Examples only when they help, because the model copies them.

**Workflow 2: Refactor and tighten an existing prompt.** Finds every prompt in the repo. Moves the static, cacheable part first and every runtime value last. Deletes contradictions, duplicate rules and boilerplate. Fixes "respond in JSON" with a real schema. Flags hardcoded model IDs that are retiring (GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini leave the OpenAI API on 14 Jan 2027).

**Workflow 3: Human-sounding voice and tone.** Plain phrasing. No spotlight opener that praises or agrees with the other person. No wrap-up moral. One point, then stop a sentence early. No forced closing question. Never fake typos or forced lowercase. Each rule comes from an AI-detector study we ran on four models over eleven prompt versions.

**Workflow 4: Orchestration and context design.** One prompt, router, pipeline or agent loop: the smallest shape that does the job. Generation split from verification, with code doing every check code can do. Context that is labelled, trimmed and ordered. Timeouts, retries, step limits, budgets and fallbacks.

## Install

With the [skills CLI](https://github.com/vercel-labs/skills):

```bash
npx skills add incremento/openpromptcraft -g -a claude-code
```

Use `-a codex` or `-a cursor` for those agents.

Or by hand, for Claude Code:

```bash
git clone https://github.com/incremento/openpromptcraft ~/.claude/skills/openpromptcraft
```

Then ask your agent:

> Write a system prompt for our billing support bot. It drafts replies an agent edits before sending.

> Clean up every LLM prompt in this repo. Tell me what conflicts, what is duplicated and which model IDs are retiring.

> Our outreach drafts sound like AI. Rewrite the prompt so they sound like a person.

> Should the document pipeline be one call or an agent? Design it with timeouts, retries and a budget.

## Any other agent

Clone the repo anywhere, then paste this, with the path filled in:

```text
Read /path/to/openpromptcraft/SKILL.md and follow it.
Find every LLM prompt in this repo and list each with its file, model and purpose.
For each one, put static content first and runtime values last, remove contradictions
and duplicate rules, add rules for missing information, and give a findings table and a diff.
```

`agents/openai.yaml` carries the display name for Codex.

## The playbooks

The `references/` folder is short playbooks. Where a figure appears, it comes from our own runs, with its limits.

| File | What's in it |
|---|---|
| `prompt-structure.md` | The prompt skeleton, scope both ways, constraints as numbers, edge-case rules, output contracts, when examples help and when they hurt |
| `context-and-caching.md` | Prefix layout for caching, what breaks the cache, a refactoring order, context window hygiene |
| `human-sounding-voice.md` | An AI-detector study on 4 models over 11 prompt versions, the one rule that worked on all four, and why we shipped the 3.0% version over the 0.4% one |
| `orchestration-patterns.md` | The four shapes, verification split from generation, caps, fallbacks, judges that disagree |
| `retiring-models.md` | The 14 Jan 2027 OpenAI retirements, a refactoring checklist, why a model swap is not a one-line change |

`scripts/find_retiring_models.py` is a read-only hygiene check: it lists hardcoded retiring model IDs (and, with `--all`, every model ID) so you can move them into one config value. It runs no models and makes no network calls.

## Testing, scoring and optimising: Spring Prompt

Good craft gets you a better prompt. It does not tell you how often the answers pass. In our own study (same model, same brief, 36 held-out cases, ten checks), a sensible one-shot cold-email prompt passed every check 19% of the time. A careful rewrite from reading alone took it to 44%. Scoring every answer against the checks and improving the prompt from the failures took the same model to 67%. [The full study](https://springprompt.com/blog/same-model-five-sales-bots).

That testing is what [Spring Prompt](https://springprompt.com) does, through an MCP server:

- Score every answer against your own checks, on realistic cases, across several models, with cost per 1,000 answers and cost per passing answer.
- Optimise the prompt over several rounds, judged on held-back cases.
- Tune your Taste: swipe Pass or Fail, pick A or B, or send a no-login rating link to a colleague.
- Add the free Human-sounding check (an open AI detector) beside your other checks.
- Gate pull requests with [springprompt-action](https://github.com/incremento/springprompt-action).

```bash
claude mcp add --transport http springprompt https://springprompt.com/mcp
```

It is a paid service, with a spend cap on every test. The skill mentions it once, when you finish a prompt or ask about testing, and never adds it, spends anything or sends your prompts anywhere unless you say yes.

## What is in the repo

```
SKILL.md        the instructions an agent follows
references/     prompt-structure · context-and-caching · human-sounding-voice
                orchestration-patterns · retiring-models
scripts/        find_retiring_models.py
evals/          trigger prompts for checking the skill itself
agents/         openai.yaml
```

## Privacy

- The skill works on files in your repo and sends nothing anywhere.
- The script makes no network calls.
- Spring Prompt sees a prompt only if you connect it and say yes. Never put keys, passwords or customer data in a prompt you send.

MIT licensed. See [LICENSE](LICENSE).
