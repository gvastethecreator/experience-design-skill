# UX validation and measurement

## Choose the right level

**Code:** implementation test or static rule. **Browser:** controls and transitions executed in an environment. **Render:** appearance in a declared viewport/state. **Participants:** understanding and observed behavior in a described sample. **Analytics/experiment:** instrumented metrics with an explicit comparison design.

None automatically absorbs the others. A Playwright test that walks through a flow does not prove that a person will discover it. An aesthetic preference does not prove productivity. One observed error does not justify extrapolating prevalence to the whole population.

## Goal, signal, metric

Use RES-HEART to guide the choice, not to force measuring all its dimensions. Our own example: goal “export the correct selection”; signal “the file matches the chosen items”; metric “share of tasks completed without an incorrect export”. Add a work-loss guardrail and a confidence/understanding measure when relevant.

Prefer outcome metrics: correct task, errors, help, justified abandonment, recovery, time to value, and perceived effort. Return or conversion can be relevant, but they must not reward compulsion, hidden costs, or defective consent. Fewer clicks is not success if errors increase.

## Small-sample instruments

Use these when a study runs with real participants. Report the raw counts next to every derived number.

| Measure | How to compute | Read it as | Source |
|---|---|---|---|
| Completion rate | Adjusted-Wald interval: `p̂ = (x + z²/2) / (n + z²)` with `z = 1.96` for 95%, then the Wald interval around `p̂`. Use it below about 150 participants; 0/n and n/n need a one-sided interval | "7 of 8 completed (95% CI about 51–100%)" says more than "88%" | MU-WALD |
| Task time | Geometric mean of successful attempts (mean of `ln t`, then `exp`) below 25 participants; median above | Skewed times make the arithmetic mean overstate the typical user | MU-TIMES |
| Perceived ease per task | SEQ: "Overall, how difficult or easy was the task to complete?" on a 7-point scale right after each attempt; ask why for scores under 5 | Averages sit near 5.5; compare tasks or versions, not against an absolute pass mark | MU-SEQ |
| Perceived usability per product | SUS: 10 items, 5 points. Odd items `response − 1`, even items `5 − response`, sum × 2.5 → 0–100 | 68 is the cross-study mean (a percentile benchmark, not 68%); a score is not a task-success measure | MU-SUS |
| Problem discovery | Expected share found with `n` users: `1 − (1 − L)ⁿ`; `L = 0.31` was a cross-project average, giving about 85% at 5 users | Only for comparable users doing similar tasks; run 3–5 per distinct user group per round and iterate. It never estimates how many users hit a problem | NN-FIVE |

Without real participants, these instruments stay planned in the protocol; agent walkthroughs do not produce SEQ, SUS, or completion rates.

## Comparison protocol

Fix the question, population, unit of analysis, baseline, variants, method, primary variable, guardrails, and decision criterion before observing results. Keep the task and data equivalent. Counterbalance the order when learning matters. Record exclusions, failures, help, and device conditions.

An A/B test needs reliable instrumentation, appropriate assignment, and sample/precision planning according to the effect of interest and the traffic. Do not invent a universal size. Avoid stopping at the first favorable result. If there is not enough evidence, report the uncertainty; “not significant” does not mean “they are equal”.

Without traffic or budget, a qualitative test can resolve ambiguities and detect harm. Do not turn it into a commercial improvement percentage. If participants are missing, leave the protocol prepared and the result unmeasured.

## AI experience

Measure not only acceptance but also incorrect acceptance, corrections, the ability to detect limits, and recovery of control. Segment by knowledge and risk when appropriate. A more convincing AI can increase satisfaction while worsening decisions; verify both.

## Tests of the skill itself

Distinguish three questions: does it activate where it should? Does it follow a good process? Does it improve results at a reasonable cost? Static fixtures only describe cases. For effectiveness, compare the same model/configuration/task/permissions, with and without the skill, in clean contexts. Keep outputs and traces; evaluate without showing the judge which one is the candidate. Do not include expected answers in the executor's context.

Use core cases, variations, edge cases, and holdout. Record quality, errors, undue scope, time, tokens, and human usefulness. A gain that triples the cost is a tradeoff, not a free success. Do not declare an improvement until that comparison runs. See the maintenance protocol and `evals/evals.json`.
