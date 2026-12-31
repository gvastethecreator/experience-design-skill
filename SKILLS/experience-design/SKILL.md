---
name: experience-design
description: "Work out where people get stuck in a task, what to change and how to know that it helped. Use for lost or abandoned steps, interaction choices, usability tests, and handing work to an AI. Not for a visual restyle or for ideas of new features."
metadata:
  maturity: "candidate"
  research-check: "2026-09-05"
---

# Experience Design

Answer three questions about one task: **where does it break for the person, what is the smallest change that solves it, and which result would prove us wrong?**

Do what was asked: a question gets an answer in chat, "fix it" gets the fix and its test, and a page is made only when someone else has to see it or decide. A diagnosis does not authorize changing the product, and a plan does not authorize recruiting people or collecting their data.

## 1. Walk the task

Read the code or the running product and go through the task as the person does, moment by moment, up to seven. Include what happens when it goes wrong: empty, waiting, error, half done, interrupted, coming back.

For each moment write what the person has, sees and loses, and how you know it: `code`, `browser`, `person` or `data`. The rest is a guess and is called a guess. Code shows what the product does, not what people understand.

Name the moment that costs most, and what already works and must stay.

## 2. Change that moment

- Propose the smallest change that solves it, and say what it costs and what it could make worse.
- Put the solution where the person got stuck, with what they already typed or chose.
- Compare options only when there is a real choice. Keeping things as they are is one of them.
- If an AI acts for the person, read [ai-and-agentic.md](references/ai-and-agentic.md) first.

Do not restyle the product while solving a problem of the task.

## 3. Say how you will know

Decide it before there are results:

- **Better:** the outcome the person came for, not the click you added. Count only the people who reach that moment.
- **Worse:** the harm this change could cause, with a limit that undoes it. A saved form that books the wrong date is worse than an empty one.
- **Intent:** how you will learn what they wanted, apart from what they pressed. Give them a way to say "none of these", ask one question right after, or look at what they undo later.
- **Today:** the current number, or "not counted yet". Then the first step is to count it.

With few cases say so: the page draws the margin. Never invent results, users or a percentage of improvement. [validation-and-metrics.md](references/validation-and-metrics.md) has the methods for small samples.

## 4. Make the page, if someone must see it

Read [page.md](references/page.md), write one text file and build it:

```text
python "<skill-directory>/scripts/journey.py" "<file>.md" [-o "<page>.html"]
```

| The question | The part |
|---|---|
| Where does it break? | One `# path` |
| What would change? | Two `# path`, today and with the change |
| Which option? | Up to three `# path` |
| Is every case covered? | `# states` |
| Did it help? | `# test`: people type the results and see what they mean |

Use only the parts the question needs. `error:` means that nothing was written; correct each `check:` line or say why it stays. Do not write HTML by hand.

Look at the page once in a browser, or say that you did not.

## 5. Answer

Start with the decision in one sentence. Then the moment it solves, how we will know, and what you did not see or test. "Proposed" is a good ending; "it works" needs a result.

## When you need more

| For | Read |
|---|---|
| Method, participants, neutral tasks | [framing-and-research.md](references/framing-and-research.md) |
| Structure, states, expert users, recovery | [interaction-and-information.md](references/interaction-and-information.md) |
| Text and composition | [visual-and-content.md](references/visual-and-content.md) |
| Access | [accessibility.md](references/accessibility.md) |
| Waiting and progress | [performance-and-feedback.md](references/performance-and-feedback.md) |
| What a source allows you to claim, severity | [evidence-policy.md](references/evidence-policy.md) |
| A known principle and its limits | `python "<skill-directory>/scripts/lookup.py" "recovery undo"` |

A principle explains a problem you saw. It does not prove one, and none sets a maximum number of options.
