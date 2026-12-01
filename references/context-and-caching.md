# Context and caching

What goes into the context window, in what order, decides three things at once: what the model pays attention to, what you pay per call, and whether the provider can cache it.

## The layout that works

```
1. Role and task            static
2. Rules and constraints    static
3. Output schema            static
4. Examples                 static
5. Reference material       static (style guide, product brief, docs)
   ---- cache breakpoint ----
6. Retrieved or per-user context, labelled
7. Conversation history, trimmed
8. The input or question    dynamic, last
```

Everything above the breakpoint must be byte for byte identical across calls. Prompt caching (on providers that offer it) matches on an exact prefix, so one changed character near the top means paying full price for everything after it.

## What breaks the cache

| Pattern | Why it hurts | Fix |
|---|---|---|
| `Today is {date}` in the first line | Changes every day (or every call with a timestamp) | Move the date into the dynamic tail |
| `You are helping {user_name}` at the top | Changes per user | Put user details after the static block |
| Tools or schema serialised in a random order | Different bytes each call | Sort keys, fix the order |
| A/B variant text spliced into the middle of the system prompt | Splits the cache per variant | Keep variants after the shared prefix, or accept two caches |
| Retrieved docs placed before the rules | The rules are no longer in the shared prefix | Rules first, retrieval after |

## Refactoring an existing prompt

Work through these in order. The first two change nothing about the answers on paper; the rest can, so flag them as untested until the prompt has been run.

1. **Move every runtime value below the static block.** Search for interpolation (`{`, `${`, `{{`, `%s`, `.format(`, f-strings) above the last static line.
2. **Fix ordering** of tools, schemas and examples so the bytes are stable.
3. **Cut contradictions.** When two rules disagree, the model picks one, and not always the same one. Find pairs like "be brief" and "be thorough", "never use lists" above a list in the example, "always cite" and "do not include links". Decide, delete the loser.
4. **Cut duplicates.** The same rule said several ways. Keep the clearest one.
5. **Cut rules the model already follows** untold, and generic preambles ("You are a helpful assistant").
6. **Stop shouting.** "IMPORTANT" on every rule means none is important.
7. **Swap bans for instructions.** "Write one paragraph" works better than a list of banned habits, which the model tends to replace with new ones.

## Examples get copied

Few-shot examples are the strongest signal in a prompt, and the model copies length, structure, openers and even topic. In our Reddit voice study one "tbf" in a single example turned up in 70% to 75% of drafts. Vary them, keep them as short as real answers, and keep their topics away from the real inputs. See `prompt-structure.md`.

## Structured output

- If code parses the result, use the provider's structured output, JSON schema or tool-call feature, not "reply in JSON".
- Keep the schema minimal. Every optional field is a place to invent something.
- Give the model a legal way to say it does not know.
- Validate the parsed object in code (required fields, enums, ranges).

## Context window hygiene

- **Label every block** of retrieved or pasted material with where it came from, and tell the model what each is for.
- **Send the section, not the file.** A whole file or a 40 page PDF where a page would do costs money and dilutes attention.
- **Trim history.** Keep the system prompt, the last few turns and a running summary, not every turn since the start.
- **Summarise tool results** before they go back into a loop. Pasting a large tool output back on every step makes cost grow with every step.
- **Long context first, question last.** Put long documents above the instructions about what to do with them, and the question at the very end.

## Checklist

- [ ] No dynamic value above the cache breakpoint
- [ ] Stable ordering for tools, schemas and examples
- [ ] No pair of instructions that contradict each other
- [ ] No rule said twice, no generic preamble
- [ ] Examples varied, short, and off topic from real inputs
- [ ] Structured output with a "not enough information" path
- [ ] Retrieved context labelled, trimmed, and placed after the static block
- [ ] Model ID in one config value, not hardcoded at each call
