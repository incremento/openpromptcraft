#!/usr/bin/env python3
"""Prompt hygiene: find hardcoded model IDs that are retiring, and every model ID string, in a repo.

A read-only search for use when auditing prompts. It runs no models, scores nothing
and makes no network calls.

Usage:
    python3 find_retiring_models.py [path] [--all]

By default it reports retiring models only. --all also lists every other model ID
it recognises, so you can see where model choice is hardcoded.
Standard library only. Edit RETIRING below as providers announce dates.
"""
import os
import re
import sys

# model ID pattern -> (retirement date, note). Checked 1 Dec 2026 against OpenAI's deprecations page.
RETIRING = {
    r"gpt-4o-mini": ("2027-01-14", "OpenAI API removal; named replacement gpt-6-luna"),
    r"gpt-4o(?!-mini)": ("2027-01-14", "OpenAI API removal; named replacement gpt-6-luna"),
    r"gpt-4\.1-mini": ("2027-01-14", "OpenAI API removal; named replacement gpt-6-luna"),
    r"gpt-4\.1(?!-mini)": ("2027-01-14", "OpenAI API removal; named replacement gpt-6-luna"),
}
ANY_MODEL = re.compile(
    r"""["'`]((?:[\w.-]+/)?(?:gpt-[\w.-]+|o\d[\w.-]*|claude-[\w.-]+|gemini-[\w.-]+|grok-[\w.-]+|"""
    r"""mistral-[\w.-]+|llama-?[\w.-]+|deepseek-[\w.-]+|qwen[\w.-]*|command-[\w.-]+))["'`]""",
    re.IGNORECASE,
)
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", ".next", "vendor"}
EXTS = {".py", ".js", ".ts", ".tsx", ".jsx", ".mjs", ".cjs", ".go", ".rb", ".java", ".kt", ".rs", ".cs",
        ".php", ".json", ".yaml", ".yml", ".toml", ".env", ".ini", ".cfg", ".md", ".txt", ".tf", ".sh"}


def files(root):
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for n in names:
            p = os.path.join(d, n)
            if os.path.splitext(n)[1].lower() in EXTS or n.startswith(".env"):
                yield p


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    show_all = "--all" in sys.argv
    root = args[0] if args else "."
    patterns = [(re.compile(r"(?<![\w.-])" + p + r"(?![\w])", re.IGNORECASE), p, info) for p, info in RETIRING.items()]
    hits, others = [], {}
    for path in files(root):
        try:
            with open(path, encoding="utf-8", errors="ignore") as f:
                for n, line in enumerate(f, 1):
                    for rx, p, (date, note) in patterns:
                        m = rx.search(line)
                        if m:
                            hits.append((path, n, m.group(0), date, note, line.strip()[:120]))
                    if show_all:
                        for m in ANY_MODEL.finditer(line):
                            others.setdefault(m.group(1), []).append(f"{path}:{n}")
        except OSError:
            continue

    if hits:
        print(f"Retiring model IDs: {len(hits)} reference(s)\n")
        for path, n, model, date, note, text in hits:
            print(f"{path}:{n}  {model}  (gone {date}: {note})\n    {text}")
        print("\nMove each ID into one config value, and review the prompt it serves before switching models.")
    else:
        print("No retiring model IDs found.")
    if show_all and others:
        print(f"\nAll model IDs found ({len(others)}):")
        for model, where in sorted(others.items()):
            print(f"  {model}: {len(where)} place(s), e.g. {where[0]}")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
