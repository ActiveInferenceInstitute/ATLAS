# The gate

`./gate` is the single entry point for every check in this repository. Each
check is an arm, arms are runnable on their own, and CI runs these exact arms —
the workflow holds no command of its own. `./gate --list` prints every arm with
the exact command it runs; this page describes what each one covers.

## Arms

| Arm | Covers | Needs network |
| --- | --- | --- |
| `setup` | Installs the project in editable mode with `.[all]`, including the HTTP client and development tools. | yes, first run |
| `lint` | `flake8` over `src`, `tests`, `scripts`, using the committed `.flake8`. | no |
| `types` | `mypy` over `src` (missing third-party stubs ignored). | no |
| `docs` | `scripts/docs_qa.py` (whitespace, links, same-file/cross-file heading anchors, YAML, Publishing artifact digests) and the generated-page check. | no |
| `fast` | The test suite without the `slow` marker. | no |
| `test` | The full test suite. | no |
| `gnn` | Pinned GNN conformance against `.github/gnn-pin.json`. | yes |
| `all` | `lint`, `types`, `docs`, `test` — the offline-safe set. | no |
| `measure` | Re-measures the arms into [`_generated/GATE.md`](../_generated/GATE.md). | no |

With no argument the gate runs `fast`: the quick developer loop.

The [Publishing member contract](../workflows/publishing.md) pins the canonical
identity schema, checker, and GNN pin. The docs arm runs the copied lead checker
offline, including `--verify-copy` for each pinned artifact; it does not scan a
journal corpus or introduce another gate entry point.

## Environment

The gate resolves one interpreter — `$PYTHON` if set, else `.venv/bin/python`
when it exists, else `python3` — and every arm uses it. `./gate setup` is the
only install step; the `lint` and `test` arms both use what it leaves behind, so
CI installs once per job instead of once per arm. The `docs` arm also runs
Ruby to check YAML and CFF. For `docs` and `all`, put `ruby` on `PATH` with
the YAML and date libraries.

## Selection

`tests/test_atlas_performance.py` carries the `slow` marker (registered in
`pyproject.toml`), so `fast` is `pytest -m "not slow"` and `test` is plain
`pytest`. Both arms report their own counts; the measured numbers live in
[`_generated/GATE.md`](../_generated/GATE.md), never in prose.

The eight formerly constructor-blocked test classes use `setup_method` and are
ordinary pytest collection targets. Standalone callers initialize a fresh
instance and invoke setup before each method; collection alone is not behavioral
acceptance. Their five standalone entry points are retained.

## Types arm

`./gate types` runs `mypy src --ignore-missing-imports` with the settings in
`[tool.mypy]` of `pyproject.toml`: mypy's defaults plus `check_untyped_defs`,
`disallow_untyped_defs`, and `disallow_incomplete_defs`, so the bodies of
unannotated functions are checked and new functions require complete
annotations. `--strict` is not enabled; raising the baseline further is a
separate, evidence-backed change.

## Lint scope

`.flake8` selects only the fatal-error codes (`E9`, `F63`, `F7`, `F82`) over
`src tests scripts`. The source cleanup and passing fatal-code arm do not certify
flake8's full default selection. Historical counts in
[`_generated/GATE.md`](../_generated/GATE.md) describe their recorded source, not
the current tree; the recorded baseline inventory and per-bucket dispositions
live in [`lint-debt.md`](lint-debt.md), and remaining work is tracked in
[`../TO-DO.md`](../../TO-DO.md). Do not widen the gate without a new measured baseline.

## CI

**Hosted CI is currently unavailable.** GitHub Actions is turned off for the
ActiveInferenceInstitute organization, so the workflow does not run and a
hosted run is not evidence. The evidence for a change is a local `./gate all`
(plus `./gate gnn` when the pin or a sketch changes). The workflow stays as
the contract for when hosted CI returns.

`.github/workflows/gate.yml` is the only workflow:

| Job key | Display name | Runs |
| --- | --- | --- |
| `gate` | `gate (python 3.12)`, `gate (python 3.13)`, `gate (python 3.14)` | `./gate setup`, `./gate lint`, `./gate types`, `./gate test` — one checkout, one install |
| `docs` | `docs` | `./gate docs` with the runner's Python and Ruby |
| `gnn-conformance` | `gnn conformance (pinned)` | `./gate gnn` on Python 3.12 |

Actions are pinned to `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`
(v7.0.1) and `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`
(v7.1.0). This repository does not use the shared
`ActiveInferenceInstitute/.github` `setup-python-uv` composite action: it
installs with `pip` from `pyproject.toml` and has no `uv` lock file.

## GNN conformance

`.github/GNN.md` records what the `gnn` arm parses. It reads the canonical pin
[`../.github/gnn-pin.json`](../../.github/gnn-pin.json) (schema
`gnn-importer-pin/v1`), which pins
`ActiveInferenceInstitute/Generalized_Notation_Notation` at `v6.0.0`
(`fe5f9cc0d717e71e3855e0029843da4cc98ef3d4`). The arm installs the pinned
parser with `--no-deps` plus the runtime modules it imports, and verifies what
is installed against the pin: the version must match `tag`, and PEP 610
`direct_url.json` must name the pinned repository and commit. An existing
install is reused only when that provenance matches; otherwise the pinned spec
is force-reinstalled — a version string is not proof of which commit produced
it. GNN's shared importer reader checks the pin and pointer and selects the
sketches. The arm then parses and type-checks them. When the reader finds no
sketch, the arm uses the upstream `input/gnn_files/basics/static_perception.md`
exemplar at the pinned commit.

The type check requires a literal `True` from `validate_gnn_files`. The pinned
checker returns the pipeline exit sentinel instead of a boolean — `2`
(`SUCCESS_WITH_WARNINGS`) means an invalid file **or** that no GNN file was
found, and `2` is truthy — so any other result refuses the model and quotes the
returned value in the error. The regression cases are in
[`../tests/test_gnn_conformance.py`](../../tests/test_gnn_conformance.py).

Because the parser install and the exemplar fetch need network access, `gnn`
is not part of `all`. `./gate measure --include-gnn` records it when a network
is available. `scripts/gnn_conformance.py --no-install` requires the same
provenance from an existing install and fails rather than accepting a parser
that only reports the pinned version.

## Refreshing the measured page

```bash
./gate measure
```

[`_generated/GATE.md`](../_generated/GATE.md) is generated: it names the host,
interpreter, and commit it was measured on, lists every arm with its wall time,
and records the pytest counts. The docs arm fails when its arm table drifts from
`./gate --list`, so an added or renamed arm cannot leave a stale page behind.
