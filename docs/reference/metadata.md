# Repository metadata (.aii sidecar)

`.aii/` is a standalone, committed folder present in every Active Inference
Institute repository — "like `.github/`, but for InstituteOS" — carrying
curated metadata that the GitHub API cannot provide (identity, affiliation,
category, status, ecosystem links, tags).[3]

The sidecar follows the `aii-sidecar/v1` schema and is validated by the
`aii_platform` package: `python -m aii_platform.aii_sidecar.validate .
--completeness`.[3] This page documents the fields present in this repository's
`.aii/config.yaml` as of 2026-12-24.

## Field reference

| Field | Meaning (per schema docs) | Value in this repository |
| --- | --- | --- |
| `schema` | Sidecar schema identifier | `aii-sidecar/v1` |
| `meta.sidecar_version` | Sidecar spec version | `1.2.1` |
| `meta.updated` | Last sidecar update | `2026-12-24` |
| `repo.name` / `slug` | Repository name and slug | `ATLAS` / `atlas` |
| `repo.full_name` | GitHub full name | `ActiveInferenceInstitute/ATLAS` |
| `repo.description` | Curated one-line description | `Knowledge management system and project materials repository of the Active Inference Institute.` |
| `repo.homepage` | Repository homepage | `https://github.com/ActiveInferenceInstitute/ATLAS` |
| `institute.category` | InstituteOS domain | `research` |
| `institute.status` | active \| wip \| archived \| deprecated | `active` |
| `institute.maturity` | experimental \| wip \| released \| stable | `released` |
| `institute.steward` | Stewarding body | `Active Inference Institute` |
| `ecosystem.relations` | Cross-repo relations | `referenced-by` `ActiveInferenceInstitute/InstituteOS` (federated via the `.aii` manifest); note-only entries for `docxology/ATLAS` (public reference fork, port origin), `ActiveInferenceInstitute/Generalized_Notation_Notation` (ecosystem notation for generative models), `ActiveInferenceInstitute/Active_Inference_Ontology` (controlled vocabulary; no identifier mapping), and `ActiveInferenceInstitute/AEOS` (domain ontology; no identifier mapping) |
| `ecosystem.links` | Curated links | github, website (`https://www.activeinference.org`), docs (`docs/documentation-index.md`), homepage |
| `artifacts` | Declared artifacts | `src/atlas`, `tests`, `pyproject.toml`, `gate` (code); `README.md`, `docs/documentation-index.md`, `CITATION.cff`, `AGENTS.md`, `LICENSE`, `docs`, `src` (docs) |
| `provenance.license` | License | `CC-BY-4.0` |
| `provenance.citation.text` | Citation string | `Active Inference Institute — ATLAS.` |
| `provenance.current_release` / `releases_manifest` | Release metadata | absent |
| `instituteos.tags` | Tags | `atlas`, `knowledge-management`, `python` |
| `capabilities` | Declared capabilities | `python`, `knowledge-management`, `documentation`, `python-package`, `tested`, `ci`, `citation` |
| `tasks` | Portable runnable ops | `inventory` (`git ls-files`), `validate` (sidecar schema validation), `setup` (`./gate setup`), `lint` (`./gate lint`), `types` (`./gate types`), `qa` (`./gate docs`), `fast` (`./gate fast`), `test` (`./gate test`), `gnn` (`./gate gnn`), `all` (`./gate all`), `measure` (`./gate measure`) |
| `docs` | Declared paths under `.aii/` | `docs/README.md`, `README.md`, `AGENTS.md`, `docs/INTEGRATION.md`, `docs/AGENTS.md` |

## Validation

The authoritative check for the sidecar is the `aii_platform` validator
(`python -m aii_platform.aii_sidecar.validate . --completeness` from the
repository root, with the `aii_platform` package installed), which
InstituteOS runs as a CI gate on reference sidecars.[3]

## Sources

[3] [ATLAS sidecar guide](../../.aii/README.md) — repository metadata and validation guidance
