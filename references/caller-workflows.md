# Caller workflows and integration checks

Work from a caller requirement and a concrete workload. Follow one request
from the actual producer to the last required effect. For a simple function
this can be one row with a value, error and next call. Add stages, buffers,
queues or transaction policies only where the workflow needs them.

## Establish a usable path

- Identify who supplies the input, which shapes, rates, encodings and chunk
  patterns they can produce, and what the selected deployment accepts.
  Show the intersection. Classify a route as direct, requiring an explicit
  adaptation, unsupported or unknown. Include a positive example the producer
  can actually supply. A fabricated in-range example can test an API boundary
  but cannot establish workload fit. If all supplied fixtures are rejected,
  explain why and record the missing positive evidence.
- Carry fixture identity, relevant configuration, prior calls and requested
  fault point through the check. Use real metadata when available, including
  padding and accessible extents. Do not change declared sizes to force a fit.
  A proposed conversion needs its own semantic comparison and resource costs.
- Decide what the caller considers done, including whether a valid empty result
  must be acknowledged. Distinguish processing, notification, acceptance by a
  consumer and durable publication where applicable. Use only guarantees
  required by the actual workflow. Specify whether output replaces a snapshot,
  appends a delta, or completes a request.

## Recovery and delivery

Extend each relevant operation row with the observable progress and safe next
action. Walk the actual failure branches. For a stateful or fallible path:

| Boundary | Decide and test |
| --- | --- |
| Before commitment | Validate before access. State what changed, which writable outputs are valid and what is safe to resubmit. A NULL output address has no observable contents. |
| After partial or full commitment | Identify the committed prefix, pending work and visible results. Choose drain, resume from an exact offset, reset, recreate or stop. Do not replay committed input or duplicate an external effect. |
| Downstream refusal or uncertainty | Preserve the first error and its source. Define what the application returns, what can still be retrieved, and whether to retry delivery alone, reconcile an unknown outcome or abandon the request. |
| Failure after publication | Distinguish committed results from provisional views. Withdraw, invalidate or explicitly mark partial results as appropriate. Irreversible effects require documented compensation or an observable partial outcome. |
| Recovery and teardown | Check failure of recovery itself, repeated completion, queued results, outstanding work, cleanup and reuse. A fresh request must not inherit stale state. |

Group faults by what the caller can distinguish, including operation, known
prior state, status domain, counts and delivered events. If the groups need
different actions, find a safe common action or expose a discriminator.
Private causes or destination states cannot guide a caller. Keep creation,
input processing and downstream failures distinguishable even if numerical
codes coincide.

A fixed void callback can pass a caller-owned context. Record the first sink
error there, copy or consume borrowed data before expiry, and check both
the API and context after every operation. Stop accepting new input on an
unrecoverable sink failure. Publish a final result once the required producer
and consumer steps succeed. On failure handle any visible preview and
unwind acquired resources. Bound deferred work and specify overflow,
cancellation, acknowledgement and retry ownership when asynchronous. Never
assume an acknowledgement failure proves that a write did not happen.

## Handoffs

For each real edge record the producer guarantee, consumer requirement,
conversion owner, compatibility decision and test ID. Reuse existing records.
Decide the following only where relevant.

- Preserve identity, order, units, scale, origin, intervals, dimensions, layout,
  encoding, precision, validity flags and completion. Identify any loss or
  ambiguity. Keep exact source positions for indexing. Do not invert rounded
  display values or normalized text without an adequate mapping.
- Check offsets against the original extent and destination integer width
  before indexing. Validate the transformed coordinates, boundaries, shape and
  payload at the **receiving** end. Exercise a nontrivial example, a boundary
  that would reveal a wrong transform, and an empty or unsupported case.
- State who owns data while each consumer can read it. Cross a callback,
  thread, buffer reuse or device boundary only with a valid loan, transfer,
  synchronization or owned copy. Count simultaneous copies, outstanding
  requests and cumulative copy cost. Check cancellation and delayed reads
  using live copies or lifetime counters, never expired pointers.

## Verify the actual journey

1. Freeze the requirement, inputs and relevant source evidence. Before naming
   expected events, independently derive the work possible after each step.
   Include earlier buffered work, rejected input, overlap, rounding, capacity,
   flush and reset. Show the prerequisites for the requested fault location.
   A threshold crossing needs a decision opportunity. An opportunity by
   itself cannot guarantee a data-dependent detection.
2. Use a source predicate, small arithmetic probe or known fixture. Control
   nondeterminism explicitly. Pair impossible outputs with a reachable positive
   control. Distinguish a test that injects an intermediate value from one
   that reaches it through the public input. Label unsupported assumptions.
3. Walk the minimum caller with concrete inputs, statuses and expected effects.
   When permitted and feasible, add engineering evidence by linking the
   **delivered minimal caller** to small inspected test doubles. Exercise
   success, valid empty results, rejection and relevant faults on both sides
   of commitment. Observe returned status, consumption, visible or persisted
   data, retry count, cleanup and subsequent use. For review preserve the
   original failure. In design fix the example and rerun. A syntax check or
   duplicate state table alone gives no evidence of caller behavior.
4. Keep reproducible commands, fixture and probe inputs, outputs and limits.
   Reuse independent evidence only while its source, workload, configuration
   and transformation remain unchanged. Repeat affected checks after edits.
   Probes establish local properties. Actual SDK execution, product acceptance
   and target measurements require separate evidence.

## Scenario checks

Use the existing workflow's evidence or this optional JSON projection for
cross-stage assertions. No additional public API or persistent artifact is
required. Keep the operation table authoritative. Report any actual caller
execution separately. The helper reads data only and does not run supplied probes.

```sh
python3 "$SKILL_DIR/scripts/check_design.py" \
  --scenarios cases.json --observations observed.json
```

For example, this plan describes a rejected write of two records and
transfer of a rectangle from crop-local to source coordinates.

```json
{
  "T-publish": {
    "input": {"records": 2, "fault": "write"},
    "requires": {"queue_slots": 2},
    "expect": {"success": false, "preview_visible": false, "releases": 1},
    "allow": ["retry_delivery", "stop"]
  },
  "T-range": {
    "input": {"crop_origin": [10,4], "local_xyxy": [2,3,8,9]},
    "expect": {"space": "source_pixels", "xyxy": [12,7,18,13]}
  }
}
```

The following illustrates observation format only. Replace it with captured
data from the concrete run and record where each value came from.

```json
{
  "T-publish": {
    "input": {"records": 2, "fault": "write"},
    "evidence": "queue capacity probe and injected caller log",
    "available": {"queue_slots": 3},
    "actual": {"success": false, "preview_visible": false, "releases": 1},
    "visible": {"op": "save", "status": "refused", "owned_copy": true},
    "next": "retry_delivery"
  },
  "T-range": {
    "input": {"crop_origin": [10,4], "local_xyxy": [2,3,8,9]},
    "evidence": "downstream overlay probe",
    "actual": {"space": "source_pixels", "xyxy": [12,7,18,13]}
  }
}
```

Use identical case IDs and nonempty input objects, plus a nonempty evidence
reference on each observation. Select one or more pairs for each case.

| Plan | Observation | Meaning |
| --- | --- | --- |
| expect | actual | Exact nonempty maps with the same keys. Include externally observable effects, converted values and ownership consequences as needed. |
| requires | available | Nonnegative integer minima versus independently derived available counts in the same units. A bound checks feasibility only. |
| allow | visible and next | Nonempty list of safe action names, caller-visible fields including op (string) and status (integer or string), and selected action name. Include all comparable faults in one run. For identical visible objects, the action must be safe in every case. Use consistent field names and exclude hidden causes and case IDs. |

A stale or missing observation blocks that check. A mismatch or unsafe action
is a counterexample. The helper cannot establish provenance, infer absent
requirements or decide whether two different representations mean the same
thing. Use [validation](validation.md) to assess the design.
