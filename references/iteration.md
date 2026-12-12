# One design, evidence-driven revisions

Use this procedure for a library or SDK, regardless of algorithm, target or
interaction model. Respect the enclosing project's artifact names and schemas.
A short record in the existing design is enough. Keep test fixtures, diagnostic
logs and previous decisions separately identifiable.

## Establish the baseline

In `design`, produce a complete first contract before implementation. Identify
the version, authority for each requirement, reference profile, decision IDs,
dependencies and acceptance cases. Do not wait for a local build. A new
target can require a new binding while retaining the same semantic baseline.

| Layer | Decisions | Stabilization point |
| --- | --- | --- |
| L1 business | Caller, observable result, commitment, constraints, mandatory compatibility | Preserve once requirements are established. |
| L2 algorithm | Selected reference, effective defaults, units, transforms, precision and ordering | Preserve once the reference is established. |
| L3 public API | Operations, configuration, ownership, lifetime, resource queries, errors and recovery | Propose early. Confirm with implementation and caller evidence before final release. |
| L4 platform | Concrete layout, calling convention, linkage, resource placement and backend binding | Confirm against the selected deployment before freezing that binding. |

Group decisions by what they guarantee. A mandatory old binary ABI is an
L1 obligation even though its layout is described at L4. A default belongs
to L2 even if exposed through an L3 option. An explicit freeze at any layer
takes precedence. Separate design versions from ABI versions and job revisions.

## Review one observation at a time

Identify the affected version, target, caller, input, effective settings,
expected behavior and actual observation. Cite the artifact or diagnosis.
A counterexample, a source-derived contradiction or a new authoritative
requirement can supply evidence. Establish the first boundary at which a
guarantee breaks. Ask whether a conforming implementation can still satisfy
the caller through this contract. Prefer keeping the contract when it can.

| Observation | Route | Action |
| --- | --- | --- |
| Missing compiler, include path, SDK or build flags | `environment` | Identify the relevant check and dependency. Leave the interface unchanged. |
| Wrong calculation, leak or misuse despite a sufficient API | `implementation` | Return a reproducer and the violated decision to the implementation owner. |
| Unreachable event, incorrect oracle or stale fixture | `verification` | Propose a corrected test with independent evidence. Preserve the original and its result. |
| Mismatch without matched inputs, or a single unexplained performance failure | `investigate` | Record the discriminating experiment. Avoid speculative edits. |
| Missing caller-visible information, impossible ownership or an incompatible required target binding | `contract` | Identify the smallest L3/L4 correction and its compatibility cost. |
| Conflict with L1, L2, required compatibility or a frozen decision | `baseline-review` | Record the conflict and alternatives for the authority that owns it. Never weaken the obligation. |
| No demonstrated defect or duplicate feedback | `keep` | Retain the version and link the prior disposition. |

For instance, an implementation that copies the same input twice may exceed
RAM while the API permits a single copy. Fix the implementation. If the
public contract requires simultaneous copies that provably exceed a hard
limit, a binding or ownership revision may be necessary. A failed build
points to L4 only after ruling out setup and implementation errors.

The `review` deliverable is a read-only assessment. Give findings in impact
order, the route for each, affected decisions, evidence and a discriminating
test. A proposed snippet is advisory. Keep the original intact. An explicit
request for both review and correction may proceed to a separate candidate.

## Revise only what the evidence invalidates

1. Match the baseline ID and any supplied digest. On stale evidence, preserve
   it and request a matching comparison through the workflow. Do not apply it
   to a different version. If a baseline or material evidence is absent, return
   the review and the missing input. Avoid manufacturing a version or change.
2. Check the authorized scope. Preserve established L1/L2 and all locked
   decisions. A change to these requires a distinct baseline decision. Keep
   the original version, reference, limits, mappings and failing observations.
3. In `revise`, write a new draft or a clearly identified proposed delta.
   Record old → new for each changed ID and why. Assess source, binary, data
   and behavioral compatibility. Describe any required migration and rollback.
   Adding an operation need not change an existing symbol. Never silently
   reuse an incompatible published signature.
4. Follow both old and new dependencies through headers, cfg, resource loaders,
   callers, adapters, downstream operations and acceptance tests. Separate
   edited IDs from IDs needing revalidation. Recheck the original failure,
   the successful path, unchanged guarantees at the boundary and affected
   rejection/retry cases. Mark future implementation tests pending. Reuse
   unaffected evidence only with unchanged dependencies and provenance.
5. Return the candidate and stop. No material delta means no new version.
   Identical evidence cannot justify repeated redesign. If the issue persists,
   report it with the next discriminating test and remaining uncertainty.

## Controller handoff

Use the workflow's existing fields or a short decision record. Include the
mode, baseline version and identity, feedback and evidence references, route,
changed and impacted IDs, preserved invariants, compatibility, proposed
version if any, checks performed and outstanding regression IDs, and the
three [validation results](validation.md#readiness-assessment). Identify the
next owner. Do not infer approval from readiness.

In a workflow with a locked baseline, leave the accepted design, reference
materials, suite, thresholds and mapping untouched. Submit only through
operations the controller exposes. If the controller cannot accept a revision,
return a separate proposal and name the required re-preparation or new
binding. Do not invent a workflow action. The controller owns retry budgets,
revision admission, rebuilds, reruns, release and rollback. This skill neither
starts that loop nor advances a job.

## Optional offline impact check

Use this only when a structured comparison helps. Project-native comparisons
are equally valid. No compiler is involved. Project both designs into one
decision index each. Use a complete set of relevant dependencies and stable
IDs. A decision's `depends_on` lists its prerequisites. `tests` contains
acceptance IDs. Omit `depends_on` for a leaf and add `frozen: true` for an
explicit lock. Example base and candidate:

```json
{
  "version": "d1",
  "decisions": {
    "R": {"layer":"L1","value":"exact byte range","tests":["T1"]},
    "B": {"layer":"L3","value":"end rounded to a block","depends_on":["R"],"tests":["T2"]},
    "C": {"layer":"L3","value":"slice at end","depends_on":["B"],"tests":["T3"]}
  }
}
```

```json
{
  "version": "d2",
  "decisions": {
    "R": {"layer":"L1","value":"exact byte range","tests":["T1"]},
    "B": {"layer":"L3","value":"exclusive original byte end","depends_on":["R"],"tests":["T2"]},
    "C": {"layer":"L3","value":"slice at end","depends_on":["B"],"tests":["T3"]}
  }
}
```

Use the reviewed edit scope, not a scope inferred after changing the files.
For this example the unchanged consumer also requires regression testing.

```json
{
  "base": "d1", "candidate": "d2", "route": "contract", "scope": ["B"],
  "reason": "Rounding includes unrelated bytes",
  "evidence": ["Case T2: end 13 was rounded to 16"],
  "compatibility": "Behavior change, unchanged layout. Recheck existing consumers.",
  "rerun": ["T1","T2","T3"]
}
```

```sh
python3 "$SKILL_DIR/scripts/check_design.py" --revision base.json candidate.json change.json
```

The helper accepts only the `contract` route. It checks the version pair,
exact edit scope, protected decisions and acceptance links. It identifies
upstream prerequisites to preserve, and requires regression coverage for
changed decisions and their transitive users across both indexes. Include
additional tests for any boundary obligations the change can affect. A pass
only establishes consistency of the supplied data. Check the actual artifacts,
evidence quality, permissions and test results independently. A proposal
cannot grant itself authority or modify a frozen baseline.
