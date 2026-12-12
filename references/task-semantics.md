# Task semantics

Use these as questions to answer from source and reference behavior. Add types
and fields for a new algorithm when needed. A common semantic type can have
different memory representations on different target profiles.

Use the relevant categories below for individual or composed algorithms.
For other data types derive equivalent questions from the actual consumer,
including representation, ownership, progress and transfer semantics.

| Category | Example tasks | Public contract focus |
| --- | --- | --- |
| Image | Classification, detection, segmentation, tracking | Image/video buffers, pixel layout, strides, coordinates and frame identity |
| Text | Classification, entity extraction, embedding, generation | Encoding, lengths, text/token semantics, offsets and session state |
| Speech | VAD, wakeup, ASR, TTS, AEC, enhancement, speaker tasks | Audio/text inputs as appropriate, sample/time units, channels and stream lifecycle |

Use [cfg extraction](cfg-design.md) for preprocessing/postprocessing controls
and paper hyperparameters in each category. Consult an industry API's official
header or documentation before borrowing a design pattern. Record its version,
the chosen pattern and any adaptation required by the algorithm and target.
Ground semantic transformations such as clipping boxes, normalizing text,
padding audio and breaking score ties in the selected reference. An industry
interface example supplies API patterns while the task evidence supplies these
algorithm decisions. Record missing semantics explicitly before implementing them.

## Speech and audio

| Contract | Details to resolve |
| --- | --- |
| Audio input/output | PCM numeric format and scale, endian, sample rate, channels and channel order, interleaved/planar layout, count per channel, strides and timestamps |
| VAD / keyword events | Frame probability or segment/event result, threshold/defaults, sample-index or time units, boundary convention, time origin and delayed finalization |
| ASR | Text encoding, token/word timestamps when available, accumulated vs incremental text, provisional vs final results, end-of-utterance behavior |
| AEC / enhancement | Microphone and reference channels, synchronization/delay, consumed and produced frames, algorithmic delay and tail draining |
| TTS | Text normalization, voice/language resources, output sample rate/channels, chunk ownership, completion and cancellation |
| Speaker / embedding | Segment scope, vector dimension/normalization, label mapping and score meaning |

Preserve short-input behavior, context windows, overlap and tail handling.
If an algorithm requires a minimum frame count, expose buffering/progress or
the documented rejection. Legitimate silence can produce zero speech segments
after positive input consumption. Report that separately from zero processing.
Use exact sample indices where appropriate and convert to time with an explicit
timebase. Repeated floating-point addition should not define accumulated timing.
The original algorithm determines whether streaming is possible.
Check time conversion after any clamp to input duration: an open-tail endpoint
can be an arbitrary sample index even if earlier boundaries use a frame grid.
Record the exact rounding rule; use odd sample counts as design probes.
[sherpa-onnx C API](https://github.com/k2-fsa/sherpa-onnx/blob/master/sherpa-onnx/c-api/c-api.h)
[Picovoice Cobra](https://picovoice.ai/docs/api/cobra-c/)

## Language and text

Specify encoding and byte length, treatment of embedded NUL and invalid UTF-8,
normalization, batch boundaries and sequence limits. Define truncation explicitly.
Text length in bytes, Unicode code points and model tokens are separate values.

For entity spans and answers, state the offset unit, inclusive/exclusive bounds
and which original or normalized string they index. Preserve an alignment map
when normalization changes positions. A C adapter for a Python API must convert
offsets deliberately. For classification, record labels, score meaning and
multi-label behavior. For embeddings, document dimension and normalization.
For generation, define tokenizer/model pairing, context length, session state,
sampling defaults and termination. Token chunks can split UTF-8 characters,
so specify whether the API returns token IDs, raw bytes or complete text chunks.
Bound retained history and result storage on firmware.
For ASR as well as text generation, derive special-token filtering from the
selected decoding path. A token named EOS, blank or unknown is not by itself
evidence that every output representation removes it. Check token arrays,
display text and termination independently.
[Hugging Face task contracts](https://huggingface.co/docs/transformers/en/main_classes/pipelines)

## Images and video

Describe dimensions, pixel format/color space/range, plane pointers and sizes,
row/pixel strides, crop, orientation and memory kind. Declare supported layouts
and any conversions. A borrowed image can be accepted only when its accessible
extent covers every required plane and stride.

For detections/landmarks, define source vs model coordinates, pixels vs normalized
coordinates, box representation and edge convention. Record resize, letterbox,
crop and rotation mappings back to the caller's image. Specify scores, labels,
count, ordering and caller capacity. Segmentation includes mask dimensions,
pixel/bit representation, stride, coordinate mapping and class IDs. Tracking
adds frame identity, timestamp and per-stream state. GPU/NPU handles require a
platform adapter with synchronization and ownership semantics.
Bind default resize/padding and scores to the selected wrapper/entry point and
model. Keep other SDK or paper defaults as alternate profiles. The minimum
public call sequence must pair the selected model with its required dimensions;
adding an unverified transform to make a sample fit is a semantic change. A
later implementation Demo must follow this contract.
[YuNet result semantics](https://docs.opencv.org/4.x/df/d20/classcv_1_1FaceDetectorYN.html)

## Composed algorithms

Use the [handoff checks](caller-workflows.md#handoffs) at actual component
boundaries. Preserve exact source positions for indexing, separately from
display values. A conversion can be correct for reporting but lossy for
the next algorithm. Verify the consumer's input on a concrete example.

Keep input-specified business logic. Document each edge's type, clock/unit,
ownership and synchronization, plus conversion nodes, buffering and end-of-stream
propagation. A VAD segment needs its original time offset when passed to ASR.
Multistream fusion needs a policy for missing, late and out-of-order inputs.
Distinguish current absence of output from a completed stream.
[MediaPipe timestamped ports](https://developers.google.com/edge/mediapipe/framework/framework_concepts/framework_concepts)
