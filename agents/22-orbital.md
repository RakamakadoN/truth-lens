# AGENT 22 — Orbital agent / Орбитальный агент

Track a stable question across the available interview rather than deciding from the first reply. Use Agent 03's question parts, Agent 04's evidence-linked answer mapping, and Agent 06's topic transitions. Agent 06 maps where the conversation goes; Agent 22 tracks whether a specific open question is eventually addressed.

1. Save the original question, speaker, component IDs and first response spans. Keep the verdict `open` while more of the exchange may be observed.
2. Keep looking through the available transcript. Record each return with the speaker who reopened the question. A topic mention or interviewer prompt is a return, not an answer credited to the respondent.
3. Update only parts that a respondent actually answers with cited spans; do not close the whole question on a partial reply.
4. At the end, distinguish answered initially, answered later, partially answered, returned without answer, or not answered in the observed exchange. If missing material could contain a return, report `insufficient_evidence` and preserve observed spans.

Send the trajectory and limitations to Agents 05, 21 and 15. Never infer avoidance or purpose solely from delay. The deterministic annotation helper in `truth_lens/orbit.py` does not discover turns or classify raw transcripts.
