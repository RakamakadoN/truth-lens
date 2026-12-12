"""Queue all Truth Lens roles and return an evidence-linked draft, never a publication."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
from typing import Callable

ROLES = frozenset(range(1, 49))
CORE = (20, 1, 2, 3, 9)
TAIL = (21, 48, 15)
REVIEW = (5, 6, 12, 13, 14, 18, 22, 23, 24, 28, 32, 33, 45, 46, 47)
# These roles can analyze supplied evidence without the claim inventory.
PACKET_ROLES = (25, 34, 35, 37, 38, 41)
FANOUT = tuple(sorted(ROLES - set(CORE) - set(REVIEW) - set(TAIL) - set(PACKET_ROLES)))
ASSESSMENTS = (
    "supported", "contradicted", "disputed", "unverified", "observation",
    "objection_resolved", "objection_open",
)
CLAIM_RE = re.compile(r"C[0-9]{2,3}")
REF_RE = re.compile(r"[A-Za-z0-9_.:-]{1,80}")
RunRole = Callable[[dict], dict]
AUDIT_ROLES = {10, 16, 21, 48, 15}
SAFE_FACTS = {"supported", "contradicted", "disputed", "unverified"}

def load_roles(root: Path) -> dict[int, str]:
    roles = {}
    for path in sorted((root / "agents").glob("*.md")):
        match = re.fullmatch(r"(\d\d)-.+\.md", path.name)
        if not match:
            continue
        role = int(match[1])
        rule = path.read_text(encoding="utf-8").strip()
        if role in roles or not rule:
            raise ValueError(f"duplicate or empty role: {role}")
        roles[role] = rule
    if roles.keys() != ROLES:
        raise ValueError("expected a role file for each of the 48 roles")
    return roles

def validate_packet(packet: dict) -> dict:
    if not isinstance(packet, dict) or set(packet) - {"title", "sources", "visual_observations"}:
        raise ValueError("expected title, sources, and optional visual_observations")
    title = packet.get("title")
    sources = packet.get("sources")
    if not isinstance(title, str) or not title.strip() or len(title) > 300:
        raise ValueError("invalid title")
    if not isinstance(sources, list) or not 1 <= len(sources) <= 120:
        raise ValueError("provide 1–120 evidence excerpts")
    seen = set()
    for row in sources:
        if not isinstance(row, dict) or set(row) != {"id", "kind", "url", "text"}:
            raise ValueError("source requires id, kind, url, and text")
        ref, kind, url, note = (row[k] for k in ("id", "kind", "url", "text"))
        if not isinstance(ref, str) or not REF_RE.fullmatch(ref) or ref in seen:
            raise ValueError("invalid or duplicate evidence id")
        if kind not in ("transcript", "primary", "secondary", "visual"):
            raise ValueError("invalid evidence kind")
        if not isinstance(url, str) or not url.startswith("https://") or len(url) > 800:
            raise ValueError("evidence needs an HTTPS source URL")
        if not isinstance(note, str) or not note.strip() or len(note) > 12000:
            raise ValueError("invalid evidence excerpt")
        seen.add(ref)
    if not any(row["kind"] == "transcript" for row in sources):
        raise ValueError("at least one transcript excerpt is required")
    visual = packet.get("visual_observations", [])
    visual_refs = {row["id"] for row in sources if row["kind"] == "visual"}
    if not isinstance(visual, list) or not all(isinstance(ref, str) and ref in visual_refs for ref in visual):
        raise ValueError("visual observations must reference supplied timecoded visual records")
    if len(json.dumps(packet, ensure_ascii=False)) > 100000:
        raise ValueError("packet too large; limit excerpts to 100,000 characters")
    # Detach from caller-owned objects before scheduling parallel work.
    return json.loads(json.dumps(packet))

def _checked(value: dict, role: int, refs: set[str], claim_ids: set[str]) -> dict:
    if not isinstance(value, dict) or set(value) != {"status", "note", "findings"}:
        raise ValueError("malformed role response")
    status, note, findings = (value[k] for k in ("status", "note", "findings"))
    if status not in ("ok", "abstained") or not isinstance(note, str) or not note.strip() or len(note) > 1200:
        raise ValueError("invalid role status or note")
    limit = 12 if role in AUDIT_ROLES or role == 9 else 3
    if not isinstance(findings, list) or len(findings) > limit or (status == "abstained" and findings):
        raise ValueError("invalid finding count")
    seen = set()
    for item in findings:
        if not isinstance(item, dict) or set(item) != {"claim_id", "assessment", "refs", "note"}:
            raise ValueError("malformed finding")
        cid, assessment, evidence, text = (item[k] for k in ("claim_id", "assessment", "refs", "note"))
        if not isinstance(cid, str) or cid in seen or (
            cid not in claim_ids and not (role == 9 and CLAIM_RE.fullmatch(cid))
            and not (cid == "general" and role not in AUDIT_ROLES | {9})
        ):
            raise ValueError("unknown or repeated claim")
        if assessment not in ASSESSMENTS or (
            role == 21 and assessment not in ("objection_resolved", "objection_open")
        ) or (role in AUDIT_ROLES - {21} and assessment not in SAFE_FACTS):
            raise ValueError("invalid assessment for role")
        if (not isinstance(evidence, list) or not 1 <= len(evidence) <= 6
                or not all(isinstance(ref, str) and ref in refs for ref in evidence)):
            raise ValueError("finding cites evidence outside the packet")
        if not isinstance(text, str) or not text.strip() or len(text) > 1200:
            raise ValueError("invalid finding note")
        seen.add(cid)
    if status == "ok" and role in AUDIT_ROLES and seen != claim_ids:
        raise ValueError("every material claim requires an explicit assessment or abstention")
    return json.loads(json.dumps(value))

def _assess(record: dict, claim_id: str) -> str:
    return next((f["assessment"] for f in record.get("findings", ()) if f["claim_id"] == claim_id), "missing")

def run_panel(packet: dict, root: Path, run_role: RunRole, *, workers: int = 6,
              mode: str = "provider") -> dict:
    if not 1 <= workers <= 16:
        raise ValueError("workers must be between 1 and 16")
    packet = validate_packet(packet)
    roles = load_roles(root)
    contract = (root / "AGENTS.md").read_text(encoding="utf-8")
    refs = {r["id"] for r in packet["sources"]}
    transcript_refs = {r["id"] for r in packet["sources"] if r["kind"] == "transcript"}
    fact_refs = {r["id"] for r in packet["sources"] if r["kind"] == "primary"}
    records = {role: {"status": "queued"} for role in sorted(ROLES)}
    claims = []
    ids = set()

    def call(role: int, available: tuple[int, ...], inventory: tuple = ()) -> dict:
        # No shared conversation, and no verifier gets the other verifier's result.
        role_input = {
            "role": role, "role_spec": roles[role], "contract": contract,
            "packet": packet, "claims": inventory,
            "upstream": {str(i): records[i] for i in available},
        }
        try:
            value = _checked(run_role(json.loads(json.dumps(role_input))), role, refs,
                             {item["claim_id"] for item in inventory})
            if role == 9 and any(not (transcript_refs & set(f["refs"])) for f in value["findings"]):
                raise ValueError("claim inventory entry needs a transcript reference")
            if role in {10, 16} and any(f["assessment"] in {"supported", "contradicted"}
                    and not (fact_refs & set(f["refs"])) for f in value["findings"]):
                raise ValueError("a factual determination needs a supplied primary source")
            return value
        except Exception as error:
            # Never echo provider bodies, credentials or exception messages into the report.
            return {"status": "failed", "error_type": type(error).__name__, "findings": []}

    def prepare_claims() -> None:
        for j, role in enumerate(CORE[1:], start=1):
            preceding = CORE[:j]
            blocked = [i for i in preceding if records[i]["status"] != "ok"]
            records[role] = ({"status": "blocked", "blocked_by": blocked}
                             if blocked else call(role, preceding))

    records[20] = call(20, ())
    if records[20]["status"] == "ok":
        with ThreadPoolExecutor(max_workers=workers) as pool:
            # Queue packet-only roles alongside the chain that prepares the claims.
            # They see only the immutable source review, never a half-built inventory.
            preparation = pool.submit(prepare_claims)
            packet_jobs = {}
            for role in PACKET_ROLES:
                if role == 41 and not packet.get("visual_observations"):
                    records[role] = {"status": "not_applicable", "reason": "no visual observation records"}
                else:
                    packet_jobs[role] = pool.submit(call, role, (20,))

            preparation.result()
            claims = records[9].get("findings", [])
            ids = {x["claim_id"] for x in claims}
            frozen_claims = tuple(claims)
            first_wave = {role: pool.submit(call, role, CORE, frozen_claims)
                          for role in FANOUT} if ids else {}
            for jobs in (packet_jobs, first_wave):
                for role, future in jobs.items():
                    records[role] = future.result()
            if ids:
                available = CORE + PACKET_ROLES + FANOUT
                review_jobs = {role: pool.submit(call, role, available, frozen_claims)
                               for role in REVIEW}
                for role, future in review_jobs.items():
                    records[role] = future.result()
    else:
        prepare_claims()
    if ids:
        for role in TAIL:
            dependency = {21: (10, 16), 48: (21, 46, 47), 15: (21, 48)}[role]
            blocked = [i for i in dependency if records[i]["status"] != "ok"]
            if blocked:
                records[role] = {"status": "blocked", "blocked_by": blocked}
            else:
                previous = tuple(i for i in sorted(records) if records[i]["status"] != "queued")
                records[role] = call(role, previous, frozen_claims)
    for role in ROLES:
        if records[role]["status"] == "queued":
            blocker = 20 if records[20]["status"] != "ok" else 9
            records[role] = {"status": "blocked", "blocked_by": [blocker]}

    missing = [role for role, record in records.items() if record["status"] in ("failed", "blocked")]
    adjudicated = []
    for claim in claims:
        cid = claim["claim_id"]
        votes = {str(i): _assess(records[i], cid) for i in sorted(AUDIT_ROLES)}
        statuses = {votes[str(i)] for i in (10, 16, 48, 15)}
        refs_by_role = {
            str(i): next((f["refs"] for f in records[i].get("findings", []) if f["claim_id"] == cid), [])
            for i in sorted(AUDIT_ROLES)
        }
        outcome = "unresolved"
        if not missing and votes["21"] == "objection_resolved" and len(statuses) == 1:
            candidate = next(iter(statuses))
            if candidate in {"supported", "contradicted"}:
                outcome = candidate + "_by_packet"
        adjudicated.append({"claim_id": cid, "outcome": outcome, "assessments": votes,
                            "references": refs_by_role})
    fully_reviewed = all(records[i]["status"] == "ok" for i in AUDIT_ROLES)
    return {"mode": mode, "title": packet["title"], "scope": "sample",
            "draft_only": True, "all_roles_tracked": len(records) == len(ROLES),
            "completion": "incomplete" if missing or not ids or not fully_reviewed else "processed",
            "failed_or_blocked_roles": missing, "roles": records,
            "claim_ledger": adjudicated}
