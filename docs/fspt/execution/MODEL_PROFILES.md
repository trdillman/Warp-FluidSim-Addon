# FSPT model capability profiles

These are routing recommendations, not benchmark claims about vendor model names. The names/versions offered by a harness can change. Map each profile to an actually available model and record the exact choice in the submission. Reasoning effort is a harness setting, not proof of model capability.

| Code | Characterization | Best use | Review floor |
| --- | --- | --- | --- |
| **FD** | Frontier, large, highest reasoning; deliberate pace | Causal debugging, ownership/concurrency, numerical optics, architecture decisions, adversarial gate design, final adjudication | Another independent FD-capable session |
| **FB** | Frontier, large, medium-to-high reasoning; balanced speed | Multi-file implementation and integration after interfaces are explicit | FD for high-risk boundaries; FB otherwise |
| **MB** | Frontier, medium-sized, high reasoning; faster coding | Small well-specified changes, existing-runner extensions, narrow native exercise | FB or task-specific FD |
| **OF** | Open-weight, fast, high reasoning; calibrated coding ability | Deterministic parsers, bounded tests, schema/evidence transformations | FB; no self-acceptance |
| **OR** | Open-weight, economical, low-to-medium reasoning; latency tolerant | Exact inventories, paths/hashes, documentation and manifest updates | FB or a narrow independently checked gate |
| **VR** | Vision-capable frontier model, medium/large, high reasoning | Inspect original images, Blender controls and temporal visual evidence alongside receipts | FD for qualification; VR for bounded image selection |

“Frontier” and “open-weight” describe preferred routing, not an inherent quality ordering. A model from either category may substitute when it has demonstrated the required capability. Proprietary/open-source licensing and deployment rights are separate from this taxonomy.

Your Terra/Sonnet/Neon/Sol/Opus/DeepSeek/GLM/Kimi names can be mapped locally to these codes. This plan makes no assertion that a particular example version exists, is installed, has a particular size, or outperforms another. Set mappings from the actual harness catalogue and a small representative task, not from the name or advertised reasoning budget.

## Assignment rules

- Every task names one recommended implementer profile, one reviewer profile and a reason. Stronger qualified models may take smaller tasks; weaker ones should not take a higher-risk gate merely by increasing effort.
- Qualify an unfamiliar model on a bounded OR/OF/MB task with an independent review before widening its scope. Record tool-use reliability, complete evidence and instruction adherence as well as code correctness.
- A model lacks the task's execution capability when it cannot access the named repository/runtime, inspect required visuals, or safely use the toolchain. Record BLOCKED and hand off; do not simulate evidence.
- Keep implementation and review contexts independent. They may use the same model family, but not the same worker performing a self-review under another label.
- Use FD for selecting a causal repair or changing a shared interface; cheaper models can implement and verify already frozen, narrow contracts.
- Use VR only for what images establish. Numeric speed, age, memory, cleanup and GPU-use claims require raw measurements and runtime receipts.
- Keep model cost and task duration advisory. A 20-minute code edit can still wait for admitted GPU time or require a much longer clean soak.
