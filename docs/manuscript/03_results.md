# Implementation evidence

Two independent summaries expose different properties of a completed
inquiry. The quality heuristic includes bounded terms for result count,
diversity of responding entities, and derived patterns, as well as a
fixed increment for completion in less than five seconds. Confidence
uses a baseline with increments for multiple results and derived
patterns, capped at one. Inspecting identical stored results and
pattern records makes it possible to explain how a confidence score
was obtained [@inquiry]. The metrics are implementation properties and
are uncalibrated as probability estimates.

The gate exercises static checks, documentation references, and the
package's test suite [@gate]. The documented boundary is important:
there is no state transition model or free-energy optimization in the
retrieval implementation. The decision vocabulary provides a way to
describe registered questions, comparison, and closure of an inquiry.
