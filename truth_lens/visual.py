"""Validate timecoded annotations of visible behavior, not a video classifier."""

from dataclasses import dataclass
from typing import Literal

Category = Literal["face", "head", "hands", "posture", "body"]
Visibility = Literal["visible", "occluded", "offscreen", "unclear"]
_FEATURES = {
    "face": {"brow_raise", "brow_lower", "visible_smile", "lip_press", "blink"},
    "head": {"head_turn", "head_tilt", "head_nod"},
    "hands": {"hand_raise", "hand_sweep", "hand_point", "palms_visible"},
    "posture": {"arms_crossed", "arms_at_sides", "hands_resting", "torso_forward", "torso_back"},
    "body": {"shifts_weight", "leans_forward", "leans_back", "steps_sideways"},
}
_STILL = {"visible_smile", "lip_press", "palms_visible", *_FEATURES["posture"]}


@dataclass(frozen=True)
class VisualObservation:
    source_id: str
    shot_id: str
    evidence_ref: str
    subject_id: str
    start_ms: int
    end_ms: int
    category: Category
    feature: str
    visibility: Visibility = "visible"
    crosses_cut: bool = False


def visual_errors(record: VisualObservation) -> list[str]:
    errors = []
    if not all(s.strip() for s in (
        record.source_id, record.shot_id, record.evidence_ref, record.subject_id,
    )):
        errors.append("edition, shot, evidence reference and subject are required")
    valid_time = (
        type(record.start_ms) is int and type(record.end_ms) is int
        and 0 <= record.start_ms <= record.end_ms
    )
    if not valid_time:
        errors.append("invalid timecode interval")
    if record.visibility not in {"visible", "occluded", "offscreen", "unclear"}:
        errors.append("unknown visibility")
    allowed = _FEATURES.get(record.category)
    if allowed is None:
        errors.append("unknown visual category")
    elif record.feature == "unknown":
        if record.visibility == "visible":
            errors.append("record why the feature could not be annotated")
    elif record.feature not in allowed:
        errors.append("describe a visible feature rather than a mental-state label")
    else:
        if record.visibility != "visible":
            errors.append("do not assert a feature that cannot be observed")
        if record.crosses_cut:
            errors.append("split visual observations at edit boundaries")
        if valid_time and record.feature not in _STILL and record.start_ms == record.end_ms:
            errors.append("a motion needs a visible time interval")
    return errors
