# Runtime prototype

The first executable component is a deterministic structural publication gate in `truth_lens/gate.py`. It rejects missing evidence references, absent critical reviews, invalid review metadata and non-surviving findings. Revised findings require a new review record. This is not factual verification: references, reviewer identity and adjudication are not authenticated. No model calls, independent agent execution, source retrieval or MCP transport are implemented yet.

Run `python -m unittest discover -s tests` from the repository root.

Mirror’s helper validates interviewer-question annotations. The publication gate still requires critical review; neither helper detects provocation automatically.

The contemporary-context helper compares explicit date windows and location evidence. It performs no live research and does not measure causal influence.

The perspective helper checks explicit annotations and separates observations, hypotheses and scenarios. It does not orchestrate models or generate audience simulations.

Calibration and sampling helpers operate on supplied annotations. A finding explicitly scoped to the interview requires a matching complete sampling audit; the gate does not authenticate reviewers, detect the scope of free text or verify the question inventory.

The nonverbal-observation helper checks manual annotations for known feature labels, visibility, timecodes and edition linkage. It does not read video frames or perform biometric or emotion analysis.

The cross-border helper checks explicit actor positions, missing views, alternative hypotheses and scenario inputs. It neither searches for sources nor scores countries or predicts state actions.

Argument review checks explicit affirmative and opposing evidence cards, and keeps sourced observations, claims and conditional impacts separate. It does not determine liability or impersonate the people involved.
