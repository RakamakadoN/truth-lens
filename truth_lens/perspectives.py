"""Check annotated perspectives. Does not impersonate audiences or predict outcomes."""

from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal

PERSPECTIVES = MappingProxyType({
    26: "policy_practitioner",
    27: "everyday_viewer",
    28: "critical_analyst",
    29: "political_scientist",
    30: "defense_and_civil_protection",
    31: "consequences",
})
INTERPRETIVE_PERSPECTIVES = MappingProxyType({
    34: "linguist",
    35: "philologist",
    36: "implied_meaning",
    37: "subtle_cues",
    38: "historical_and_cultural_context",
    39: "wellbeing",
    40: "family_and_care",
})
Kind = Literal["observation", "open_question", "hypothesis", "scenario"]


@dataclass(frozen=True)
class Perspective:
    agent: int
    kind: Kind
    text: str
    evidence: tuple[str, ...]
    assumptions: tuple[str, ...] = ()
    alternative: str = ""
    verification: str = ""
    affected: str = ""
    horizon: str = ""
    mechanism: str = ""
    excerpt: str = ""
    language: str = ""
    scope: str = ""
    context_evidence: tuple[str, ...] = ()


def perspective_errors(record: Perspective) -> list[str]:
    errors = []
    if record.agent not in PERSPECTIVES and record.agent not in INTERPRETIVE_PERSPECTIVES:
        errors.append("unknown perspective")
    if not record.text.strip() or not any(s.strip() for s in record.evidence):
        errors.append("finding and source reference are required")
    if record.kind not in {"observation", "open_question", "hypothesis", "scenario"}:
        errors.append("unknown perspective record type")
    if record.kind in {"hypothesis", "scenario"}:
        if not any(s.strip() for s in record.assumptions):
            errors.append("state the assumptions")
        if not record.alternative.strip() or not record.verification.strip():
            errors.append("state the alternative and a way to check it")
    if record.kind == "observation" and record.assumptions:
        errors.append("do not attach assumptions as observed evidence")
    if record.agent in {31, 39, 40} and record.kind in {"hypothesis", "scenario"}:
        if not all(s.strip() for s in (record.affected, record.horizon, record.mechanism)):
            errors.append("name the affected group, timeframe and possible mechanism")
    if record.agent in {34, 35} and record.kind in {"observation", "hypothesis"}:
        if not all(s.strip() for s in (record.excerpt, record.language, record.scope)):
            errors.append("language readings need original wording, language and context")
    if record.agent in {36, 37}:
        if record.kind not in {"hypothesis", "open_question"}:
            errors.append("a reading of subtext or cues must remain a hypothesis or open question")
        if record.kind == "hypothesis" and not (record.excerpt.strip() and record.scope.strip()):
            errors.append("quote the wording and identify its context")
    if record.agent == 38 and record.kind in {"observation", "hypothesis"}:
        refs = {r.strip() for r in record.context_evidence if r.strip()}
        if not record.scope.strip() or len(refs) < 2:
            errors.append("situate the community and period and cite multiple context references")
    if record.agent in {39, 40} and record.kind in {"hypothesis", "scenario"} and not record.scope.strip():
        errors.append("bound the wellbeing or family claim to a documented setting")
    return errors
