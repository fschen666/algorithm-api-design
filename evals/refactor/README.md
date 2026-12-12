# Algorithm refactoring regression suite

The test subject is the API design decision. All examples use the same
[locator v1 contract](../../examples/capacity/README.md),
[header](../../examples/capacity/api.h) and [original caller](../../examples/capacity/caller.c).
The synthetic C files here are evaluation fixtures only.

## Run the deterministic checks

From the skill root run

```sh
python3 -B -m unittest discover -s evals -p 'test_refactor.py' -v
```

[Four checks](../test_refactor.py) exercise the existing contract and revision
checker with Python alone. Three additional checks use a native C11 compiler
named `cc` and run temporary binaries. They skip when `cc` is absent.
The suite expects the negative controls to fail in specific ways.

| Case | Change | Decision to test | Independent evidence |
| --- | --- | --- | --- |
| T | [Old implementation](before.c) becomes [two private passes](split.c) | Keep the public operation and version | Compile the client once, relink the same object with both versions, and compare ten [probe inputs](probe.c) to explicit expectations. Reject a version-only revision. |
| U | [One pass](single_pass.c) still compiles | Report implementation regressions and preserve the contract | Isolate a dropped equality match and a write on shortage. Check the existing retry trace separately. |
| V | Replace the old symbol with a source alias | Block removal under the binary compatibility requirement | A macro redirects the rebuilt client. Linking the old object fails on the original symbol. Reject a frozen decision edit. |
| W | Two clients need different thresholds | Propose a separate per-call operation and preserve v1 | Check the revision scope and reject omitted caller isolation coverage. Replay the new behavior by hand. |

### Why two failing inputs matter

With one slot and input `[2, 3, 7]`, the single-pass candidate reports success
for just one hit. This masks a second error. Use two separate controls.

| Input | Capacity | Required v1 observation | Faulty observation |
| --- | ---: | --- | --- |
| `[3]` | 1 | OK, count 1, index 0 | OK, count 0 |
| `[4, 5]` | 1 | SPACE, count 2, sentinel 999 intact | SPACE, count 2, sentinel overwritten with 0 |

For W the same input `[2, 3, 7]` yields indices `[0, 1, 2]` at threshold 0,
`[1, 2]` at 3 and `[2]` at 5. With one slot the first client must be able
to retry after the other client completes, with no change to its threshold.
Testing an actual extension for races requires an implementation.

## Evaluate the skill separately

Follow [the evaluation procedure](../scenarios.md) for cases T–W
(IDs 20–23 in [evals.json](../evals.json)). Give a fresh session the skill
instructions, the prompt and just that case's listed files. Withhold this
guide, the expected output, the test code and the grading assertions.
Compare answers against each assertion with concrete observations.
Mark missing evidence as partial. Record the original answer before corrections.

The C checks exercise a host object and small synthetic inputs. A full binary
compatibility assessment still needs the released client and replacement
library on their intended ABI. Real stack use and latency require measurements.
A passing fixture suite does not grade an agent's answer.
