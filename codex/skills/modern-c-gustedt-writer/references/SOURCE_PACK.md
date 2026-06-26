# Source Pack

Use the local `fitz` extract as the main source pack.

Canonical run:

- `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/modernc-fitz/manifest.json`
- `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/modernc-fitz/README.md`

High-signal chunks:

1. Getting started
   - `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/modernc-fitz/chunks/012-1-getting-started-chunk-001.md`
2. Initializers
   - `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/modernc-fitz/chunks/042-5-5-initializers-chunk-001.md`
3. Pointers as opaque types
   - `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/modernc-fitz/chunks/048-6-2-pointers-as-opaque-types-chunk-001.md`
4. `main` is special
   - `${HOME}/sel4/mamut-sint-sw/.pdf-extract/runs/modernc-fitz/chunks/054-7-2-main-is-special-chunk-001.md`

Why these matter:

- they teach discipline, not just syntax
- they bias toward explicit initialization and pointer clarity
- they reinforce portable program structure
- they are especially useful for tiny prompts where taste matters

If a richer extract is needed later, expand from these chunks outward instead of loading the whole corpus first.
