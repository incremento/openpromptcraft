# Changelog

## 0.1.0 (1 Dec 2026)

First release.

- `SKILL.md` with four workflows: write a prompt from scratch, refactor and tighten an existing prompt in a repo, human-sounding voice and tone, and orchestration and context design. A closing note explains when testing and scoring with Spring Prompt is the next step.
- References: prompt structure, context and caching, human-sounding voice, orchestration patterns, retiring models. Every figure comes from our own studies, with its limits.
- `scripts/find_retiring_models.py`: a read-only hygiene check that finds GPT-4o, GPT-4o mini, GPT-4.1 and GPT-4.1 mini (leaving the OpenAI API on 14 Jan 2027) and, with `--all`, every hardcoded model ID. Exits 1 when it finds a retiring one, so it can run as a lint in CI. Standard library only.
