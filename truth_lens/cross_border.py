"""Validate explicitly annotated country perspectives, not inferred state intent."""

from dataclasses import dataclass
from typing import Literal

Basis = Literal["documented", "inferred", "unknown"]
ResponseCoverage = Literal["not_assessed", "on_record", "source_gap", "not_asked"]
CROSS_BORDER_AGENTS = frozenset({42, 43, 44})


@dataclass(frozen=True)
class CountryView:
    country: str
    actor: str
    basis: Basis
    statement: str = ""
    evidence: tuple[str, ...] = ()
    alternative: str = ""
    check: str = ""
    response_coverage: ResponseCoverage = "not_assessed"
    exchange_ref: str = ""


@dataclass(frozen=True)
class Scenario:
    baseline: str
    trigger: str
    mechanism: str
    indicator: str


@dataclass(frozen=True)
class CrossBorderReview:
    agent: int
    issue: str
    period: str
    positions: tuple[CountryView, ...]
    scenario: Scenario | None = None

    @property
    def evidence_refs(self) -> frozenset[str]:
        return frozenset(s for row in self.positions for s in (*row.evidence, row.exchange_ref) if s.strip())


def cross_border_errors(review: CrossBorderReview) -> list[str]:
    errors = []
    if review.agent not in CROSS_BORDER_AGENTS:
        errors.append("unknown cross-border role")
    if not review.issue.strip() or not review.period.strip():
        errors.append("specific issue and comparison period are required")
    if not review.positions:
        errors.append("name relevant actors and note missing perspectives")
    countries = {row.country.strip().casefold() for row in review.positions if row.country.strip()}
    if review.agent in {42, 44} and len(countries) < 2:
        errors.append("cross-border comparison needs at least two relevant countries")
    for row in review.positions:
        if not row.country.strip() or not row.actor.strip():
            errors.append("country and specific source actor are required")
        if row.basis not in {"documented", "inferred", "unknown"}:
            errors.append("unknown source basis")
        elif row.basis == "unknown":
            if row.statement.strip():
                errors.append("do not assign a claim to an undocumented position")
        else:
            if not row.statement.strip() or not any(s.strip() for s in row.evidence):
                errors.append("documented and inferred entries need a statement and source")
            if row.basis == "inferred" and not (row.alternative.strip() and row.check.strip()):
                errors.append("inferences need an alternative and a way to check it")
        if row.response_coverage not in {"not_assessed", "on_record", "source_gap", "not_asked"}:
            errors.append("unknown coverage for the exchange")
        elif row.response_coverage != "not_assessed" and not row.exchange_ref.strip():
            errors.append("cite the reply, source gap or original question for exchange coverage")
        elif row.response_coverage == "on_record" and row.exchange_ref not in row.evidence:
            errors.append("on-record response must cite the actual reply in the evidence")
    if review.scenario is not None:
        s = review.scenario
        if review.agent != 44:
            errors.append("use the geopolitics role for a cross-border scenario")
        elif not all(value.strip() for value in (s.baseline, s.trigger, s.mechanism, s.indicator)):
            errors.append("scenario requires baseline, trigger, mechanism and observable check")
    return errors
