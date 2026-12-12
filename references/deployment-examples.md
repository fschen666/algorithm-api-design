# Deployment decisions

These examples show decisions and counterchecks. The task's actual source,
runtime and target capabilities determine the delivered signatures and files.

## Linux application with file resources

A VAD library runs in a Linux process. Its selected runtime opens a model file
and its loader retains parsed weights. A reasonable implementation package is
a public C header, shared library, model and CMVN resources, cfg defaults and a
Demo. The initializer can accept resource paths relative to a supplied package
base. The processing interface accepts PCM buffers and returns typed segments.
A later implementation Demo may read WAV and convert it to the declared PCM
format; during API design, specify this adapter behavior and show the public
calls without implementing the file reader.

Document where the model path must remain valid and when file handles close.
Account for runtime weight copies, initialization scratch and heap-owned results.
Reject a promised no-heap/zero-copy profile if the backend cannot provide it.
If mmap is chosen, verify backend support and retain the mapping for the
required lifetime. A memory initializer is useful only with a supported loader.

## LiteOS firmware with linked resources

A CPU VAD build has no filesystem and permits no heap allocation. Its runtime
accepts read-only mapped weights and caller-provided workspace. Choose a static
library and a resource section with known alignment. The firmware passes a
resource address/length plus instance, workspace and output buffers. Supply
cfg defaults as typed C values. The implementation-phase firmware Demo
processes an embedded PCM fixture and checks typed results through the same
public interface. The design phase records this acceptance case and minimum
API call sequence without implementing the Demo.

Record linker placement and startup copy behavior. Count RAM-resident state,
scratch, queues and stack separately from Flash-resident weights. The size query
uses verified resource metadata and selected cfg without hidden allocation.
If results exceed the output array, preserve queued results or reject before
consumption according to the chosen contract. End-of-input drains residual
state before resources and workspaces can be reused.

For an NPU variant, recheck addressability. A 600 KiB model in external Flash
cannot fit a backend requiring all weights in 256 KiB internal SRAM. That
particular route is infeasible. CPU mapped access, smaller models or streamed
weights require separate supported implementations and verification.

## LiteOS firmware with a filesystem

A different LiteOS build has files and permits allocation at initialization.
A file-based loader is valid if its runtime dependencies are available. Load
once, validate resources and allocate bounded persistent state before starting
processing. Check first-call/lazy allocations. The OS label alone does not
justify either mandatory embedding or unrestricted heap use.

## Packed firmware resource bundle

When deployment loads code and resources into memory together, inspect the
existing resource format, loader and packaging tools. Use the existing layout
and supported replacement operation where compatibility is required. Record
nested resource relationships and validate the rebuilt package with its loader.

For a new format, define a small versioned resource table with logical IDs,
offsets, lengths, formats and required alignment. Check every extent against the
supplied bundle size with overflow-safe
arithmetic, plus actual base-address alignment and memory accessibility. Define
which region owns the table and payload and when it can be unloaded. Validate
resource/model associations before initialization. Keep optional decompression
and DMA copies visible in peak memory accounting.

## New language or image result type

An unfamiliar algorithm can return a typed relation graph. Define node/edge
record schemas, identifier scope and version, and bounded array ownership.
Generate matching C declarations and cfg/resource descriptions. Dynamic plugin
consumers can query the descriptor. Fixed firmware consumers can compile the
same typed contract directly. A generic descriptor can coexist with ergonomic
task-specific functions.
