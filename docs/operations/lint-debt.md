# Lint debt baseline

`./gate lint` selects only the fatal-error codes in [`.flake8`](../../.flake8)
(`E9`, `F63`, `F7`, `F82`) over `src`, `tests`, and `scripts`. That selection is
intentional: it catches broken code without forcing a repository-wide style
rewrite. The broader default-flake8 findings are recorded here so the gate is
not widened without a measured baseline and every remaining bucket has an
explicit disposition.

## Recorded baseline (2026-12-07)

The `Not gated` section of [`../_generated/GATE.md`](../_generated/GATE.md)
recorded a full-default run over the same three roots on commit `2fe9aad` with
flake8 7.5.0:

| Code | Findings | Kind |
| --- | ---: | --- |
| E501 | 88 | line too long |
| W503 | 57 | line break before binary operator |
| E402 | 48 | module-level import not at top of file |
| W292 | 39 | no newline at end of file |
| E226 | 7 | missing whitespace around arithmetic operator |
| F401 | 5 | imported but unused |
| Other | 2 | lower-frequency codes not in the six-code summary |
| **Total** | **246** | |

The two lower-frequency findings were not printed by the summary renderer; a
fresh full-default inventory command
(`python -m flake8 --isolated --select=E,W,F src tests scripts`) lists every
file and line. Do not guess or hand-edit counts: the generated page and this
baseline record one measured point in time.

## Dispositions

- **Unused imports (`F401`, 5 findings)** — actionable debt to remove first,
  scoped to the exact files reported by
  `python -m flake8 --isolated --select=F401 src tests scripts`. Tracked in
  [`../../TO-DO.md`](../../TO-DO.md); do not widen `.flake8` until these and the
  other buckets are inventoried.
- **Line length, operator-line-break, import placement, EOF newline, and
  arithmetic spacing (`E501`, `W503`, `E402`, `W292`, `E226`)** — style-only
  findings from the pre-existing ported code. Intentionally declined as a
  bulk reformat: changing them is not required for correctness and would
  obscure the behavioural history of the port. Revisit only with a focused
  formatting change that preserves behavior and runs the full test suite.
- **Remaining lower-frequency codes (2 findings)** — enumerate in the next
  measured inventory and assign to the appropriate bucket above; they are not
  a reason to widen the gate.

## Refreshing the baseline

After intentional code or configuration changes, regenerate the measured page
with `./gate measure` (or run the full-default flake8 command above) and update
this page with the new counts. The docs arm checks that the arm table in
`docs/_generated/GATE.md` matches `./gate --list`; it does not fail on these
non-gated style findings.
