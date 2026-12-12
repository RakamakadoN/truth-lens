import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import patch

from truth_lens.orchestrator import AUDIT_ROLES, load_roles, run_panel, validate_packet
from truth_lens.panel import dry_runner, main, openai_runner

ROOT = Path(__file__).resolve().parents[1]
PACKET = ROOT / "examples" / "panel-packet.json"

def item(cid, assessment, refs):
    return {"claim_id": cid, "assessment": assessment, "refs": refs, "note": "Synthetic evidence"}

def stub(entry):
    role = entry["role"]
    assessment = "objection_resolved" if role == 21 else "supported"
    if role == 9:
        findings = [item("C01", "observation", ["a01"])]
    elif role in AUDIT_ROLES:
        findings = [item("C01", assessment, ["s01"])]
    else:
        findings = []
    return {"status": "ok", "note": "Mock", "findings": findings}

class PanelTests(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads(PACKET.read_text(encoding="utf-8"))

    def test_every_role_and_context_order(self):
        calls = {}
        def record(entry):
            calls[entry["role"]] = set(entry["upstream"])
            return stub(entry)
        report = run_panel(self.packet, ROOT, record)
        self.assertEqual(set(load_roles(ROOT)), set(range(1, 49)))
        self.assertEqual(set(report["roles"]), set(range(1, 49)))
        self.assertEqual(set(calls), set(range(1, 49)) - {41})
        self.assertEqual(report["roles"][41]["status"], "not_applicable")
        self.assertEqual(calls[20], set())
        self.assertEqual(calls[10], calls[16])
        self.assertTrue({"9", "20"} <= calls[10])
        self.assertFalse({"10", "16"} & calls[10])
        self.assertTrue({"4", "10", "16"} <= calls[13])
        self.assertTrue({"21", "46", "47"} <= calls[48])
        self.assertTrue({"21", "48"} <= calls[15])
        self.assertEqual(report["claim_ledger"][0]["outcome"], "supported_by_packet")
        self.assertEqual(report["scope"], "sample")
        self.assertTrue(report["draft_only"])

    def test_verifiers_run_concurrently(self):
        meet = threading.Barrier(2, timeout=4)
        def run(entry):
            if entry["role"] in (10, 16):
                meet.wait()
            return stub(entry)
        report = run_panel(self.packet, ROOT, run, workers=6)
        self.assertEqual(report["completion"], "processed")

    def test_packet_roles_start_before_claim_inventory_finishes(self):
        opened = threading.Event()

        def run(entry):
            if entry["role"] == 9 and not opened.wait(2):
                raise RuntimeError("independent role was not started")
            if entry["role"] == 34:
                self.assertEqual(set(entry["upstream"]), {"20"})
                self.assertEqual(entry["claims"], [])
                opened.set()
            return stub(entry)

        report = run_panel(self.packet, ROOT, run, workers=4)
        self.assertTrue(opened.is_set())
        self.assertEqual(report["completion"], "processed")

    def test_no_factual_claims_does_not_suppress_packet_roles(self):
        def run(entry):
            if entry["role"] == 9:
                return {"status": "ok", "note": "No factual claims", "findings": []}
            return stub(entry)

        report = run_panel(self.packet, ROOT, run)
        self.assertEqual(report["completion"], "incomplete")
        self.assertEqual(report["claim_ledger"], [])
        self.assertEqual(report["roles"][41]["status"], "not_applicable")
        self.assertEqual(report["roles"][34]["status"], "ok")
        self.assertEqual(report["roles"][10]["status"], "blocked")
        self.assertEqual(report["roles"][15]["status"], "blocked")

    def test_single_worker_still_completes_panel(self):
        report = run_panel(self.packet, ROOT, stub, workers=1)
        self.assertEqual(report["completion"], "processed")

    def test_visual_role_with_annotated_source(self):
        self.packet["sources"].append({"id": "v01", "kind": "visual", "url": "https://example.org/x",
                                       "text": "00:10–00:12 host and guest are visible."})
        self.packet["visual_observations"] = ["v01"]
        report = run_panel(self.packet, ROOT, stub)
        self.assertEqual(report["roles"][41]["status"], "ok")

    def test_failure_closes_gate_and_does_not_leak_secret(self):
        def run(entry):
            if entry["role"] == 16:
                raise RuntimeError("private-provider-key")
            return stub(entry)
        report = run_panel(self.packet, ROOT, run)
        self.assertEqual(report["completion"], "incomplete")
        self.assertEqual(report["roles"][16]["status"], "failed")
        self.assertEqual(report["roles"][21]["status"], "blocked")
        self.assertEqual(report["roles"][15]["status"], "blocked")
        self.assertEqual(report["claim_ledger"][0]["outcome"], "unresolved")
        self.assertNotIn("private-provider-key", json.dumps(report))

    def test_disagreement_and_unresolved_challenge_stay_open(self):
        for role, assessment in ((16, "contradicted"), (21, "objection_open")):
            def run(entry):
                value = stub(entry)
                if entry["role"] == role:
                    value["findings"][0]["assessment"] = assessment
                return value
            with self.subTest(role=role):
                report = run_panel(self.packet, ROOT, run)
                self.assertEqual(report["claim_ledger"][0]["outcome"], "unresolved")

    def test_rejects_invented_citations_and_transcript_only_as_fact_proof(self):
        for ref in ("made-up", "q01"):
            def run(entry):
                value = stub(entry)
                if entry["role"] == 10:
                    value["findings"][0]["refs"] = [ref]
                return value
            with self.subTest(ref=ref):
                report = run_panel(self.packet, ROOT, run)
                self.assertEqual(report["roles"][10]["status"], "failed")
                self.assertEqual(report["claim_ledger"][0]["outcome"], "unresolved")

    def test_missing_claim_never_silently_ignored(self):
        def run(entry):
            value = stub(entry)
            if entry["role"] == 16:
                value["findings"] = []
            return value
        report = run_panel(self.packet, ROOT, run)
        self.assertEqual(report["roles"][16]["status"], "failed")

    def test_source_failure_blocks_rest(self):
        calls = []
        def run(entry):
            calls.append(entry["role"])
            raise RuntimeError
        report = run_panel(self.packet, ROOT, run)
        self.assertEqual(calls, [20])
        self.assertEqual(report["roles"][15]["status"], "blocked")
        self.assertEqual(len(report["roles"]), 48)

    def test_packet_requires_real_ref_to_visual_input_and_unique_labels(self):
        self.packet["visual_observations"] = ["a01"]
        with self.assertRaises(ValueError):
            validate_packet(self.packet)
        self.packet.pop("visual_observations")
        self.packet["sources"].append(self.packet["sources"][0])
        with self.assertRaises(ValueError):
            validate_packet(self.packet)

    def test_dry_run_is_explicit_and_never_certifies(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder) / "output.json"
            self.assertEqual(main([str(PACKET), "--dry-run", "--output", str(dest)]), 0)
            report = json.loads(dest.read_text())
            self.assertEqual(report["mode"], "dry_run")
            self.assertEqual(report["claim_ledger"][0]["outcome"], "unresolved")
            self.assertEqual(len(report["roles"]), 48)

    def test_live_mode_cannot_run_without_key_and_model(self):
        with patch.dict("os.environ", {}, clear=True), patch("sys.stderr", new_callable=io.StringIO):
            with self.assertRaises(SystemExit) as result:
                main([str(PACKET), "--live-openai"])
        self.assertEqual(result.exception.code, 2)

    def test_provider_wire_without_network(self):
        expected = {"status": "abstained", "note": "Synthetic", "findings": []}
        response = {"status": "completed", "output": [
            {"type": "reasoning"},
            {"type": "message", "content": [{"type": "output_text", "text": json.dumps(expected)}]},
        ]}
        with patch("truth_lens.panel.urlopen", return_value=io.BytesIO(json.dumps(response).encode())) as call:
            got = openai_runner("test-model", "test-key")(
                {"role": 10, "contract": "contract", "role_spec": "role", "packet": self.packet,
                 "upstream": {}, "claims": []})
        self.assertEqual(got, expected)
        req = call.call_args.args[0]
        body = json.loads(req.data)
        self.assertFalse(body["store"])
        self.assertNotIn("previous_response_id", body)
        self.assertNotIn("tools", body)
        self.assertEqual(body["text"]["format"]["type"], "json_schema")
        self.assertEqual(body["model"], "test-model")
        self.assertNotIn("test-key", body["input"])
