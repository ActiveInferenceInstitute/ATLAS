# ATLAS — To-Do

Last reviewed: 2026-11-13. Local runtime/ownership repairs below are verified
source changes, not a release or merge. Earlier implementation and measurement
records retain their original provenance.

Scope definitions:

- **Minor** — typo, broken link, formatting, whitespace.
- **Medium** — stale-section rewrite, doc restructure, added missing guide.
- **Major** — large doc-system overhaul, new documentation site,
  cross-cutting refactor.

Completed items are marked ✓ with the implementing commit. Open / deferred
items are listed at the end.

## Query lifecycle and contributor setup

- [x] Preserve terminal query state when an error handler reports a late
  failure. Cover both live and restored queries in
  `tests/test_iquery_state_regressions.py`.
- [x] Include the HTTP client in `./gate setup` and check the `all` extra
  against every individual dependency group in `tests/test_docs_qa.py`.

## Package and export identity (2026-12-16)

- [x] Use the UTC date for the Python distribution and runtime version.
- [x] Derive the Obsidian export metadata from the running package. Preserve
  earlier exports, the sidecar schema and the GNN parser pin.

## GNN shared reader and pin

- [x] Advance the Publishing-group GNN pin to `v5.1.0` and use the release's
  reader for the pin, pointer and sketch discovery. The `gnn` arm still
  verifies the installed repository and commit, then requires a literal
  `True` from the type checker. It uses the exact pinned upstream exemplar
  when the reader finds no local models.
- [x] Verified the member GNN v5.3.0 pin and SHA-256 against the accepted
  Publishing lead revision. [Lead custody](https://github.com/ActiveInferenceInstitute/ActiveInferenceJournal/blob/cb693194e2621f427b0666c2549f1d7cd3fc6e96/docs/workflows/publishing.md#the-drift-test)
- [x] Advanced the member GNN pin to v5.4.0, byte-identical to the Publishing
  lead pin at [`d9b8f273`](https://github.com/ActiveInferenceInstitute/ActiveInferenceJournal/blob/d9b8f2737de04c1565b081ad6332c4130091a46a/.github/gnn-pin.json)
  (SHA-256 `874277cb…`), and recorded the new digest in the drift test.
- [x] Advanced the member GNN pin to v6.0.0, byte-identical to the Publishing
  lead pin at [`e8c3487d`](https://github.com/ActiveInferenceInstitute/ActiveInferenceJournal/blob/e8c3487d22e5f02d1e269dc7ec3fdcca84b1297b/.github/gnn-pin.json)
  (SHA-256 `b9089b65…`), and recorded the new digest in the drift test.

## Documentation links

- [x] Point implementation provenance to the tracked port review and retain
  the reference-fork attribution. [Institute docs issue](https://github.com/ActiveInferenceInstitute/.github/issues/33)

## Failure reporting (2026-12-07)

- [x] `entities/` and `patterns/` mutators no longer wrap their bodies in
  `except Exception`: they catch only invalid-input errors (TypeError,
  ValueError, regex errors; ArithmeticError in the `PatternEngine` analyses)
  and let programming errors propagate. `Entity.resolve_rfi` keeps its
  documented catch-all. Contract: `docs/reference/api.md#failure-reporting-in-entities-and-patterns`;
  tests: `tests/test_error_propagation_regressions.py`.

## Local source repairs (2026-11-13)

- [x] Preserve repeated relationship occurrences and explicit edges across record
      replacement; reconcile authored hierarchy without mutating declarations.
- [x] Reconcile mutable pattern/query derived state; retain cycle-aware hierarchy
      analysis, exact RFI resolution and terminal prompt accounting.
- [x] Persist Obsidian note ownership, preserve manual state, replace owned
      relationships and report partial export without overwriting ordinary notes.
- [x] Share detached graph serialization across exports and retain structured
      values without mutating live records.
- [x] Preserve caller random state, render empty reports, use actual directed
      animation-frame density and reconcile effective visualization topology.
- [x] Repair overlapping overview labels found during rendered-image acceptance.
- [x] Restore ordinary collection of the eight constructor-blocked classes and
      fresh setup in standalone callers.
- [x] Verify focused state/export/visualization regressions and restored class
      execution on Python 3.13.11; exercise all five standalone entry points,
      inspect actual PNG/GIF output, and pass the unchanged fatal-code lint arm.

These focused checks do not claim full-suite, slow-performance, network GNN or
hosted-CI acceptance. Generated historical measurements were not restamped.

## GNN result fail-closed (2026-11-12, PR #14)

Landed in PR #14; the regression cases live in `tests/test_gnn_conformance.py`.

- [x] **The `gnn` arm judged the checker by truthiness.** `if not
      GNNTypeChecker().validate_gnn_files(...): raise` treated the upstream
      sentinel `2` (`SUCCESS_WITH_WARNINGS` — one or more files invalid **or**
      no GNN file found) as a clean pass, so an invalid sketch printed
      `"result": "verified"` and exited 0. The arm now requires literal `True`
      and quotes the returned value on refusal; `.github/GNN.md` and
      `docs/operations/gate.md` record the three-outcome contract instead of the old
      caveat. Pin unchanged (v5.0.3).

## Gate audit fixes (2026-11-12, PR #11)

Landed in `662389d`; the regression cases live in `tests/test_docs_qa.py`.

- [x] Correct the docs QA script's CI reference to `.github/workflows/gate.yml`.
- [x] Include the supported `all` and `measure` arms in `./gate --list`.
- [x] Check heading fragments in linked markdown files, not just the source file;
      add regression coverage for missing and valid cross-file anchors.

## Publishing member migration (2026-11-12, PR #10)

Landed in `f8a2677`; the pinned digests are in
`docs/workflows/publishing.md` and checked by `scripts/gate/identity.py`.

- [x] Record the documented gate arms and Publishing member facts in the sidecar.
- [x] Point to the lead contract rather than redefine record identity; pin its
      schema and checker, plus the shared GNN pin, by digest.
- [x] Check the pinned copies from the existing docs arm while retaining the
      member checks already proving gate, documentation, measurement, and GNN behavior.
- [x] Declare the sidecar `docs` entries relative to `.aii/`
      (`docs/README.md`, `../docs/documentation-index.md`,
      `../docs/workflows/publishing.md`, …), keeping entry order and metadata,
      and regenerate the guides — `.aii/config.yaml`, `.aii/docs/README.md`,
      `.aii/docs/INTEGRATION.md` ✓ `df3256a` (PR #12). The InstituteOS
      validator reports `OK` with no missing declared documentation.

## Sixth pass (2026-11-12, PR #8)

Landed in `0754b63`.

- [x] **One gate entry point.** `./gate` runs every check as a separate arm
      (`setup`, `lint`, `docs`, `fast`, `test`, `gnn`, `all`) and prints each
      arm's exact command with `./gate --list`; nothing else holds a copy of a
      command.
- [x] **CI deduplicated.** `.github/workflows/docs-qa.yml` and
      `.github/workflows/tests.yml` are replaced by
      `.github/workflows/gate.yml`: one `gate` matrix job that installs once for
      both the `lint` and `test` arms, one `docs` job with no install, and the
      `gnn-conformance` job.
- [x] **Fast default arm.** `tests/test_atlas_performance.py` carries the `slow`
      marker (registered in `pyproject.toml`), so `./gate fast` is the default
      arm and the full suite stays in `./gate test`.
- [x] **Measured page.** `docs/_generated/GATE.md` is generated by
      `./gate measure` and checked by the `docs` arm, so per-arm wall time and
      test counts are never hand-written.
- [x] **Documentation hub and index.** `docs/README.md` is the hub and
      `docs/documentation-index.md` (formerly `docs/index.md`) is the flat
      index; the gate guide is `docs/operations/gate.md`.
- [x] **GNN conformance single-sourced.** The inline workflow heredocs became
      `scripts/gnn_conformance.py`, run identically by `./gate gnn` and by the
      `gnn-conformance` job.

## Fifth pass (2026-11-01)

- [x] **Optional-dependency tests now run green.** The Obsidian vault parser
      no longer records `Templates/*.md` as notes (it collected them twice,
      once as notes and once as templates), and CI installs
      `.[test,viz,obsidian]`, so the previously skipped visualization,
      Obsidian, and memory-instrumentation tests execute.
- [x] **Packaging consolidated.** `setup.py` is removed; `pyproject.toml` is
      the only metadata home (PEP 621 project metadata, dependency extras,
      pytest configuration) and declares `requires-python = ">=3.11"`.
- [x] **Dependencies corrected.** `python-dateutil` was declared but never
      imported; `numpy` is only used by `atlas.visualization`; `PyYAML` and
      `requests` are used by the Obsidian integration and the HTTP interface
      but were undeclared. Core is now `networkx`, with `viz`, `obsidian`,
      `http`, `test`, and `dev` extras.
- [x] **CI currency.** `actions/checkout@v7`, `actions/setup-python@v7`,
      least-privilege permissions, job timeouts, and a Python 3.11/3.14
      matrix.
- [x] **Test hygiene.** `tests/run_single_test.py` no longer exposes `test_*`
      functions that return booleans, removing the pytest collection warning.
- [x] **Applied active inference framing documented.**
      `docs/architecture/applied-active-inference.md` states the inquiry loop as
      implemented, where it matches the active inference framing, and where it
      does not (lexical heuristics, no free energy, no calibration claim).
- [x] **Signposting.** README, AGENTS.md, the docs index, and the sidecar link
      GNN's integration guides (pinned v5.1.0), the Active Inference
      Ontology, and AEOS; the sidecar records the three relations explicitly.

## Minor

- [x] README stub content ("# ATLAS" / bare "ATLAS " line with trailing
      whitespace) replaced by a full overview — `README.md` ✓ `a8854b5`
- [x] No license reference from README — `README.md` ✓ `a8854b5`
- [x] No citation info in README — `README.md` ✓ `a8854b5`
- [x] No repository/website links in README — `README.md` ✓ `a8854b5`
- [x] Trailing whitespace stripped from all ported Python files (41 files)
      ✓ `f717245`

## Medium

- [x] README rewritten as a complete, accurate repository overview grounded
      in repo state and the Institute's public Open Source Map — `README.md`
      ✓ `a8854b5`
- [x] Add machine-readable citation metadata (CITATION.cff) — ✓ `84b3c03`
- [x] Add contribution guide (CONTRIBUTING.md) — ✓ `84b3c03`
- [x] Add docs/ with a documentation index — `docs/index.md` ✓ `acbcef2`
      (renamed `docs/documentation-index.md` in PR #8, `0754b63`)
- [x] Add this TO-DO file scoping all review findings ✓ `4e0ad77`
- [x] Record the review pass in REVIEW_LOG_2026-08-02.md ✓ `4e0ad77`
- [x] Add research-grounded About page — `docs/architecture/overview.md` ✓ `0bdaeb8`
- [x] Add field-by-field .aii sidecar reference — `docs/reference/metadata.md`
      ✓ `0bdaeb8`
- [x] Add quickstart guide — `docs/guides/quickstart.md` ✓ `0bdaeb8`
- [x] Add security policy — `SECURITY.md` ✓ `fb466e7`
- [x] Add GitHub issue and pull request templates — `.github/` ✓ `fb466e7`
- [x] Enrich `.aii/config.yaml` to the documented `aii-sidecar/v1` schema
      — ✓ `298f121`
- [x] Add documentation QA gate and `docs-qa` CI workflow — ✓ `af83058`
      (that workflow was replaced by `.github/workflows/gate.yml` in PR #8)
- [x] Add agent/contributor working conventions — `AGENTS.md` ✓ `871af5b`
- [x] Add `.aii/docs/README.md`, declare it in the sidecar `docs` field, and
      add the `qa` portable task — ✓ `a5753ba`
- [x] Wire the QA gate and conventions into README, SECURITY.md, and the
      metadata reference — ✓ `1fd4d19`
- [x] Add architecture guide grounded in the ported code — `docs/architecture/architecture.md`
      ✓ `76ddac6`
- [x] Add class-by-class API reference — `docs/reference/api.md` ✓ `76ddac6`
- [x] Add usage guide with verified code snippets — `docs/guides/usage.md`
      ✓ `76ddac6`
- [x] Update README and existing docs for the ported codebase — ✓ `6d4cbe0`

## Major

- [x] Full documentation set (quickstart, usage, configuration reference,
      architecture, API) — completed: see `docs/` (index, overview,
      architecture, api, usage, metadata, quickstart).
- [x] Implementation port decision — resolved by evidence: the public
      reference fork's code was verified (81 passing tests after aligning
      drifted tests), license-normalized to CC-BY-4.0, and ported; the
      fork's unverifiable documentation was not ported ✓ `f717245`
      (see `docs/architecture/overview.md` "Reference implementation and port").
- [x] Authoritative sidecar validation — InstituteOS validator run:
      "OK: . has a valid .aii sidecar"; doctor completeness 100%
      (standard met: True) ✓ `5d7fee2`

## Open / deferred

Each entry records its disposition and any trigger for revisiting it.

- Lint debt — **tracked remediation**. The unchanged `lint` arm passes its
  fatal-error selection (`E9`, `F63`, `F7`, `F82`) over `src tests scripts`.
  The measured baseline inventory (2026-12-07, commit `2fe9aad`: 246 full-default
  findings, top buckets E501 88, W503 57, E402 48, W292 39, E226 7, F401 5) is
  recorded in [`docs/operations/lint-debt.md`](docs/operations/lint-debt.md)
  with a disposition per bucket. Remove the `F401` unused imports first; do not
  widen `.flake8` before a refreshed full-default inventory establishes the
  remaining work.
- Types — **full `--strict` deferred**. The [types arm](docs/operations/gate.md#types-arm)
  is part of `./gate all`. It checks `src` with missing third-party stubs
  ignored. [`pyproject.toml`](pyproject.toml) enables `check_untyped_defs`,
  `disallow_untyped_defs`, and `disallow_incomplete_defs`. New functions need
  complete annotations. Enabling the remaining strict checks is a separate
  decision for the repository owner.
  The 2026-12-06 pass fixed 38 default-mode findings in annotations and
  `Optional` narrowing without behaviour changes. The 2026-12-08 pass
  reported no findings when `check_untyped_defs` was enabled.
- GNN sentinel semantics upstream — **upstream-owned, intentionally deferred**.
  The pinned `validate_gnn_files`
  ([`scripts/gnn_conformance.py`](scripts/gnn_conformance.py)) returns `2` both
  for "some files invalid" and for "no GNN file found". ATLAS now requires
  literal `True`, so both are refused (see the 2026-11-12 pass above); having
  the checker distinguish the two is the upstream maintainers' call. Do not
  change the pin to work around it.
- Optional: publish `atlas-knowledge` to PyPI — **intentionally deferred**
  (no GitHub issue): the fork never published, packaging metadata is ready, and
  the trigger is a deliberate release cut.
- Optional: upstream sync with the reference fork — **intentionally declined**
  unless the fork diverges again (last pushed 2025-06-15; the port took its
  current HEAD).
- Optional: further visualization helper consolidation — **intentionally
  declined** absent a concrete output or maintenance need. Focused figure,
  animation, hierarchy and export contracts now exercise the surface; any
  consolidation must preserve outputs, simulation labeling and caller random
  state. The five color-scheme dictionaries remain shared named constants in
  `atlas/visualization/common.py`, with their values unchanged.

GitHub repository description and topics were re-verified closed on 2026-11-12:
the description reads "Adaptive Thinking and Learning Architecture System: a
question-oriented knowledge management framework with entities, patterns, a
graph-backed query engine, and pluggable interfaces, from the Active Inference
Institute." and topics are set (`graph-database`, `information-retrieval`,
`knowledge-graph`, `knowledge-management`, `networkx`, `python`,
`question-answering`).
