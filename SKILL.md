---
name: algorithm-api-design
description: Design, review or revise C and C++ algorithm APIs for libraries, SDKs and embedded firmware. Use for Python-to-C ports, algorithm refactoring, compatibility reviews, configuration, resources, ownership, callbacks, streams and cross-stage data. Works without a compiler or SDK. Excludes network services, implementation and complete file adapters.
---

# Algorithm API Design

Define an implementable algorithm contract for callers and library developers.
Use the requested language, existing SDK conventions and target constraints.
Default to a C interface when no language or binding is specified.

## Choose one mode

Infer the mode from the request. A port, refactor or build log alone never
authorizes a redesign. Use [iteration and handoff](references/iteration.md)
for feedback, frozen contracts or a revision.

| Mode | When | Output and stopping point |
| --- | --- | --- |
| `design` | First design or explicitly requested new baseline | Complete steps 1–6 once. Record a version, stable decision IDs and the assumptions that would reopen them. |
| `review` | Existing contract, diagnosis or feedback without an edit request | Inspect the supplied artifacts directly. Preserve them. Report findings with impact, evidence, affected IDs, classification and next action. Include a proposed correction if requested. |
| `revise` | Authorized correction with a baseline and evidence of a contract defect | Create a separate scoped candidate, record the delta and recheck dependencies. Preserve the baseline. If the contract still works, route the issue and keep its version. |

In review and revision use only relevant steps. Separate business obligations
(L1), algorithm semantics (L2), public operations (L3) and platform bindings
(L4). Keep confirmed L1/L2 and required compatibility fixed during local
repairs. Return the decision to the enclosing workflow after one pass.

For an algorithm refactor, start with the deployed contract and an existing
caller. Follow [refactoring checks](references/inputs-and-baseline.md#refactoring-an-existing-algorithm).
Review an internal change without introducing public operations or a new
contract version when the existing API still serves the caller.

## Scope boundary

This skill owns the **design specification and design-time validation**, not
algorithm or SDK implementation. For a new design deliver declarations, cfg and
resource contracts, semantic decisions, a concise call sequence/pseudocode, and
acceptance cases. A call sequence is sufficient to show correct API use; do
not turn it into a complete file reader, media converter, CLI application,
library implementation, packaging script or board runner.

Validate design logic independently of compilers, SDKs and boards. Review
contracts and artifacts, calculate bounds, replay example calls and check
testable semantics. Use optional engineering checks when practical. Do not
install, configure or repair toolchains as part of API design. A failing
adapter predicate belongs in the findings and the implementation test plan.

Keep findings in distinct categories:

| Category | Examples | Skill disposition |
| --- | --- | --- |
| API contract | units, ownership, capacity/retry, state, failure recovery, concurrency | Specify and validate coherence |
| Algorithm semantics | preprocessing, token filtering, coordinates, timestamps, tail behavior | Ground in the selected reference; mark unresolved when needed |
| cfg/resource design | effective defaults, mutability, model pairing, loading and memory ledger | Specify with evidence and unknowns |
| Integration | producer compatibility, exact conversion, stale output, failed delivery | Trace the consumer-visible outcome and identify which boundary failed |
| Implementation/adapter | WAV/PPM parsing, allocation cleanup, model execution, library packaging | Describe as a handoff requirement and acceptance case; do not implement here |
| Implementation/target validation | SDK inference, sanitizers, ABI/link/load, board RAM/latency | Keep pending until actually tested. Record original reference runs and local design probes separately. |

When reviewing generated output, report the category of each defect. An
adapter defect is not evidence that the API contract is wrong; a wrong
algorithm constant is a design/semantic defect even if the header compiles.
If the caller explicitly requests implementation alongside API design, finish
the design and name the separate implementation work that remains.

For independent design, existing upstream APIs are algorithm evidence; prior
generated porting APIs are comparison material after the candidate is written,
unless the user explicitly requires their compatibility.

## 1. Resolve inputs and requirements

Read [inputs and reference baseline](references/inputs-and-baseline.md).
Start with available source/paper/task, consumer workflow, target profile,
resources, hard constraints and examples. These are information categories, not
mandatory user-supplied fields. Inspect existing records before asking questions.

Identify the task, relevant modalities and any composed stages. Label
assumptions, unknowns and non-applicable items. Ask only when a gap materially
changes semantics, required compatibility or physical feasibility. Continue
independent work while that question is pending.

Record concise requirement IDs for caller inputs/outputs, call pattern,
resource constraints and required compatibility. A paper-only or type-only
request can yield a preliminary design; do not claim verified implementation
behavior. Missing optional budgets or naming preferences do not block design.

Start with one concrete caller journey. Identify the actual producer, a
representative input, the final consumer, what it must observe and what
counts as completion. Compare the supplied workload with the supported
input domain. Keep unverified assumptions and proposed adaptations visible.
Use [caller and pipeline checks](references/caller-workflows.md) for failures,
composition, borrowed or provisional output and constrained integrations.

## 2. Establish the reference profile

Trace the selected entry point through preprocessing, execution and
postprocessing. Read effective arguments, wrapper overrides, model companions,
sample calls and the relevant paper methods/experiments. Record one default
reference profile with source revision, entry point, actual arguments, resource
identities, pipeline transformations and available reference outputs.

An explicit wrapper argument overrides the callee's default on that call path.
Do not choose defaults by treating a lower layer or an industry API as more
authoritative. Keep alternate CLI, paper or model settings as named profiles.
If no path is selected and alternatives materially differ, resolve the choice.

Run an available reference example when authorized and practical. Record a
precise blocker and the needed test if execution is unavailable; do not install
dependencies or require board access just to finish unrelated design work.
Separate observed behavior, supplied facts, derived conclusions and unknowns.

For each semantic adaptation, record `preserved`, `proposed-change` or
`unresolved`, with evidence and a test. Keep source quirks and proposed bug fixes
separate from the default reference behavior. Do not silently alter clipping,
token filtering, rounding, padding, ordering or stream finalization.

## 3. Extract cfg and specify the interface

Read [cfg extraction](references/cfg-design.md),
[API and resource contracts](references/contracts.md), and the relevant category
in [task semantics](references/task-semantics.md).

Inventory consequential preprocessing/postprocessing constants and paper
hyperparameters. For each, record source, type/unit, effective default, impact,
classification, bounds/dependencies, implementation consumer, update boundary
and acceptance test. Distinguish runtime controls, initialization controls,
model/resource-bound values, training values and internal constants. Count
inventory entries separately from exposed cfg fields.

Choose lifecycle and inputs from the caller's task. Consider independent or
batched requests, synchronous or asynchronous operations, events, and streams
only where supported. Specify completion, cancellation, progress and reuse
for the chosen interaction. Keep feature
extraction, conversion and decoding inside the declared algorithm boundary.
Exposing internal features/tensors needs an explicit consumer requirement.
Use an industry API only to inform a concrete decision; read and record the
official version, borrowed pattern and relevant limitations.

Maintain one authoritative contract table. Give each operation a contract ID
and specify preconditions, success and failure postconditions, state changes,
consumed/produced counts, ownership/lifetime, concurrency and recovery. Link
requirements → contract/cfg/resource IDs → test IDs. Derive the public header,
minimum call sequence and prose from these decisions; conflicting contract
copies are design failures. A full Demo adapter is a downstream artifact.

Make recovery decidable from what the caller can observe. Account for input
commit, output validity, downstream failure and safe next actions. At each
actual handoff specify how the consumer obtains the correct representation
and a valid lifetime. Keep independent synchronous interfaces simple.

## 4. Fit the target and resources

Read [platform and memory](references/platform-memory.md) for every design.
Consult [deployment examples](references/deployment-examples.md) when choosing
file, asset, embedded or caller-managed storage.

Use supplied target constraints, configured profiles and any available
toolchain/runtime evidence under the workflow's disclosure policy. Decide ABI,
loading, allocation and threading from those capabilities, not the OS name.
Mark unsupported routes and the adaptations they would need.

Inventory all resources consumed by the selected pipeline, including weights,
normalizers, tokenizers, dictionaries, labels and tables. A model-free algorithm
can have none. Bind identity and compatibility checks to packaging, creation
or execution. Inspect existing loaders and packers before inventing a format.

Calculate storage, persistent RAM and simultaneously live scratch separately,
per memory region. Include backend allocations, copies, queues, retained
history, stack and alignment. State formulas, workload and evidence strength.
File size is not a RAM bound; static shapes or warm-up do not prove constant
RSS. A missing budget permits a specification, not a claim of platform fit.

## 5. Validate the design independently

Read [design and implementation validation](references/validation.md).
Replay state, error, retry and ownership cases against the contract. Recompute
testable constants, totals and expected outputs from independent evidence.
Use [executable checks](references/executable-checks.md) with
[check_design.py](scripts/check_design.py) or equivalent checks where possible.
For a specification-only task record explicit inputs, steps and independently
derived outcomes. Identify unproved properties. Compare declarations, prose,
minimum calls and acceptance cases against the same decisions.

Check the journey from input to externally observable result. Establish
event and failure preconditions independently of the state table.
Compare exact transfers, reachability
and recovery using [scenario evidence](references/caller-workflows.md#scenario-checks)
or equivalent reproducible tests. Keep scope and evidence per assertion.

When permitted and available, check actual declarations and the example
with the appropriate compiler. Exercise fallible callers with test doubles
where useful. Report these as engineering evidence. Skip unavailable tools
and continue all independent checks. No build is required for design readiness.

For each contract, define an acceptance case with setup/input, operation,
expected observable result, oracle and verification phase. Cover default use,
valid zero/empty results, boundaries, small capacity, failed initialization,
rejected updates, finish/reset and destruction as applicable. Keep target
execution tests pending until an implementation and environment exist.

In design or authorized revision, correct contradictions and rerun affected
checks. In review report the original counterexamples. Record `design_status`,
`engineering_validation` and `implementation_validation` independently per
[validation](references/validation.md). Missing tools alone never lower
design readiness. Preserve acceptance thresholds and reference semantics.

## 6. Deliver and maintain the design

Use the enclosing workflow's artifact paths and schemas. Otherwise use
[the design record](references/design-record.md): a concise
`interface-design.md`, a self-contained header and a minimum call sequence or
short pseudocode example. Keep the design caller separate from paths reserved
for a runnable application. Use existing machine-readable artifacts for
inventories and tests when required. Link evidence and authoritative contracts
instead of duplicating them.

Report decisions, unresolved blockers, performed checks and implementation
tests still pending. State which caller scenarios can complete and which
need adaptation. When a decision changes, update its dependents and rerun
affected checks. Do not repeatedly rewrite an unchanged design for self-review.

For an implementation request, complete the design artifacts and specify the
implementation handoff: matching library/header, cfg defaults, resources and
manifest, adapter/Demo, developer README, build/link commands, dependencies,
and package-level acceptance. These are follow-on implementation deliverables,
not outputs of this design skill. Their contract/reference tests, actual
packaged-Demo execution, sanitizers, target ABI, inference and performance
measurements remain pending until an implementation and environment exist.
Report host design checks separately from those implementation results.
When reviewing supplied adapter/Demo code, classify its defects separately
from API-contract and algorithm-semantic findings.

Use supported workflow operations for resource registration/input amendment.
If pinned tree members cannot be registered separately, report the exact
tool/schema gap and retain their parent/member provenance. Never invent an ID
or operator answer. Finish independent design work; approvals belong to the
enclosing workflow.

For skill maintenance, use [behavioral evaluations](evals/scenarios.md).
