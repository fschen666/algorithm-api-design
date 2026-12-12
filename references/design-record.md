# Design record and handoff

Use existing workflow artifacts/schemas first. The outline below is a content
checklist, not a mandatory file explosion or a form the user must fill in.
Keep one authoritative record per decision; reference it from other artifacts.

## Suggested interface-design.md outline

1. **Scope and readiness:** design, review or revise. Identify the design
   version, task, public boundary, and separate design, engineering and
   implementation results per [validation](validation.md).
2. **Inputs and requirements:** availability/evidence table, caller scenario,
   target capabilities and hard requirements with IDs; unresolved decisions.
   Show which representative inputs can reach the required consumer outcome.
3. **Reference profile:** selected entry point/revision/arguments/resources,
   reference invocation, available results and semantic-difference register.
4. **Interface contract:** types, lifecycle/state transitions and authoritative
   operation table. Link the self-contained public header instead of copying
   its whole content here. Include the safe next action after each failure
   and the exact transfer and ownership decisions for composed stages.
5. **Cfg inventory:** consequential candidates and exposed fields, source/unit,
   effective default, classification, constraints, consumer, update boundary
   and test IDs. Use an existing JSON inventory when the workflow requires it.
6. **Resources and memory:** identities/companions/loaders, checks at each stage,
   storage and per-region live-allocation formulas with assumptions/unknowns.
7. **Consumer example:** a short API call sequence or pseudocode that shows
   defaults, ownership, result handling and cleanup. When output delivery can
   fail, show how the caller detects and recovers from it. Do not implement WAV/PPM
   parsing, conversion, a CLI or the library as part of the design record.
8. **Validation and handoff:** requirement → contract → acceptance-test mapping,
   [design checks](executable-checks.md) with command, exact inputs, independent
   oracle, result and evidence path, counterexamples, pending implementation
   and target tests, blockers and decision changes. For applicable scenarios
   link the input, precondition evidence and observed consumer result using
   [caller workflows](caller-workflows.md). Keep one copy of each decision.

Suggested compact operation table (split wide tables for readability):

| Contract ID / operation | Requirement IDs | Valid state / inputs | Success: state, output, consumption | Failure: state, output, consumption, recovery | Ownership / concurrency | Test IDs |
| --- | --- | --- | --- | --- | --- | --- |
| API-* | REQ-* | Representation, ranges, nullability | Observable postconditions | Include partial progress | Acquisition/release, validity interval | TEST-* |

Example of a testable requirement:

> REQ-CFG: Rejected configuration updates preserve the prior configuration
> and retained result.

API-UPDATE records validation-before-commit. TEST-UPDATE first processes with
valid A, submits invalid B, checks the error, reads back A and the old result,
then checks the next operation still uses A. At design time the consistency
check may pass; the runtime assertions remain pending until implemented.

## Deliverables by scope

| Scope | Deliverable |
| --- | --- |
| Preliminary design | Available evidence, provisional contracts and the material unknowns; declarations clearly marked provisional |
| Complete API design | Versioned design record, self-contained header for the chosen language, concrete defaults, cfg/resource contracts, concise consumer call sequence, acceptance cases and design evidence |
| Review | Findings ordered by impact, evidence, owner and next checks. Preserve original artifacts. |
| Revision | Separate candidate and [change record](iteration.md#controller-handoff) with affected contracts and regression scope, or a no-change disposition |
| Implementation (separate scope) | Matching library, actual file/media adapter and Demo, resource payloads/manifest, developer README/build helpers; public-API/reference/target evidence |

Show the actual minimum caller or a precise call sequence. If compiled, link
the exact file checked. Keep design-only consumer
examples in the design record or a clearly named caller file such as
`caller.c`. Reserve paths promised for runnable applications for the
implementation handoff. Label pseudocode and check actual operation names,
arguments and return handling against the declarations. If an
existing Demo is supplied for review, classify its reader/cleanup defects as
implementation findings rather than API-contract findings. Do not generate a
complete adapter or imply that mock declarations validate a library. Do not
publish a library or invent resource IDs merely to make a design look complete.

## Engineering basis

This workflow adapts established engineering practices; using it alone does not
certify conformance to any standard.

- [ISO/IEC/IEEE 12207:2026](https://www.iso.org/standard/90219.html): software
  lifecycle process framework; processes can be iterative and incremental.
- [NASA interface design description](https://swehb.nasa.gov/spaces/7150/pages/16450621/SWE-112%2B-%2BInterface%2BDesign%2BDescription):
  interface data/interaction descriptions and traceability to requirements.
- [CMU SEI contract-driven programming](https://www.sei.cmu.edu/blog/api-security-through-contract-driven-programming/):
  preconditions, postconditions and invariants make expectations explicit.

These references inform process and documentation. The selected algorithm,
caller requirements and actual runtime determine the concrete signatures.
