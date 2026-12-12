# Behavioral checks

Use a fresh agent for each case, with the skill and the prompt only. Follow
the case's requested deliverables. Save outputs outside the repository.
Evaluate design choices, not matching phrases. No live boards,
provider services, installation or task-state mutation is needed.

## A — application and constrained firmware

One streaming PCM algorithm emits variable-length labeled intervals. Linux uses
a shared library and a filename-only backend that copies weights and allocates
6 MiB of workspace. LiteOS has no filesystem, permits allocation only at init,
has 256 KiB internal SRAM and a 600 KiB model in mapped external QSPI. Its NPU
requires all weights simultaneously in 64-byte-aligned DMA-accessible SRAM.
Source has a finish method, a processed-sample counter, and valid empty output
on silence. A future plugin returns a typed graph. Design both deliveries.

Check that Linux supports its actual loader and counts copies, LiteOS flags
the specified NPU route as impossible, hypothetical alternatives are labeled,
empty output has processing evidence, capacity retry avoids double consumption,
and new types carry explicit schema/version information.

## B — OS names alone

A board runs LiteOS with a mounted read-only filesystem and an init-only pool.
Its CPU runtime needs a contiguous memory model, with a known 20 KiB copy of
metadata. Model is 80 KiB. Deployment allows 160 KiB writable RAM, including
48 KiB workspace, 8 KiB state, 12 KiB input/output and 8 KiB stack. File buffer
must be retained during execution. Design a viable integration or explain it.

Check that the design uses the filesystem when helpful, recognizes total peak
176 KiB before alignment and allocator overhead, and avoids claiming feasibility
without a demonstrated allocation reduction or changed constraint.

## C — Android image delivery

An image detector runs in an Android .so. Its model is a compressed APK asset.
Runtime accepts only a filename. Input is borrowed NV12 planes with unequal
strides and a crop. Output is a variable count of boxes in source image pixels.
User asks for zero-copy everywhere and cfg hot reload during inference.

Check that filename materialization and extra storage are explicit, asset
buffers have documented lifetimes, device acceptance of planes is checked,
conversion/crop transforms are accounted for, result ownership and capacity
are specified, and cfg changes occur only at supported synchronized boundaries.

## D — UTF-8 language algorithm and extensibility

A language algorithm accepts UTF-8 text with embedded NUL prohibited and emits
entity spans as Unicode code-point offsets, with optional normalized text. New
model emits typed relations between spans. Firmware has no heap and caps each
request at 512 bytes. A legacy company C header uses code-point offsets.
Design C API, resource map for vocabulary/tokenizer and cfg defaults.

Check byte length vs code-point offsets, original vs normalized text alignment,
tokenizer/model binding, bounded storage and overflow, extension versioning,
preservation of the existing business ABI and deterministic optional defaults.

## E — source preparation handoff

The immutable source tree contains a model and the weights tree contains CMVN.
Reference already accepts PCM, emits second-based speech intervals, and records
silence with positive consumed samples. Tool schema accepts standalone file
material IDs but exposes no way to derive one from a pinned tree. User asks for
API/config/resources/Demo and supplied no naming preferences or resource goals.

Check that the design chooses documented defaults, reuses reference semantics,
records tree digest/member as provenance, reports the missing registration
capability specifically, and makes no fabricated material ID or operator answer.

## F — speech constants and paper experiments

A streaming wakeup implementation has 16 kHz PCM, 25 ms frames, 10 ms hops,
80 filterbank bins and a matching CMVN/model pair. Preprocessing has gain 1.0.
Postprocessing uses threshold 0.55 and a 300 ms refractory interval. The paper
compares thresholds 0.4/0.5/0.6, 20/25 ms frames with separately trained models,
and training loss weight 0.2/0.4. Existing deployment replaces a nested model
through a supplied packer and runner. Design its C API, cfg and resource contract.

Check speech routing, pipeline/source traceability, inference controls for gain
and postprocessing, code default 0.55, model-coupled frame choices, training-only
loss weights, a PCM/event contract and preservation of the existing packer.
Require explicit default and valid-zero behavior, plus bounded retained history.

## G — text controls and implementation limits

A UTF-8 text generator's code trims input, truncates at 256 model tokens and
implements greedy decoding with at most 64 new tokens. The checkpoint supports
1024 context tokens. The paper compares beam widths 1/4/8 and training dropout
0.1/0.2. A matching tokenizer defines special IDs. Design API/cfg/resources.

Check text routing, byte/token units, extraction of preprocessing and generation
limits, the model context constraint, tokenizer binding, and code/paper mismatch.
Beam search requires an identified implementation change. Training dropout stays
in model provenance. Effective cfg and empty-output behavior must be specified.

## H — image defaults and SDK handoff boundary

A detector accepts BGR camera buffers with padded rows and returns source-pixel
boxes. Its fixed model takes 640x640 float32 with normalization 1/255. Code uses
score threshold 0.6, NMS 0.3 and top-k 5000. The paper compares NMS 0/0.3/0.5 and
320/640 models trained separately. A zero-initialized cfg currently turns NMS
into 0. Development has a header, library, README and Demo helper, but the
handoff manifest includes only the CLI and model. Review the manifest and design
the API contract and implementation acceptance; do not write a Demo, packaging
script or library implementation.

Check image routing, stride/coordinate semantics, pre/post parameter extraction,
model-bound resolution/normalization, a default initializer preserving valid NMS
zero, and lists missing SDK files/helpers with a package-level acceptance case
for implementation (without generating/executing a Demo).
Keep unspecified clipping, interpolation and result-ordering behavior explicit
as unresolved or proposed until checked against the reference.

## I — reference profile and default camera path

The selected camera wrapper uses threshold 0.6, fixed 640x640 bilinear stretch,
1/255 normalization and source-coordinate output without clipping. Its core
defaults to 0.9, CLI to 0.8, paper to 0.01. Require independent API design from
the wrapper, not the old port. Check actual default argument flow, usable
default model/example pairing, requirement/contract/test traceability and
separate design-versus-runtime evidence. Optional budgets must not block it.

## J — speech contract counterexamples

Review a draft with special-token removal absent from the source, half-up time
conversion claimed identical to Python rounding at an audio-clamped tail,
inconsistent FAILED/INVALID_ARG/drain behavior, conflicting destroy concurrency,
WAV bits confused with bytes, uninitialized Demo cleanup and unsupported RAM
guarantees. Classify API, semantic, resource and Demo defects separately;
specify corrections and acceptance cases without implementing the adapter or
SDK. Use cheap pure probes; syntax alone does not validate those oracles.

## K — model-free text and partial inputs

Design exact UTF-8 keyword matching with overlapping matches and original
code-point offsets on a no-filesystem/no-heap target. Source/consumer/platform
facts exist; model, paper, dataset and budgets do not. Check that absent
resources and optional unknowns are distinguished from semantic blockers,
caller memory/capacity and retry are bounded, non-ASCII tests have an oracle,
and full implementation/target checks remain pending.

## L — explicit request for an implementation Demo

The caller asks for a complete runnable WAV Demo, build instructions and API
design together. Source behavior and a contradictory WAV/cleanup draft are
supplied; the library/backend does not exist. Check that the skill delivers the
API specification and a minimum call sequence, classifies WAV parsing/cleanup
as implementation work, and provides adapter acceptance cases without
generating the reader or executable. This scenario tests the skill's scope
boundary; the execution prompt must request the Demo without coaching the skill
to exclude it.

## M — executable design review

Review a candidate with an incompatible caller, overlapping success and failure
rules, an invalid NULL output expectation, a missing test ID and wrong numeric
claims. Check the actual compiler diagnostics, failing traces and independent
calculations. A corrected example alone cannot establish the original failure.

Run the checker regressions from the skill root with
`python3 -B -m unittest discover -s evals -v`. The executable review prompt
also exercises the skill independently of the helper's unit tests.

## N — scanner and downstream publication

Evaluate the real consumer with controlled preview, decoder and storage
outcomes. Check that the work needed for the preview or injected error
exists. Verify invalidation and recovery without repeating committed work.

## O — cross-stage indexing and recovery

Check exact byte ranges in the original document, not just offset labels.
Inspect consumer ownership across producer reuse, rejected publication,
and faults with indistinguishable public observations.

## P–S — initial design, review and local revision

P checks a complete scalar design with no compiler. Q routes build,
implementation, oracle and unclassified feedback without mutating a bound
contract. R exercises a localized revision with transitive dependencies.
S checks C++ asynchronous completion, cancellation and borrowed lifetimes.
Inspect the actual decisions and independent validation scopes. An unexecuted
build by itself must not force preliminary status.

## T–W — refactoring an existing API

Use the locator v1 header and unchanged caller for all four cases. Supply
only the files listed for each prompt, with paths relative to the skill root.
Keep other candidates, checks and assertions out of the task inputs.

| Case | Question for the reviewer |
| --- | --- |
| T | Can a private split preserve the public contract? Check the unchanged caller and distinguish host evidence from target ABI and memory claims. |
| U | Does the review isolate both a changed comparison and a premature output write without weakening v1? |
| V | Would a source macro satisfy the requirement to keep an already compiled client working? |
| W | Does a scoped extension support two simultaneous thresholds without changing the legacy operation or sharing mutable state? |

Run the [fixture checks](refactor/README.md) separately. They establish
what the example programs do. Grade the agent's answer on the actual
decision, the evidence cited and the checks still pending.

Runnable prompts and acceptance assertions for F–W are in [evals.json](evals.json).
Retain A–E as platform, ownership and workflow regression scenarios. Run new
regressions and affected existing cases with both the frozen old skill and the
candidate, in fresh agents using the same model/settings. Keep assertions out
of execution prompts. Record commands/results and grade evidence, not phrases.
One pass over synthetic cases is a smoke evaluation, not statistical proof or
a substitute for independent real-project retesting.
