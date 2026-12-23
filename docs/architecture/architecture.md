# ATLAS architecture

This page describes the architecture of the ATLAS knowledge management
system as implemented in this repository (`src/atlas/`). Every module and
method name below refers to the actual code.

## Design overview

ATLAS is a knowledge management framework built around four primitives —
entities, patterns, queries, and interfaces — orchestrated by a central
engine:

- **Engine** (`core/engine.py`) — `ATLASEngine` is the orchestrator. It
  maintains a directed graph (`networkx.DiGraph`) of entities and
  relationships plus registries for entities, patterns, queries, attributes,
  and interfaces. Public methods: `add_entity`, `add_pattern`, `add_query`,
  `add_relationship`, `query`, `get_node`, `get_relationships`,
  `get_metrics`, `export_graph`, `clear`. The engine carries an `ATLASConfig`
  record (pattern inference, dynamic typing, expansion depth, quality metrics,
  log level); those values are recorded configuration and the engine does not
  currently branch on them.
- **Entities** (`entities/`) — `Entity` represents a knowledge item with
  typed `Attribute`s. Entities track anomalies, exceptions, and requests
  for information (RFIs), and support serialization (`to_dict`/`from_dict`).
- **Patterns** (`patterns/`) — `Pattern` is a reusable question kit (qkit)
  with parent/child, instance, and derivation relationships.
  `PatternEngine` manages pattern hierarchies, similarity calculations,
  clustering, merge suggestions, usage analysis, and hierarchy
  optimization.
- **Queries** (`queries/`) — `iQuery` implements question-oriented
  discovery with a full lifecycle (`start_execution`, `complete_execution`,
  `fail_execution`, `cancel_execution`), result and prompt management,
  context, and quality/confidence scoring.
- **Interfaces** (`interfaces/`) — pluggable data transforms:
  `PromptInterface` (base), `SimpleTransformInterface` (function-backed),
  `HTTPPromptInterface` (REST client), plus factory helpers
  (`create_identity_interface`, `create_format_interface`).
- **Integrations** (`integrations/obsidian.py`) — Obsidian vault handling:
  `ObsidianNote`, `ObsidianVault`, `ObsidianParser`,
  `ObsidianIntegration`.
- **Visualization** (`visualization/`) — graph, network, pattern, metrics,
  and animation visualizations built on optional dependencies
  (`pip install -e ".[viz]"`).
- **Utilities** (`utils/helpers.py`) — id generation, timestamps, deep
  merge, flatten/unflatten, safe get, text normalization, metrics, and
  chunking helpers.

## Component interactions

- `ATLASEngine` owns the graph and registries; entities, patterns, and
  queries are added through it and stored both as registry entries and as
  graph nodes.
- `engine.query()` performs keyword matching over registered entities,
  patterns, and queries, ranks matches by a relevance score, and returns
  result dicts.
- `iQuery` targets patterns and collects results; quality and confidence
  scores summarize each query's execution.
- `PatternEngine` operates on `Pattern` objects independently of the engine
  (hierarchy, similarity, clustering).
- Hierarchy topology combines current authored `parents` and `children`, plus
  explicit core `parent_of` occurrences. Replacing a record withdraws only that
  record's declarations. Unresolved references remain authored until their
  endpoints arrive; no placeholder records are invented.
- Analysis, visualization and export reconcile direct mutable edits. Graph-only
  access does not itself reconcile, and effective edges are never mirrored into
  authored declaration lists.
- Interfaces transform data in and out of the system; `PromptInterface` and
  its implementations are constructed and called directly.

## Data model

- Nodes: entities, patterns, and queries (stored as graph nodes with their
  data as attributes).
- Edges retain explicit, declaration and source-owned relationship occurrences
  inside the existing `DiGraph`. Duplicate explicit calls are retained; edge
  counts still measure endpoint pairs. Replacing one source owner's occurrences
  preserves manual relationships and other owners.
- Exports use a detached graph, not scalarized live records. GraphML/GEXF encode
  structured attributes as JSON and omit top-level nulls; JSON retains native
  structure. Edge and adjacency lists are also available. See
  [usage](../guides/usage.md#serialization-and-graph-export) for partial-output semantics.

## Dependencies

Core: `networkx`. Optional extras, all declared in
[`pyproject.toml`](../../pyproject.toml): `viz` (`matplotlib`, `seaborn`,
`pandas`, `plotly`, `numpy`), `obsidian` (`PyYAML`), `http` (`requests`),
`test` (`pytest`, `pytest-cov`, `psutil`), and `dev` (`black`, `flake8`,
`mypy`, plus the test tooling).
