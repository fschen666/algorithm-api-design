# API, cfg and resource contract

## Public library interface

Resolve caller requirements and the selected reference profile using
[inputs and baseline](inputs-and-baseline.md). Maintain one authoritative
operation table with contract IDs, preconditions, success/failure postconditions,
invariants, ownership and next legal calls. Link requirements and tests; the
header, prose and minimum call sequence must agree with these decisions.

Inspect the source algorithm's real operations and existing consumers first.
Preserve an existing required business ABI and identify adaptations behind it.
For a new interface use an algorithm-specific prefix, opaque instance state,
typed inputs and results, and explicit status codes. Choose an ABI versioning
strategy appropriate to the delivery. Public extensible structs can carry a
size/version with defined handling of smaller records and unknown fields.
Opaque config objects are another option. Fixed firmware builds can use a
versioned header and library pair without reflection machinery.

Match the caller's actual language. For C callers specify C-compatible types,
linkage and initialization. If C++ callers share this binary interface,
provide C linkage guards and check default initializers in both languages.
For a native C++ interface specify the language level, ownership and move
or copy behavior, exception policy and library ABI assumptions. An RAII
wrapper can own a C handle. Define who destroys it and how failures propagate
without exceptions crossing a C callback. Require no second binding unless
the caller needs one.

For every public function record valid state, input representation, lengths,
nullability, consumed data, output capacity and count, ownership, failure effects
and thread behavior. Separate algorithm failure from valid empty results.
Specify whether independent instances can run concurrently and whether calls
on one instance require serialization.

Include getters, reset and destroy in that rule. A synchronous call does not
make concurrent destruction safe. If destroy can overlap processing, specify
the synchronization and completion mechanism; otherwise forbid overlap
consistently. Do not promise detection of a freed raw C handle unless there is
an actual lifetime-tracking mechanism.

Select only lifecycle operations supported by the algorithm. A typical streaming
contract initializes state, accepts samples, drains available results, signals
end-of-input, drains final results, optionally resets and releases. Stateful
offline models may require the whole sequence. Establish latency and context
requirements before exposing partial results.

Synchronous versus asynchronous completion is independent of single-request,
streaming or event delivery. For deferred work define the acceptance point,
request identity, maximum outstanding work, ordering and callback context.
Specify borrowed storage through completion or acknowledged cancellation,
what happens when cancellation races with completion, and the last point at
which callbacks can arrive. For streams distinguish end-of-input from final
drain. For events distinguish replaceable snapshots from irreversible deltas.
Avoid imposing handles, callbacks or queues on a pure synchronous operation.

Choose raw image, text or audio inputs for callers that own those data. Make
file decoding a downstream adapter responsibility when callers need a buffer
API. A file-based algorithm can retain its file entry point with that scope
stated. Specify preprocessing/postprocessing and which conversion the future
adapter owns. Do not implement those conversions as part of API design.

Variable output needs a precise retry contract. Choose one supported behavior,
such as failure before input consumption, or committed processing with results
queued for later draining. Define consumed/produced counts and how a caller
continues without duplicating input or dropping queued results. For no-heap
profiles, include bounded queue capacity and backpressure. Result memory must
have a documented validity interval and release/reuse operation.

Commit completion only after processing succeeds. Define recovery after partial
consumption or runtime failure, including whether reset is required and whether
previous results remain valid. Ensure a repeated finish call reports a prior
failure accurately. Use capacity/count or borrowed-result contracts when large
fixed result arrays would burden callers, and account for any full-result copies.

Distinguish precondition rejection from a failure after partial progress. An
error description saying "state unchanged" cannot coexist with a blanket
"any error enters FAILED" rule. List every operation allowed in a failed state,
including result draining if supported. Specify the minimum accepted record
size and treatment of trailing fields once; do not claim both shorter-record
compatibility and mandatory full-record size.

For each error, identify the public signals that distinguish it, including
prior observable state, progress, callbacks and the status domain. Describe
the next safe action from the caller's perspective. If identical observations
require incompatible actions, report the conflicting rules and route a
correction through [iteration](iteration.md). Follow
[recovery and delivery](caller-workflows.md#recovery-and-delivery) for
partial commits, queued or provisional results and downstream errors.

Byte lengths and element counts have different units. Check multiplication and
offset arithmetic before access. Distinguish samples per channel from total
samples and strides from tightly packed dimensions. Cross-language bindings
must preserve widths, calling convention and alignment for the selected ABI.
Use explicit serialization for persisted/wire formats.

## Extensible inputs and outputs

Reuse semantic types where they fit the algorithm. For a new result such as
a relation graph or complex-valued field, define a namespaced type and schema
version, its fields, layout and references. Describe required and optional
ports and variable cardinality. Define unsupported-version behavior.

Use capability/type descriptors when dynamic plugin discovery is needed.
For fixed deployments, generated typed C declarations can express the same
contract. Preserve semantics through adapters using explicit unit or coordinate
conversions. Shape and dtype alone cannot describe a semantic result.
UIMA and OpenVX offer examples of extensible types and declared parameters.
[UIMA](https://docs.oasis-open.org/uima/v1.0/uima-v1.0.html)
[OpenVX](https://www.khronos.org/files/openvx-13-reference-card.pdf)

## cfg

Use [cfg extraction and classification](cfg-design.md) to derive fields from
the preprocessing/postprocessing implementation and available paper experiments.
Include the extraction record alongside the final public cfg declaration.

For each field specify type, unit, default and its source, allowed values,
cross-field constraints, initialization/runtime mutability and effect on
outputs or memory. Distinguish omitted values from valid zero and false.
Give new structs an explicit default initializer when zero initialization does
not reproduce algorithm defaults. Validate cfg before creating partial state.

Application configuration files may use the project's existing JSON/YAML/etc.
format and convert to a typed C configuration. Embedded callers can pass typed
configuration directly, or use a validated packed representation when needed.
Record the resource ID separately from its deployment locator. Persisted cfg
holds logical values and resource identities.

Changing sample rate, tensor shape, backend or model can require reinitialization
and new workspace sizing. A threshold may be mutable when the implementation
supports it. State the safe update boundary and failure behavior. Consistency
comparisons bind the effective cfg, preprocessing and postprocessing settings.
Preserve original defaults unless the user or verified optimization changes them.

## Resource inventory

For each required model, normalization table, tokenizer, label map, dictionary,
filter table or calibration file, record the following in the existing manifest.

| Field group | Content |
| --- | --- |
| Identity and provenance | Logical ID, source version, content size/hash, pinned parent-tree identity and relative member when applicable |
| Meaning | Role, format/version, associated model or algorithm version and whether required |
| Deployment | File/asset/member/section/offset locator, storage region and packaged size |
| Runtime | Loader, retained vs copied bytes, alignment, memory region, mutability and lifetime |

Discover resources actually consumed by the source path, including companions
outside the primary checkpoint. Model/tokenizer/labels/normalization must match.
Conversion creates a new identified resource with source provenance and a
consistency result. A model-free algorithm can have an empty resource inventory.

Check the existing loader, bundle format and packaging tool before designing a
new layout. Preserve required format compatibility and use the supported resource
replacement operation. Validate resource-set compatibility at the documented
integration boundary, including model/normalizer dimensions and vocabulary ID
coverage. Record which checks run during packaging, initialization and execution.

A pinned directory member has a parent identity and relative path. When a tool
requires a standalone material ID, use its documented registration/extraction
operation. Verify the extracted bytes against the member before binding the ID.
If the tool lacks that capability, report the tool/schema gap with the existing
member reference. Preserve the enclosing workflow's immutable evidence and
response boundaries.

## Demo and validation

Record a short consumer call sequence or pseudocode to clarify API defaults,
ownership, process/drain/finish, error handling and cleanup. Do not implement
the application's file/image/audio decoder, format conversion, CLI or full
Demo adapter in this design skill. If the user supplies an existing adapter,
review it separately as an implementation artifact.

Use the selected reference profile's actual arguments and model in the minimum
call sequence. If an existing adapter is supplied for review, classify parser,
cleanup and packaging defects as implementation findings. Otherwise record
adapter acceptance cases, including bits/bytes, short reads and optional CLI
arguments, without writing a complete Demo. A declaration-only stub proves
neither algorithm behavior nor adapter correctness.

Check the contract against a representative positive case, valid empty case, partial final input,
small output buffer, reset/repeated use, resource mismatch and initialization
failure where applicable. Specify observable work using consumed samples,
frames or tokens and completion state. Separate design evidence, optional
engineering checks and actual SDK or target execution. Use selected cases for
porting and the existing evaluation workflow for full datasets.

For a design handoff, list the implementation package contents and acceptance
checks without creating the library, adapters, build helpers or packaged Demo.
Classify adapter findings separately from API-contract and algorithm-semantic
findings.
When a separate implementation task is requested, its developer README should
include target/toolchain requirements, dependencies, build/link commands,
resource layout and API usage. Verify the actual package and Demo in that
implementation phase.

Use [validation](validation.md) for phase-specific checks and readiness
assessment; do not mark implementation or target tests passed at design time.
