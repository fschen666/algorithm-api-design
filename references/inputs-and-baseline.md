# Inputs and reference baseline

## Input resolution

Accept paths, links, a task description or an existing project record. Read
provided material before making the user fill in a form. Record each relevant
item as observed, supplied, derived, assumed, unknown or not applicable, with
its source and which decision depends on it.

| Input category | Information to resolve | Missing-information policy |
| --- | --- | --- |
| Algorithm evidence | Source revision, entry points, preprocessing/postprocessing, relevant paper version and sections | Source can suffice without a paper. Paper/type alone supports preliminary design; implementation-dependent behavior remains unknown. |
| Caller workflow | Input producer, output consumer, call frequency, streaming/offline, single/multiple streams, cancellation needs | Infer only what evidence supports. Ask if different answers change the public contract. |
| Reference profile | Actual entry point and arguments, resource set, default behavior, reference command/results | Inspect wrappers, scripts and tests; resolve competing defaults by call path. |
| Target | Chip, OS/build, ABI/toolchain, runtime version, filesystem/assets, allocation policy, accessible memory, threading/accelerators | Use existing profiles. Missing support for a required route is a feasibility blocker; an unavailable test environment is a validation gap. |
| Model and companions | Weights, normalization, vocabulary/tokenizer, labels/tables, versions and compatibility | Inspect loader dependencies. Model-free tasks may have no external resources. Never demand dummy files. |
| Hard requirements | Required existing ABI, RAM/latency bounds, no-heap/ISR constraints, package/library form | Apply only actual requirements; unspecified budget does not mean unlimited or proven sufficient. |
| Validation material | Minimal invocation, inputs, expected outputs, comparison rules and provenance | Reuse or generate reference evidence when authorized. Missing samples alone need not block design; record the oracle/test still needed. |

Do not use `null` ambiguously: distinguish an intentionally absent resource,
an unspecified optional budget and a missing fact that blocks a decision.
Neither a paper nor target access is universally mandatory. Each consumer
requirement should have a short ID and evidence, not a fabricated stakeholder.

The capabilities required of a target are distinct from tools installed
locally. Use supplied ABI constraints or documented platform facts even when
no toolchain is available. Treat an unknown critical capability as a design
gap. Treat a missing local compiler as an engineering evidence gap.

For a blocking question, explain the decision and alternatives concisely. Keep
that decision provisional while completing unaffected contracts. Avoid asking
the user to restate an already selected profile or approve routine naming.

## Default reference profile

Record the following once, using existing project fields when available:

- Profile ID and status: selected or provisional; reason for selection.
- Source revision, entry point and dependency versions relevant to semantics.
- Actual arguments: explicit wrapper/CLI values, resolved defaults and
  environment-derived settings that affect behavior.
- Model/resource identities and the evidence that they belong together.
- Input units/layout; preprocessing order; execution and postprocessing;
  output units, ordering, rounding and completion behavior.
- Reference invocation, available fixtures/expected results, comparison oracle
  and evidence status: executed, supplied, source-derived or pending.

Follow parameter flow. If a wrapper passes threshold 0.6 to a library whose
omitted-argument default is 0.9, the wrapper profile uses 0.6. A demo that passes
0.9 is a different profile. A paper evaluation at 0.01 is another experiment,
not a new application default. All may be valid; do not merge their settings.

If a chosen model requires fixed input dimensions, resolve how the selected
call path obtains those dimensions. Adding resize to make a Demo run can
change algorithm behavior: identify the transform and check it against the
selected baseline or record an explicit requested adaptation.

## Refactoring an existing algorithm

Identify the supported callers, public header or binding, contract version,
reference behavior and any promised source or binary compatibility. A deployed
interface is evidence for its callers even when its internals will be replaced.
Record differences between documented guarantees, observed behavior and a
proposed bug fix. Flag conflicts for a decision before changing expectations.

1. Replay an unchanged caller before and after the change. Match input bytes,
   call sequence, initial state, effective configuration, resource identities
   and comparison rules. Isolate differences when these cannot be matched.
2. Compare observable effects as well as final values. Include empty and
   boundary inputs, writes on failure, ownership, ordering, state after errors
   and retry where applicable. For shared state, interleave independent clients.
3. Separate source compatibility (build the original source with the proposed
   header) from binary compatibility (reuse a previously compiled client with
   the replacement library on the required ABI). Check symbols, layouts and
   calling conventions where relevant. A source alias cannot repair a missing
   symbol for a shipped binary. State exactly which checks were possible.
4. When the existing contract suffices, keep it and report implementation
   regressions against it. A locked guarantee needs a separate baseline
   decision to change. For an authorized extension, identify what the old
   interface cannot express, preserve required clients, and test both paths
   using the [revision procedure](iteration.md).

Use these checks for design evidence only. Keep code restructuring, product
builds, deployment and performance measurements with the implementation team.

## Independent design and semantic changes

Upstream APIs are evidence of algorithm behavior. A required business ABI is
a consumer constraint. Historical porting output is neither unless explicitly
selected; reserve it for comparison after independent generation.

Use a short semantic-difference register:

| ID | Reference behavior and evidence | Proposed public behavior | Classification | Required comparison |
| --- | --- | --- | --- | --- |
| SEM-* | Exact path/condition | Units, transform and boundary behavior | preserved / proposed-change / unresolved | Oracle, cases and test ID |

Record source quirks before proposing fixes. Integer arithmetic replacing
floating-point rounding, removal of a special token, extra clipping or changed
tail padding can alter outputs even if described as cleanup. Keep unrequested
changes out of the default behavior. If defective reference behavior prevents
a usable contract, isolate the conflicting requirement and resolve that change
under the enclosing task's authority; do not silently claim equivalence.

Source-derived assumptions are not measured facts. A matched weight hash does
not establish preprocessing or execution equivalence. A sample that passes
does not establish every boundary case.
