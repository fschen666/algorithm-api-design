# Extracting and designing cfg

## Build the parameter inventory

Trace caller input, preprocessing, algorithm/model execution and postprocessing
through the selected source revision. Inspect defaults, config files, wrappers
and demos that contribute to the effective behavior. For each stage, collect
constants that affect quality, latency, throughput, memory or resource choice.

Bind the inventory to the selected [reference profile](inputs-and-baseline.md).
Trace explicit arguments through wrappers before reading lower-level defaults.
Record alternate profiles separately. Each entry needs a stable ID so its
requirement, API consumer and validation case can be linked without copying
the entire inventory into the header and narrative.

Read available paper methods, hyperparameter tables, ablations and comparison
experiments. Record section/table identifiers and the experimental conditions.
An experimental range supplies candidate values. Its applicability depends on
the selected model, resources and implementation. Label the effect as reported,
measured or inferred and keep the actual reference default when code differs.

| Category | Preprocessing candidates | Postprocessing candidates | Coupled resources and constraints |
| --- | --- | --- | --- |
| Image | Resize/crop policy, normalization, color conversion, input resolution | Score threshold, NMS threshold, candidate limit, mask threshold | Model input shape, channel order, training normalization, label map |
| Text | Normalization, truncation, sequence length, tokenizer options | Decode strategy, temperature, top-k/top-p, beam width, repetition penalty, stopping rules, classification threshold | Tokenizer/vocabulary, special token IDs, model context limit, available decoder |
| Speech | Frame length/shift, window, filterbank, gain, channel selection, normalization | Wakeup score/threshold, smoothing, debounce/refractory interval, VAD endpoints, ASR beam width and language-model weight | Sample rate, feature dimension, CMVN, acoustic model, dictionary and language model |

These are discovery prompts. Determine which controls the algorithm actually
implements, including model-free algorithms. Keep loop counters, buffer indexing
and serialization markers as implementation constants with their existing role.

Record each candidate in the design artifact using the project's existing format.

| Field | Required information |
| --- | --- |
| Identity | Name, category/task and pipeline stage |
| Evidence | Code path/symbol and revision, paper section/table, or supplied requirement |
| Meaning | Type, unit, effective default and source |
| Impact | Quality, latency or resource effect, and evidence strength |
| Decision | Exposed cfg field, initialization-only field, model-bound value, training value or internal constant, with rationale |
| Constraints | Range, cross-field dependencies and compatible resource versions |
| Application | Implementation consumer, safe update boundary, reinitialization or model replacement requirement |
| Validation | Default comparison and focused checks for changed values |

## Classify before exposing

1. Runtime controls can change at a documented safe boundary when the algorithm
   supports the change. Specify state/cache effects and the effective frame,
   request or utterance. Thresholds and decoding weights are common candidates.
2. Initialization controls require a new instance or an explicit reconfiguration
   operation. Recompute memory requirements and validate dependencies before
   applying them. Thread counts and workspace limits often belong here.
3. Model/resource-bound values must agree with the loaded artifact. Record them
   as resource metadata or validated initialization choices. Feature dimension,
   token IDs, normalization and image shape need evidence of supported variants
   before they become adjustable controls. Some models support dynamic shapes.
4. Training/architecture hyperparameters describe how a model was produced.
   Learning rate, training loss weights, layer count and training augmentation
   normally require training or a different model. Preserve their paper evidence
   in the model/design record. Expose only a supported inference-time mechanism.
5. Internal constants remain part of the implementation. Record the rationale
   for consequential candidates that stay fixed so the design is reviewable.

Configurability and exposure are separate: a resource path may be a public
initialization field while its classification remains resource-bound. Report
the inventory size and exposed-field count separately. A proposed API/cfg may
require new implementation, but an unsupported option must not be advertised
as already functional.

For a paper-only request, mark proposed controls and their implementation needs.
For an existing implementation, add a cfg field only with a corresponding
consumer or an explicitly identified implementation change. A planned field
becomes implemented only after its behavior is verified through the public API.

## Specify deterministic configuration behavior

Provide a typed default initializer when zero initialization differs from the
reference defaults. Preserve valid zero/false values. Use explicit presence or
documented sentinels for optional values, and reject invalid values with an error.
Check finite floating-point values, integer bounds and cross-field constraints.
Record units and valid ranges from implementation evidence or identified design
decisions. A paper sweep alone establishes tested values for its experiment.

Define what NULL cfg, omitted file fields and unknown fields mean. Map file
configuration to the same typed defaults and validation used by direct callers.
Apply updates atomically at the stated boundary. A rejected update preserves
the last valid configuration and state, or reports an explicit recovery state.

Keep semantic controls identifiable alongside runtime controls such as thread
counts. Include all values needed to reproduce behavior in the effective cfg,
including fixed model-bound values and preprocessing/postprocessing settings.
Bind that record to the resource identities used for the comparison.

Tie retained results to the effective configuration that produced them. A
getter returning the next call's cfg must not be mistaken for result provenance.
Choose a simple documented association (caller snapshot or result/config ID)
when runtime updates and retained results can coexist.

## Validate the parameter contract

Check the default path against the selected reference with matched cfg/resources.
Exercise supported non-default values through the public API, including a valid
zero/false, boundaries and invalid combinations. Use observable output, effective
configuration or execution evidence to verify each changed field reaches its
intended consumer. An input may legitimately produce identical outputs at two
thresholds, so select an informative case or inspect the effective behavior.

Check that unsupported decoding modes and incompatible model/feature/tokenizer
combinations fail explicitly. Exercise reinitialization and runtime updates at
their documented boundaries. Keep accuracy tolerances and full evaluation owned
by the enclosing workflow, and record the scope of local validation evidence.

At design time, specify these acceptance cases and run independent probes where
possible; keep public-API execution pending until implemented. Use explicit
test IDs, oracles and statuses from [validation](validation.md).
