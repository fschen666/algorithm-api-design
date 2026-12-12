# Review a workspace query and propose a revision

An embedded caller must reserve the exact number of workspace bytes before
opening a package. It has no heap. The [v3 design](base.json) accepts only a
sample rate in its sizing query. Assume these measurements for this example.

| Observation | Package | Rate | Exact bytes | Rejected size |
| --- | --- | ---: | ---: | ---: |
| W7 | A | 16000 Hz | 1024 | 1023 |
| W8 | B | 16000 Hz | 1536 | 1535 |

## Review

```text
$algorithm-api-design review
Read examples/revision/base.json. At 16000 Hz, packages A and B need
exactly 1024 and 1536 bytes respectively. A separate build failed
because the SDK include path was omitted. Diagnose both findings.
Preserve v3 and report which decisions are affected.
```

The build owner can fix the include path without an API change. The sizing
problem affects the contract. At the same rate, a deterministic rate-only
query cannot return both values. Always returning 1536 violates the exact
reservation requirement for A.

## Revise

```text
$algorithm-api-design revise
Keep v3 available. Use W7 and W8 to revise only M1 and its caller
example C1. The query may break compatibility. Keep A2, R1 and S1 fixed.
Give a candidate, migration plan and regression scope.
```

The [v4 candidate](candidate.json) adds the package to the query. The caller
uses the same immutable package and rate for sizing and opening. Discard a
size if either changes. A failed query or reservation stops the call before
open. Migrate callers and ship the matching header and library together.
Rollback restores the matching v3 pair and its original constraints.

Run the offline comparison from the repository root.

```sh
python3 -B scripts/check_design.py --revision examples/revision/base.json examples/revision/candidate.json examples/revision/change.json
```

The changed decisions are M1 and C1. A2 remains frozen and still needs
retesting because it receives the allocated buffer. The checker requires
T2–T4. The [change record](change.json) also schedules T1.

| Test | Acceptance criterion |
| --- | --- |
| T1 | Use the same input, package digest, companion resource identities, effective settings and reference revision on both paths. Confirm threshold 0.4 and valid empty output. Record mismatches before comparing results. |
| T2 | Return 1024 for A and 1536 for B at 16000 Hz. |
| T3 | Accept each exact size and reject one byte less. |
| T4 | Use the same descriptor throughout. Never open after a query or allocation failure. |

Remove T3 from `rerun` in a scratch copy of the change record to reproduce a
missing downstream check. Expect exit 1. A successful comparison establishes
consistency of the proposed scope. Running the tests against an implementation
and accepting the revision remain separate steps.
