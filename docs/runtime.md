# Runtime prototype

The first executable component is a deterministic structural publication gate in `truth_lens/gate.py`. It rejects missing evidence references, absent critical reviews, invalid review metadata and non-surviving findings. Revised findings require a new review record. This is not factual verification: references, reviewer identity and adjudication are not authenticated. The gate itself does not call models, run agents, retrieve sources or expose an MCP transport.

Run `python -m unittest discover -s tests` from the repository root.

Mirror’s helper validates interviewer-question annotations. The publication gate still requires critical review; neither helper detects provocation automatically.

The contemporary-context helper compares explicit date windows and location evidence. It performs no live research and does not measure causal influence.

The perspective helper checks explicit annotations and separates observations, hypotheses and scenarios. It does not orchestrate models or generate audience simulations.

Calibration and sampling helpers operate on supplied annotations. A finding explicitly scoped to the interview requires a matching complete sampling audit; the gate does not authenticate reviewers, detect the scope of free text or verify the question inventory.

The nonverbal-observation helper checks manual annotations for known feature labels, visibility, timecodes and edition linkage. It does not read video frames or perform biometric or emotion analysis.

The cross-border helper checks explicit actor positions, missing views, alternative hypotheses and scenario inputs. It neither searches for sources nor scores countries or predicts state actions.

Argument review checks explicit affirmative and opposing evidence cards, and keeps sourced observations, claims and conditional impacts separate. It does not determine liability or impersonate the people involved.


## Panel runner

The opt-in CLI loads the current 48 role cards from `agents/` and runs a fresh job for each applicable role.

1. Source inventory (#20) is the shared gate. As soon as it succeeds, the packet-only roles (#25, #34, #35, #37, #38, and #41 when visual notes are present) are queued alongside transcript/speaker/question preparation (#1–3) and claim inventory (#9). Packet-only roles get the supplied evidence and source review, not a partial claim list; they still run on an evidence packet with no material factual claims.
2. Claim-dependent specialists are queued after inventory, followed by cross-reviews using both specialist groups’ output. #10 and #16 get the same frozen input and never receive each other's findings in their individual calls. The `--workers` limit applies across the parallel jobs; one worker runs serially.
3. #21 records objections, #48 compares opposing evidence, #15 reconciles. A missing, blocked or failed role keeps factual determinations open. A disagreement or unresolved objection remains visible, not averaged out. The review does not auto-rewrite or publish.

```sh
python -m truth_lens.panel examples/panel-packet.json --dry-run
python -m truth_lens.panel packet.json --live-openai --model "$OPENAI_MODEL" --workers 6 --output panel-result.json
python -m unittest discover -s tests
```

`--dry-run` exercises scheduling only, with synthetic responses. Live mode sends the packet and relevant upstream notes to the OpenAI Responses API, requires an environment `OPENAI_API_KEY` and an explicitly selected model supporting Structured Outputs, and incurs API charges. The runner does not send API keys in prompts, reuse provider conversations, or automatically fall back to a fixture; temporary HTTP failures may be retried. It can make up to 48 initial calls. Increase concurrency only if your provider rate limits allow it. An existing output file is not overwritten.

Prepare `packet.json` as shown in the synthetic example: a title and stable evidence IDs with kind, HTTPS source URL and excerpt. Mark independent primary records separately from the transcript. Include both sides' strongest documents when the claim is disputed. For visual review, supply timecoded observations identified by `visual_observations`; the runner does not read a video itself. With no visual records #41 is explicitly not applicable. Provider calls do not browse or validate source URLs, and independent calls are not independent source discovery. The runtime caps the material claim inventory at 12 and checks citations against the input packet, not against the live source.

Output is **always a draft for the supplied sample**. The claim ledger preserves preliminary assessments, evidence IDs and unresolved items. A `supported_by_packet` result means both verifier calls and the two adjudication calls agreed and the critic reported no outstanding objection in this packet; it does not authenticate the source or prove correctness. Full-interview coverage still requires a complete question inventory and the separate publication gate. No personal truth scores, no automatic publication, and no chat integration. CLI exit 2 on incomplete execution preserves the report for diagnosis.
