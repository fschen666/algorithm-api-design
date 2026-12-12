# Algorithm API Design

[简体中文](README.zh-CN.md) · [Examples](#examples) · [Changelog](CHANGELOG.md) · [MIT](LICENSE)

An agent skill for designing, reviewing and revising **C and C++ algorithm APIs** for libraries, SDKs and embedded firmware. Use it for new interfaces, Python-to-C ports and algorithm refactoring.

Start with a caller and a reference behavior. For example, a microphone feeds a voice detector, then a recognizer reads each detected segment. If a segment ends at sample 3624, the displayed time of 0.227 seconds converts back to 3632 at 16 kHz. The skill asks which value the next stage needs and where that conversion belongs. A consumer cutting the original audio needs the exact sample index.

## Install in Codex

The repository root is the skill directory. From an extracted copy or checkout, run the following in a POSIX shell for a first-time user installation.

```sh
dest="$HOME/.agents/skills/algorithm-api-design"
mkdir -p "$HOME/.agents/skills" &&
  mkdir "$dest" &&
  cp -R SKILL.md agents references scripts evals examples LICENSE "$dest/"
```

The second `mkdir` stops the copy if a skill already exists there. For project-only use, place the folder at `.agents/skills/algorithm-api-design/` under the project root. Keep [SKILL.md](SKILL.md) directly inside that folder. See the [Codex skill discovery guide](https://learn.chatgpt.com/docs/build-skills).

## Start a design

```text
$algorithm-api-design design
Design a C API for a 16 kHz mono voice detector on a heap-free target.
The next stage cuts clips from the original PCM. It can reject a clip
when its queue is full. Define ownership, exact offsets and safe retry.
Show the minimal caller and distinguish assumptions from verified facts.
```

Supply the reference entry point, representative input, downstream requirements and target limits you have. A compiler, SDK and board are optional for design work.

| Mode | When to use it | Expected output |
| --- | --- | --- |
| `design` | Define the first interface | Declarations, configuration defaults, resources, call sequence and acceptance cases |
| `review` | Diagnose a draft, build failure or mismatched result | Read-only findings, evidence, affected decisions and next actions |
| `revise` | Correct a proven contract defect within an authorized scope | Separate candidate, compatibility impact, migration and regression plan |

The skill distinguishes design readiness, engineering checks and implementation validation. Algorithm implementation, file adapters, packaging, pipeline scheduling and device runs belong to downstream work.

## Review an algorithm refactor

```text
$algorithm-api-design review
We split a single function into two private passes. Compare the old
and new versions against the deployed header and original caller.
Clients cannot rebuild. Are the API and behavior still compatible?
Show evidence, any counterexample and the checks left for the target.
```

Provide the old contract, both implementations or their observed results,
and a representative caller. Specify which clients may recompile. If the
existing API can still meet the requirement, keep it. A new public operation
needs an identified gap and an authorized revision.

## Examples

- [Capacity and retry](examples/capacity/README.md) shows how a caller can retry without losing results or committing input twice.
- [Review and revision](examples/revision/README.md) shows why two packages at the same rate can require different workspace sizes, and how to preserve an unchanged downstream operation.
- [Refactoring checks](evals/refactor/README.md) exercise equivalent changes, behavioral regressions, a missing symbol and an additive extension.

## Verify locally

Use Python 3.10 or later. The checker and unit tests use the standard library. Run these commands from the repository root.

```sh
python3 -B scripts/check_design.py --contract examples/capacity/contract.json
python3 -B scripts/check_design.py --revision examples/revision/base.json examples/revision/candidate.json examples/revision/change.json
python3 -B -m unittest discover -s evals -v
```

Both examples should report `verified`. The [checker](references/executable-checks.md) exits with 0 for success, 1 for a counterexample and 2 for blocked or malformed input. With a native GCC- or Clang-compatible `cc`, the tests also check C11 syntax and build and run small local fixtures. Compiler-dependent tests skip when `cc` is absent.

The [23 behavioral scenarios](evals/scenarios.md) evaluate agent decisions separately from the Python tests. The checker evaluates supplied evidence. It cannot establish runtime accuracy, memory fit or target compatibility.

## License

[MIT](LICENSE) · Copyright (c) 2026 fs.chen
