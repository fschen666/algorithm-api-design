# Validating API contracts

## Distinct evidence scopes

Report three independent results in the existing record. Separate each
target and each revision. Use the same information in prose when the
enclosing schema cannot accept additional fields.

| Phase | Available checks | Limits |
| --- | --- | --- |
| `design_status` | Caller requirements, reference semantics, API protocol, value and resource bounds, independent examples, reachable acceptance oracles | See readiness below. Review by reasoning, worked examples or pure probes without requiring a build. |
| `engineering_validation` | Optional header and caller compilation, target layout and symbol probes, simulated placement, test doubles and caller-only sanitizers | Identify the exact tools, target and checks. A stub covers the caller only. |
| `implementation_validation` | Actual library/API, reference differences, SDK failure injection, real linking, packaged Demo, board allocations, latency | Record host and target conformance separately, with tested workloads, toolchain and resources. |

For the last two fields use `not-run` for unattempted work, `blocked` for
an unavailable requested check, `partial` for incomplete coverage, `passed`
for all checks in the stated scope or `failed` for a demonstrated failure.
Retain individual results. A host pass never implies a target pass. Original
reference observations are baseline evidence. Report incomplete engineering
work even when the design can proceed.

For example, a complete scalar contract verified by boundary examples can
have `design_status=ready-for-implementation`, `engineering_validation=not-run`
and `implementation_validation=not-run`. If a compiler was requested but
unavailable, change the engineering result to `blocked`. If a required
target type or loader capability itself remains uncertain, keep the design
`preliminary`. A demonstrated impossibility or defective declaration requires
revision. Route failures by [cause and affected layer](iteration.md).

Do useful design checks with available local tools. Missing full runtime
dependencies do not prevent checking a rounding formula, token mapping,
buffer-size calculation or contract contradiction. A tiny input-format
predicate may be probed to verify an acceptance oracle, but do not build a full
file/media adapter. Do not claim a stub or pure probe executes the algorithm.

Follow [executable checks](executable-checks.md). For each material assertion
identify what can be verified now, run it when permitted, and keep the evidence.
Record original reference observations separately from candidate SDK execution.
In a review preserve failing inputs and results. In a design task correct the
source decision and rerun against the final artifacts.

## Acceptance case format

Assign a test ID and retain:

| Field | Meaning |
| --- | --- |
| Requirement/contract IDs | The behavior this case checks |
| Setup and inputs | State, reference profile, resources, cfg, payload and capacity |
| Operation sequence | Calls, injected failure or concurrency interleaving |
| Expected observations | Return code, consumed/produced counts, resulting state, data and lifetime |
| Oracle | Selected reference, explicit requirement, mathematical property or independently derived expected value |
| Phase and environment | Design probe / implementation / target; required tools and dependencies |
| Status and evidence | verified / counterexample / pending-implementation / blocked; command/result or specific blocker |

Use `not-applicable` with a reason where a contract does not need a test class.
`verified` applies only to the checked assertion and environment. Record
unavailable design checks as blocked, not pending-implementation if no
implementation is actually needed to run them.

## Required review questions

1. **Default use:** Does the documented minimum invocation use the selected
   resources and effective cfg? Can it accept the supplied sample format?
2. **Boundaries:** Are zero/false, empty input/result, one frame, exact threshold,
   tail partial frame and maximum count well-defined where applicable?
3. **Failure:** For each validation/runtime/capacity failure, are consumption,
   output validity and next legal calls unambiguous? Can a failed finish later
   be mistaken for success?
4. **Lifetime:** Who releases each resource? Does every partial initialization
   path release only initialized objects? Are destroy, reset, getters and
   outstanding work included in the concurrency rules?
5. **Configuration:** Does a rejected update preserve the declared cfg/state?
   Does a successful update affect retained results, future calls or both?
6. **Resources:** Can incompatible companions be detected at the claimed
   boundary? Do same-shape but wrong-version resources need identity checks?
7. **Representations:** Do the header, prose and actual caller agree on units,
   offset origin, byte versus element lengths, error rules and struct sizes?
8. **Memory:** Do totals follow the allocation formulas and lifetimes, including
   caller output copies, retained history and backend unknowns?
9. **Integration:** Can the real producer supply an accepted input? Do exact
   values, units, identity and lifetime survive each downstream operation?
10. **Recovery:** Can the caller choose a safe action using only public facts?
    What remains visible if a callback, queue, writer or later stage fails?
11. **Reachability:** Starting with the actual inputs and committed history,
    can the claimed event or fault site occur? Check prerequisites separately
    from transition consistency. See [caller workflows](caller-workflows.md).

## Cheap probes that catch expensive mistakes

- Test time conversion with odd sample counts, half-way rounding and end times
  clamped to actual audio length. An unclamped frame grid does not constrain a
  clamped tail to that grid.
- Feed known special IDs through the source text-assembly logic. Do not infer
  filtering from token names or another decoder's conventions.
- Run generated input adapters on a real tiny fixture and malformed/truncated
  input when reviewing an existing adapter in implementation scope. For PCM
  WAV, bits per sample and bytes per sample differ. In an API-design task,
  capture these as acceptance cases for the future adapter; do not implement it.
- Exercise capacity one below/at/above the required count; prove whether retry
  reuses results or consumes input again. A no-heap queue also needs a full-queue
  case.
- Compute memory examples from one formula/table. Mark runtime contributions
  unknown until supported. Avoid hardcoded numeric summaries that drift.

Test oracles need scrutiny too. A changed threshold can legitimately produce
the same output on a fixture; inspect effective cfg or use a controlled case.
Do not assume a final result count is monotonic through arbitrary NMS/stateful
postprocessing without proving that property. Do not promise that all silence
must yield empty output if the reference has not established it. Never invent
accuracy tolerances or treat a weakened tolerance as evidence of equivalence.

## Readiness assessment

Apply in order to the **design**. Preserve all open issues even when one
determines the status. An unavailable compiler, an implementation mistake or
a packaging failure alone does not invalidate a coherent contract.

- **needs-revision:** a contradiction, demonstrated mismatch, unusable default
  path or unsupported guarantee is present. This includes unreachable acceptance
  cases, an unsafe handoff, indistinguishable errors requiring incompatible
  recovery, and a contract or its example claiming success after required
  delivery failed.
  Identify the affected artifact. Fix or resolve it before handoff.
- **preliminary:** a material design check remains unverified, or public
  semantics, a required integration or necessary platform capability depend on an
  unresolved input. A positive test outside the caller's available workload
  cannot establish that integration. Distinguish a supported core from a
  blocked deployment and an intentionally unsupported route.
  Deliver useful partial work with the exact decisions awaiting evidence.
- **ready-for-implementation:** caller requirements and selected reference are
  sufficiently resolved; contracts/cfg/resources/call sequence agree; no known material
  design defect remains; applicable material design checks have passed;
  feasible target choices have evidence; each material
  requirement has a reachable acceptance case. Execution-only unknowns are listed with
  tests and dependencies, not concealed as guarantees.

This assessment is not a user-approval gate. Implementations can be developed
iteratively; a prototype may resolve a specific unknown. After implementation,
report conformance per contract and tested environment instead of reusing a
design-readiness label as a blanket pass.

`ready-for-implementation` means the contract is ready for a separate build
task; it does not mean a Demo or adapter exists. Keep readiness of API design
separate from readiness of SDK packaging and runtime validation.

For authorized changes, use the [revision procedure](iteration.md). Recheck
the affected decisions and retain the original reference and prior evidence.
