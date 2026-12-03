"""Summarize two submitted annotations without establishing correctness."""

from collections import Counter
from dataclasses import dataclass


@dataclass(frozen=True)
class LabelBatch:
    reviewer: str
    rubric: str
    labels: tuple[tuple[str, str], ...]


@dataclass(frozen=True)
class CalibrationReport:
    assigned: int
    paired: int
    agreed: int
    disagreements: tuple[tuple[str, str, str], ...]
    unpaired: tuple[str, ...]
    confusion: tuple[tuple[str, str, int], ...]

    @property
    def agreement_rate(self) -> float | None:
        return self.agreed / self.paired if self.paired else None


def compare_labels(
    units: tuple[str, ...], allowed_labels: tuple[str, ...],
    left: LabelBatch, right: LabelBatch,
) -> CalibrationReport:
    """Use only paired judgments in the agreement rate; preserve omitted units."""
    if not all(r.reviewer.strip() for r in (left, right)) or left.reviewer.strip() == right.reviewer.strip():
        raise ValueError("two distinct reviewer IDs required")
    if not left.rubric.strip() or left.rubric != right.rubric:
        raise ValueError("batches must use the same registered rubric version")
    if len(set(units)) != len(units) or any(not ident.strip() for ident in units):
        raise ValueError("unit inventory needs unique nonempty IDs")
    if not allowed_labels or len(set(allowed_labels)) != len(allowed_labels) or any(
        not label.strip() for label in allowed_labels
    ):
        raise ValueError("register distinct nonempty labels")
    assigned = set(units)
    registered = set(allowed_labels)
    parsed = []
    for batch in (left, right):
        lookup = {}
        for ident, label in batch.labels:
            if ident not in assigned or ident in lookup:
                raise ValueError("duplicate or unassigned unit")
            if label not in registered:
                raise ValueError("unregistered label")
            lookup[ident] = label
        parsed.append(lookup)
    a, b = parsed
    paired = tuple(ident for ident in units if ident in a and ident in b)
    confusion = Counter((a[ident], b[ident]) for ident in paired)
    return CalibrationReport(
        assigned=len(units),
        paired=len(paired),
        agreed=sum(a[ident] == b[ident] for ident in paired),
        disagreements=tuple((ident, a[ident], b[ident]) for ident in paired if a[ident] != b[ident]),
        unpaired=tuple(ident for ident in units if ident not in a or ident not in b),
        confusion=tuple((x, y, count) for (x, y), count in sorted(confusion.items())),
    )
