# Changelog

## 1.0.0 — Unreleased

First standalone distribution of the algorithm API design skill.

- Design C and C++ library interfaces from caller requirements, reference behavior and deployment constraints.
- Specify configuration defaults, asset compatibility, ownership, memory budgets and error recovery.
- Trace data between stages, including unit conversions, provisional output and failed delivery.
- Review existing designs without changes and propose scoped revisions that preserve locked decisions.
- Review algorithm refactors against deployed client behavior, source compatibility and binary compatibility. Include [dedicated regression cases](evals/refactor/README.md).
- Check state transitions, caller scenarios, numeric claims and revision impact offline. Optionally compile C declarations and a minimal caller.
- Include [behavioral scenarios](evals/scenarios.md) and worked examples for [capacity recovery](examples/capacity/README.md) and [revision review](examples/revision/README.md).
