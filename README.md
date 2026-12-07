# TRUTH LENS

**Evidence over opinion. Words over assumptions.**

[Русский](README.ru.md) | [Қазақша](README.kk.md)

Open research framework for evidence-based analysis of public discourse. We examine words, not people. We identify question coverage, topic drift, factual evidence, historical statements and financial comparisons. We do not label people liars or infer private intent.

## Architecture
48 specialist roles; independent fact-checking (10/16), historical statements (17), semantic cartography (18), financial auditing (19), final evidence reconciliation (15).

## Status
Research foundation with an opt-in [48-role panel runner](docs/runtime.md#panel-runner). MCP, web UI, automatic source acquisition and empirical validation are not implemented. See [agent contract](AGENTS.md) and [methodology](docs/methodology.md).

## Coverage evaluation
The optional Python coverage helper summarizes explicit, evidence-linked annotations. It is not an automated transcript classifier. See [the first coverage experiment](experiments/EXP-005.md). Run `python3 -m unittest discover -s tests` for the deterministic checks.

## License
[Apache License 2.0](LICENSE).

## v0.6 role expansion
Agent 20 acquires and authenticates sources. Agent 21 challenges material findings; originating agents must defend, revise or withdraw them. Agent 15 adjudicates evidence. These are specifications, not an autonomous runtime.

[Agent 22](agents/22-orbital.md) follows unresolved questions across later turns. [Agent 23](agents/23-salt.md) checks whether a proposed reading is supported by the speaker’s words.

[Agent 24: Mirror](agents/24-mirror.md) assesses the interviewer’s wording and distinguishes a proposed topic shift from where the interview actually goes.

[Agent 25: Contemporary Context](agents/25-contemporary.md) reconstructs the setting of an interview and separates what was public at recording from hindsight.

Read the [six complementary perspectives](docs/perspectives.md) and their synthetic example.

[Calibration (32)](agents/32-calibrator.md) compares independent annotations, and [Sampling audit (33)](agents/33-sampling-auditor.md) limits conclusions to the covered material.

[Language and lived context (34–40)](docs/language-and-lived-context.ru.md) separates literal meaning, cues, cultural history, wellbeing and family impact.

[Nonverbal observer (41)](agents/41-nonverbal-observer.md) records visible behavior with clip references and timecodes, not psychological judgments.

[Cross-border comparisons (42–44)](docs/cross-border.ru.md) distinguish documented views, inferred interests and conditional geopolitical scenarios.

[Argument review (45–48)](docs/argument-review.ru.md) compares sourced affirmative and opposing cases and separates benefits from harms.
