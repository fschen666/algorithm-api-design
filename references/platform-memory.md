# Platform and memory decisions

## Capability record

Record the target chip name/type, OS version and build options, deployment mode, CPU ABI and
endianness, pointer width, available memory regions, allocator and runtime
version. Cite existing target profiles, board observations, runtime headers and
linker maps when available. Keep unknowns explicit.

Resolve chip details through the configured internal profile and authorized
runtime/toolchain evidence. Keep shared design artifacts within the workflow's
disclosure policy. A chip or OS label supplies a lookup key for these facts.

| Target fact | API/cfg/resource consequence |
| --- | --- |
| CPU ABI, pointer width, endianness and toolchain | Public type widths, struct alignment, calling convention and header/library compatibility |
| Accessible RAM/Flash regions and allocation policy | Resource address/length or loader contract, workspace sizing, caller/library ownership and release operations |
| Selected CPU/DSP/NPU/GPU runtime capabilities | Supported execution selection, buffer memory kind, alignment, copies and synchronization/completion behavior |
| OS filesystem and asset services | Path/descriptor, asset adapter, memory or read-callback initialization |
| OS scheduling, thread and interrupt context | Synchronous/asynchronous calls, per-instance serialization, callback context and cancellation lifetime |
| OS loader and firmware linkage | Static/shared library delivery, dependencies, symbol visibility and resource sections |

Keep algorithm semantics common across supported profiles. Express necessary
platform differences through initialization options, resource/buffer descriptors
or platform adapters. Expose only runtime-supported cfg choices and specify
reinitialization requirements. Processor speed or available accelerators alone
leave their runtime support and integration contract unresolved.

| Capability | Questions that affect the API |
| --- | --- |
| Filesystem | Which paths or handles are accessible? Are resources read-only? Is seeking supported? Is temporary storage permitted? |
| Memory | Is heap use allowed at initialization, during processing, or never? Who owns pools? What alignment and memory bank does each allocation need? |
| Addressability | Can CPU and accelerator both read the resource? Are DMA mapping, cache maintenance or copies required? |
| Execution | Synchronous or asynchronous? Threads available? Calls from a task or ISR? One stream or multiple concurrent instances? |
| Runtime | File, memory or reader loader? Retains original bytes, copies, decompresses or pre-packs? Allocates internally? |
| Delivery | Shared library and files, static archive plus linked assets, or separately loaded resource region? How are ABI and resource versions matched? |

Linux application deployments often support files and a process heap. Confirm
permissions and limits for the actual deployment. Android assets may be
compressed and available through an asset API. Model readers that accept only
filenames need an accessible extracted file or a different verified loader.
Account for its lifetime and storage. OpenHarmony capabilities depend on the
system profile and build. LiteOS/RTOS configurations may include filesystems and
dynamic allocators. Inspect the configuration before selecting a contract.
[Android asset API](https://developer.android.com/ndk/reference/group/asset)
[LiteOS configuration and memory guide](https://gitee.com/LiteOS/LiteOS/blob/master/doc/LiteOS_Kernel_Developer_Guide.md)

## Resource loading

| Selected strategy | Design obligations |
| --- | --- |
| File or descriptor | Specify base-directory resolution, required seek behavior, length bounds, file/descriptor ownership and closing time. Account for backend reads and copies. |
| Borrowed immutable bytes | Supply address and length, required alignment and accessible memory kind. Define how long the bytes remain valid and whether the backend keeps another representation. |
| Owned copy | Identify the allocator and release operation. Include both source and copy while they coexist during initialization. |
| Linker-embedded data | Specify section, alignment, symbol/length binding and startup placement. Check whether the linker/startup copies the data to RAM. |
| Read callback or block device | Use only when the runtime actually supports its read/seek pattern, or explicitly implement bounded staging. Define short reads, EOF, error propagation and callback lifetime. |
| Mapped memory | Verify mapping availability, backing lifetime, access permissions and device visibility. CPU addressability alone gives no accelerator-access guarantee. |

For a no-filesystem profile, choose memory-backed resources or a supported
reader. A memory-loading runtime must exist or be implemented and validated.
An initializer taking an address cannot make a filename-only backend load bytes.

Resources loaded together with firmware need a documented load address,
execution address, length and alignment. Prefer a loader/linker-provided symbol
or resource table. Position-independent packages can use checked offsets and
lengths relative to a supplied base. Persisted data uses explicit field widths
and endianness. Native pointers and compiler struct padding belong to the
in-process ABI only.

Check compression, encryption and model conversion for intermediate buffers.
Writable backend state belongs in writable memory. Immutable weights may be
shared across instances only where supported. Hashes identify bytes. Runtime
format/version validation determines whether those bytes are usable.

## Allocation and lifetime

Choose the least complex strategy that the target and runtime actually support.

- A heap-capable process can use library-owned allocations with matching destroy
  functions. If custom allocators are exposed, specify alignment, failure,
  threading, user context and matching free behavior.
- An init-only allocation profile must account for backend lazy allocations,
  first inference, new shapes and result creation. Warm-up qualifies only the
  shapes and paths it exercises.
- A no-heap profile can accept caller-provided instance/workspace/result memory.
  Specify sizes, alignments, permitted regions, lifetimes and overlap rules.
  A sizing operation states which cfg/resources it needs, whether it allocates,
  and whether it returns a proven bound or an estimate. Dynamic results require
  a bound, incremental draining or explicit capacity failure.

A caller arena covers only allocations actually routed through it. Include
allocations in the inference backend, operators, preprocessing, postprocessing
and serialization. If the backend cannot meet the selected policy, report that
profile as unsupported and identify the required adaptation.

For asynchronous execution, keep buffers and resources valid until completion
or acknowledged cancellation. Destruction must specify how in-flight work is
settled. For synchronous execution, state input consumption and result lifetime
on return. Initialize partially constructed handles to a known state and roll
back acquired resources on failure. Document reset's effect on queued output.

## Memory accounting

List bytes and lifetime for resource storage, retained resource buffers,
decoded/pre-packed weights, persistent state, scratch, input/output queues,
per-thread stack, DMA staging and alignment/pool overhead. Compute peak from
simultaneously live allocations in each memory region, including initialization.
Resource storage and runtime placement may refer to the same mapped bytes or
to distinct copies. Report both relationships explicitly.

Keep one allocation ledger: item ID, size formula, region, owner, live interval,
maximum supported workload and evidence (measured/derived/estimated/unknown).
Calculate examples and summary totals from it, including caller result copies.
Mark typical cases separately from proven maxima. Do not add allocations that
never overlap or omit buffers that do. State units explicitly (bytes, KiB/MiB
or decimal MB). Unknown backend memory prevents a proven whole-process bound
even when all library-owned buffers have known sizes.

For streaming algorithms, account for retained input history, tokens, results and
cache growth over the supported stream lifetime. For chunked offline algorithms,
inspect whole-input buffers and feature extraction as well as inference chunks.
Derive memory bounds from allocations and lifetimes, and validate them with long
inputs or documented limits. Include runtime allocations during steady-state
processing even when the algorithm's own workspace is preallocated.

External Flash capacity cannot satisfy a requirement for all weights resident
in internal SRAM. File size alone cannot determine RAM usage. A CPU route,
quantization or weight streaming remains an alternative until its runtime
support and algorithm consistency are established. Preserve the workflow's
policy for missing optional budgets and skipped preliminary assessments.

Do not infer a runtime RAM lower bound from the model file size or constant RSS
from static tensor shapes. Warm-up does not prove all future paths allocation
free. Confirm file/borrowed-buffer retention using the selected loader version;
where unknown, state a conservative lifetime and the verification needed.

An arena-based backend is a concrete reference for bounded execution. Check the
selected version's persistent and temporary allocation behavior.
[TensorFlow Lite Micro memory design](https://opensecura.googlesource.com/3p/tensorflow/tflite-micro/+/801e6644bf6caad2ad2f09cdd41f2f634ce73570/tensorflow/lite/micro/docs/memory_management.md)
