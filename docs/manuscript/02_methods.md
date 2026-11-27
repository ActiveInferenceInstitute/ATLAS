# Methods

A query begins in the pending state. Its execution can start and then
complete, fail, or be cancelled. A completed inquiry can retain its
results, the entities that responded, and patterns derived from the
interaction. The engine's lexical query path matches every query word,
a phrase, or a key. Exact-value and substring matches receive weights
of 1.0 and 0.5; exact-key and key-substring matches receive 0.3 and 0.1
[@inquiry]. This rule exposes which features can affect retrieval.

The pattern engine compares two patterns using weighted Jaccard
overlaps. The weights are 0.5 for question-kit membership, 0.3 for
attribute keys, and 0.2 for ancestors. The engine uses this structural
measure for pattern organization separately from the inquiry lifecycle
[@inquiry; @architecture].
