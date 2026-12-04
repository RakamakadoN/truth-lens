# Methodology
Source integrity → question reconstruction → discourse analysis → independent evidence checks → adversarial review → final verification. Every finding links to source spans. Fact status is separate from relevance and historical consistency. Missing evidence is not falsity. STM is ordinal and uncalibrated. Financial comparisons require matching dates, geography, units, tax treatment and specifications. No personal truth score. Validate with independent human annotations before claiming accuracy.

## Mandatory challenge gate
Agent 20 records source coverage before analysis. Agent 21 challenges material findings before publication. Preserve objections, evidence, responses, revisions and unresolved limitations. Default three rounds. Agent 15 withholds unsupported conclusions; survival is not proof of absolute truth.

## v0.6.1 — pilot-derived safeguards
TL-028–034: separate evidence vintages, inflation rates and price levels, trade deficits and losses; verify denominators, periods and units; reopen findings on new evidence; distinguish explicit uncertainty from evasion and directness from completeness; prohibit generalizing selected episodes to a whole interview. Agent 21 must challenge sampling, visual encodings and calculation assumptions. See ../experiments/EXP-004.md. These are specification requirements, not validated runtime behavior.

## Component coverage — premise disputes and omissions

Break a compound question into separately answerable parts before assessing coverage. For each part, distinguish a direct answer, a premise dispute, explicit uncertainty, explicit refusal, omitted and unobserved. Cite a response span for a positive annotation. Mark a part omitted only after observing the complete relevant response; missing footage or transcript text is unobserved. A dispute does not on its own verify the premise as false. Refusal or uncertainty can be explicit without supplying the requested content. For the coverage summary, retain any separate omissions; do not treat a disputed premise as automatically full coverage or evasion. The optional deterministic helper operates on explicit annotations, not raw transcripts. See [EXP-005](../experiments/EXP-005.md).

A short negative or frequency reply can answer the narrow question that licenses it without settling a neighboring broader characterization. If the narrower formulation may instead restate the broader question, preserve that ambiguity rather than recording a definite omission. A subsequent reason for a group-level remark is neither an answer about the individual's own traits nor independent evidence about the group. See [EXP-028](../experiments/EXP-028.md).

## Returns and interpretation pressure
Keep the original question components stable across later turns and separate a return from a substantive answer. Preserve incomplete source windows. Compare proposed meanings to the speaker’s actual words and qualifications, including any later clarification. Treat a challenged reading as distinct from a fact check. See [Agent 22](../agents/22-orbital.md) and [Agent 23](../agents/23-salt.md).

A same-topic interviewer aside is not a topic change or reopening. A later substantive reply can resolve a question without a return across topics. Keep a separate supporting span for each resolved part. See [EXP-006](../experiments/EXP-006.md).

## Interviewer-side review
[Mirror (24)](../agents/24-mirror.md) separates observable question framing, premise support, proposed steering and actual uptake. A hard question and a topic change are not by themselves manipulation. Record wording, counter-reading and locally supported direction before review.

## Time and place
[Contemporary Context (25)](../agents/25-contemporary.md) records an interview’s recording window, timezone and relevant geography. Separate events that occurred from contemporaneously available information and later revisions. Distinguish direct references from contextual relevance; neither proves intent by itself. If a provisional release and a final report cover the same events, assign distinct evidence records and availability windows to the particular findings being used. A dated transcript may document relative order on the same day without establishing an exact release hour; do not fabricate one. A later release does not supply an earlier commitment. See [EXP-027](../experiments/EXP-027.md).

## Complementary perspectives
[Agents 26–31](perspectives.md) share the same evidence and examine different questions. Assess their claims by evidence and counterexamples, not agreement or social authority.

## Calibration and sampling
Compare independent, same-rubric labels on identical units; disclose paired and missing counts and retain disagreements. Audit question selection separately from how fully each individual question was answered. A partial sample cannot support whole-interview claims. The checks are structural; there is no validated human agreement estimate yet.

## Answer-proof protocol
[Answer proof](answer-proof.ru.md) requires paired quotes, exact requested and supplied targets, a named gap, and the observation-window check for a material mismatch. A shared topic is not the same as the requested answer. Practical details are mandatory only where the question calls for them.

Match the kind of answer requested as well as the subject. A forecast for a metric does not state what outcome the speaker prefers, and wanting a related outcome does not necessarily answer a preference about the named metric. Preserve both remarks and recheck for a direct answer after follow-up. See [EXP-029](../experiments/EXP-029.md).

## Language and lived context
The [seven additional lenses](language-and-lived-context.ru.md) start with the exact wording and distinguish textual cues from hypotheses, shared history from particular experiences, and announced measures from verified effects on wellbeing and families.

## Speaker attribution on answer spans

An interviewer’s scope clarification or suggested answer is not evidence that the respondent answered. For a source with known speakers, annotate the respondent identity and assign each reply and resolving excerpt to its observed speaker. In the optional speaker-checked path, an unassigned reply or a reply attributed to someone else cannot establish coverage. Keep scope, attribution and factual verification separate; the validator checks the submitted labels, not the transcript or audio itself. See [EXP-017](../experiments/EXP-017.md).

When a speaker-checked prior reference is offered as the respondent’s own reaffirmed position, require the exact same-scope antecedent to carry that respondent’s label too. Another person’s words can provide context, but cannot establish the respondent’s earlier position. A current endorsement, if explicit, needs its own answer span. See [EXP-018](../experiments/EXP-018.md).

When using transcript excerpt positions for the current exchange, supply positive increasing ordinals for question, reply spans, any clarification question and the resolving excerpt. Text earlier in the source is context, not a later resolution. An ordinal is not a timecode and does not validate a same-turn label or semantic coverage. Keep external prior and framing excerpts outside this order check. See [EXP-019](../experiments/EXP-019.md).

A same-turn resolution needs two separately cited observations: the initial reply (such as an uncertainty or refusal) and the responsive excerpt within that turn. A lone responsive excerpt can be annotated directly when its provenance and scope are known; it does not show a change within the reply. A source gap remains insufficient. An answer that offers a hypothesis is not independent evidence that the hypothesis is true. See [EXP-020](../experiments/EXP-020.md).

A later excerpt by the same person can still refer to a related but different component. Explicitly mark that excerpt as related context; it remains citable but does not override uncertainty, an incomplete observation window or a clarification. The scope label is a human judgment about the exact claim or question, not a match on shared keywords. See [EXP-021](../experiments/EXP-021.md).
