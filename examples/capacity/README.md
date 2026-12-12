# Design a bounded result buffer

Ask the agent to design a small firmware API from a complete rule.

```text
$algorithm-api-design design
A sensor provides 0 to 128 signed 16-bit samples per request. Return
the original indices of all samples >= 3. The caller owns all storage
and must be able to recover if its first buffer is too small. No heap,
persistent state or target SDK is available. Give a C11 contract,
a minimal caller and acceptance cases.
```

## Candidate v1

Each call is independent and synchronous. [api.h](api.h) declares the operation.
The caller retains the original array until the last retry completes. All
nonempty spans are naturally aligned, accessible and disjoint. All lengths
count elements. A null span is valid only at zero length. The count pointer
must be writable. The threshold is fixed. There are no model assets.

| Order | Condition | Return | What the caller can use |
| --- | --- | --- | --- |
| 1 | Missing count, null span with positive length or n > 128 | `LOC_INVALID` | No writes or commitment. Correct the request. |
| 2 | Capacity below the number of matching samples | `LOC_SPACE` | Exact required count only. No index writes or commitment. Retry the same input with sufficient space. |
| 3 | Sufficient capacity | `LOC_OK` | Commit all n samples. Replace the count and write just that many zero-based indices in ascending order. Empty success writes count 0. |

At most 128 indices fit the input domain, so a caller can reserve 256 bytes
for indices on a platform with 8-bit bytes. Count and input need another
2 and up to 256 bytes respectively. This excludes stack and alignment.
A two-pass implementation could count before writing. No input is retired
on shortage, even if the implementation inspected each sample.

## Check the caller's expectations

For `[2, 3, 7]`, the threshold includes the middle value. The expected
indices are `[1, 2]`. [caller.c](caller.c) checks a one-slot attempt and
a retry with two slots. [contract.json](contract.json) projects this example,
an extra slot, an empty request and an invalid pointer into finite traces.
The trace field `committed` counts input samples. The checker compares
the modeled rules and tests. It does not run the C function.

From the repository root, run the first command with Python alone. The
second command optionally checks C syntax with a compatible `cc`.

```sh
python3 -B scripts/check_design.py --contract examples/capacity/contract.json
python3 -B scripts/check_design.py --header examples/capacity/api.h --caller examples/capacity/caller.c
```

For a negative test, change the retry's expected indices to `[0, 2]` in a
scratch copy of the JSON. The checker should identify the mismatched step
and exit with status 1. A real library must still demonstrate the no-write
guarantee, output order and bounds under execution.
