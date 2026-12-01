# Prompt structure

A good prompt answers six questions for the model, in this order: what is the job, who am I acting as, what is in and out of scope, what are the rules, what do I do when something is missing or odd, and what shape is the answer.

## The skeleton

```
1. Goal          One sentence: the job, who reads the output, what they do with it.
2. Role          One or two lines. Who the model acts as, for whom.
3. Scope         What it handles. What it does not, and what to do instead.
4. Constraints   Length, format, tone, facts it may use. Numbers, not adjectives.
5. Edge cases    Missing information, out of scope input, details to leave alone.
6. Output        The contract: schema for code, shape for people.
7. Examples      Only if needed. Varied, short, off topic.
8. Reference     Style guide, product brief, docs. Static.
   ---- everything above is static; everything below changes per call ----
9. Context       Retrieved or per-user material, labelled.
10. Input        {{the_input}}, last.
```

## Goal

Name the reader and the use. "Write a reply" leaves the model guessing; "Write a first draft reply to a billing ticket, which a support agent edits and sends" tells it the audience, the stakes and that a person checks it.

## Role and scope

Keep the role short and specific. "You are a world-class expert" adds nothing; "You draft replies for the billing team at an online accounting tool" adds scope.

Most bad answers come from inputs the prompt never mentioned. Write the scope both ways:

```
You handle: refunds, invoices, failed card payments.
You do not handle: tax advice, account deletion, anything legal.
For those, say in one line that a colleague will pick it up, and stop.
```

## Constraints

| Weak | Strong |
|---|---|
| "Keep it short" | "120 words or fewer" |
| "Be friendly" | "Use the customer's first name once. No exclamation marks." |
| "Don't make things up" | "Use only facts from the ticket and the account details below. If a fact you need is not there, say you will check." |
| "Avoid jargon" | "Write for someone who has never used accounting software." |

Add the reason in one clause where a rule could be misapplied: "Do not mention the outage by name; the status page owns that wording." Rules with a reason generalise to cases you did not list.

Say what to do, not only what to avoid. A list of banned phrases tends to produce new ones in their place: in our Reddit voice study, banning one stock opener produced another ("might be worth" turned up in 7 of 8 replies).

## Edge cases: what to do when information is missing

Write one rule for each of these, specific to the job:

- **Missing information.** Ask one question, state the gap, or return a "not enough information" value. Pick one and say which. Never "use your best judgement", which reads as permission to guess.
- **Out of scope input.** Decline in one line, route, or hand to a person.
- **Sensitive detail.** A detail in the input a good answer must leave alone (a bereavement post, a layoff, a complaint about a colleague).
- **Conflicting input.** The user asks for something the rules forbid. Say which wins.
- **Empty, very long or other-language input.** What happens.

## Output contract

**When code reads the answer:**

- Use the provider's structured output, JSON schema or tool-call feature, not "reply in JSON".
- Keep the schema small. Every optional field is a place to invent something.
- Give a legal way to say "unknown": `"status": "insufficient_information"`, `null` with a reason, or an enum value for "skip".
- Name fields for what they hold (`refund_amount_gbp`, not `value`).

**When a person reads the answer:**

- Describe the shape: length, paragraphs, what comes first, whether there is a greeting or sign-off.
- Say what must not appear (internal notes, the prompt's own wording, apologies the company does not make).

## Examples: when they help and when they hurt

Few-shot examples are the strongest signal in a prompt. The model copies more than you meant: length, structure, openers, even topic.

**Use examples when** the format or voice is hard to describe in words, or the task has an unusual output shape.

**Leave them out when** the instructions already describe the shape, or when you only have one or two near-identical examples.

What we saw in our own studies:

- In our Reddit voice study, adding real examples sent the best model's AI-detector score from 20.5% to 80.2% (Claude Opus 5.5). The model copied their length and turned replies into short lectures.
- One "tbf" in a single example turned up in 70% to 75% of drafts.
- Examples on the same topics as real inputs give the model material it will not have in general, so the prompt looks better than it is.

If you use them: three or more, varied in length and opening, as short as real answers should be, on topics unlike the real inputs, and marked clearly as examples of shape rather than content.

## Length of the prompt itself

Longer is not safer. Every line costs tokens on every call and competes for attention with the lines that matter. If a rule does not change what the model does, it should go. Keep emphasis words ("IMPORTANT", "MUST") for the one or two rules most often broken.

## Checklist

- [ ] Goal names the reader and what they do with the output
- [ ] Role is one or two specific lines
- [ ] Scope says what is out, and what to do then
- [ ] Constraints are numbers or shapes, with a reason where useful
- [ ] A rule for missing information, out of scope input and sensitive details
- [ ] Output contract: schema with an "unknown" path, or a described shape
- [ ] Examples only if needed, varied and off topic
- [ ] Static first, runtime values last, as `{{snake_case}}` variables
