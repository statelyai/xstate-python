# Upstream conformance tests

The reference is [XState 6.0.0-beta.12](https://github.com/statelyai/xstate/tree/d5fd5cc4bbc0774454b154c5bf0100c071c224e3/packages/core/test).
Run the [development checks](../../CONTRIBUTING.md#compare-with-xstate) from the repository root.

## Core

Each JSON file contains the machine and transition table from the matching
`packages/core/test/*.test.ts` file. The two tables from example 6.17 use
separate files. Each row stores the source state string, the resolved start
value, comma-separated event names and the expected result. Python restores
the complete start value because its checkpoint API requires all active regions.
An upstream `undefined` expectation means the state value stays unchanged.
Example 6.16 uses the serialized state membership guard for its callback.

With `XSTATE_JS` set, `check.cjs` checks all 110 rows against the published
JavaScript runtime, including its resolution of partial start values.
`test_upstream.py` also covers the history sequence from example 6.8, ID and
path resolution, and the four cases from `parallelConformance.test.ts`.
This covers part of the core suite. It excludes TypeScript type checks.

## SCXML

The [upstream SCXML runner](https://github.com/statelyai/xstate/blob/d5fd5cc4bbc0774454b154c5bf0100c071c224e3/packages/xstate-scxml/test/scxml.test.ts)
uses `@scion-scxml/test-framework@2.0.16`. The fetch script checks the SHA-512
digest from XState's lockfile. CI discovers 316 XML and JSON pairs.
The Python adapter translates a subset of the fixtures into Python machines.
It supports a limited set of assignments and predicates and ignores log output.
It does not execute JavaScript or provide an SCXML import API.

The tests compare active leaves after each event and advance simulated time
for delays. W3C cases must finish in the pass state. The two `more-parallel/test10`
cases use the same alternate expectations as the upstream runner.

Of the 316 fixtures, 115 supplemental cases and 31 W3C cases run.
[The skip list](scxml-skips.txt) records the first unsupported construct in each
remaining fixture. A new exclusion or a changed reason fails the test.
When a fixture compiles, remove its exclusion and check its original assertions.
