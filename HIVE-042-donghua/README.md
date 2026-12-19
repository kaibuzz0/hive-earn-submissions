# Donghua prompt compiler and consistency validator

Python 3.11+, standard library only. From this directory run:

    python -m unittest -v
    python compiler.py clean.json -o compiled.txt
    python compiler.py broken.json

The last command intentionally exits nonzero. The eight-shot original episode and defective fixture are included. `schema.json` is a JSON Schema 2020-12 document; the local structural checker implements only the keywords used by that schema. Semantic checks additionally validate cross-references, duplicate IDs, costume continuity within scenes, character counts, locked appearance, dialogue speakers and subtitle reading budget. Mark intentional costume transitions with `costume_change: true` on the affected character in the transition shot. Scene changes reset the continuity scope.

## Template reasoning

Shot ID and duration identify the render unit and timing. Locked characters repeat canonical face, hair, color and costume descriptions verbatim across shots. Setting and camera references stabilize environmental and framing descriptions. Beginning/middle/end gives temporal action structure. Dialogue associates speech with a present character; subtitle text is checked separately. Negative prompts express continuity constraints. Sorted JSON keys make output deterministic while preserving shot and dialogue order.

## Limits

Output is a structured text prompt intended for manual use, not a verified Muse API format. No rendering, network access or quota consumption occurs. Subtitle length uses a configurable Unicode code-point-per-second heuristic, not measured reading speed. Appearance validation compares structured values exactly, not semantic equivalence. Structural errors can prevent some subsequent semantic checks; correct them and rerun. The validator cannot guarantee generated video continuity. Examples are original synthetic text; no third-party assets or runtime dependencies. AI-assisted development; review before production use.

See TEST-RESULTS.txt for the executed test suite. MIT license applies to the original package.
