---
name: python-sim-fixture
description: Validate the shape of a `sim/` Python subtree in this lab — pytest fixtures, conftest layout, dependency declarations, and reproducibility of a "smoke" run. Use when authoring or reviewing simulation fixtures (mamut-music-os, mamut-diverter, or any other lab project that grows a `sim/` subtree).
allowed-tools: Read, Grep, Glob
---

# python-sim-fixture

## What it does

Several lab projects use a `sim/` Python subtree to drive simulation
or harness work alongside the production C/Rust code. This skill
audits the fixture shape so a fresh checkout can run the simulation
without folklore.

## Checks

1. **Entry points.** Either a `pytest`-runnable layout (`tests/` plus
   a top-level `conftest.py`) or a runnable simulator
   (`python -m sim.<entry>`) is documented in the project's README or
   smoke script.
2. **`conftest.py` discipline.** Fixtures defined at the highest
   useful scope; no test imports from another test file. No `sys.path`
   hacks (use `pyproject.toml` or `pytest.ini` `pythonpath` instead).
3. **Dependency declaration.** A `pyproject.toml` (or `requirements.txt`,
   `requirements-sim.txt`) lists exact deps with version constraints.
   No `pip install` calls inside source files.
4. **Reproducible RNG.** Any randomness uses a seeded `random.Random`
   or `numpy.random.Generator`; no naked `random.random()` /
   `np.random.rand()` at module top level.
5. **No vault-absolute paths.** Fixture files referenced by relative
   path from the project root or via `pkg_resources` /
   `importlib.resources`. No `/home/<name>/...`.
6. **Smoke runnability.** `py_compile` clean across the subtree at
   minimum; ideally `pytest -q --collect-only` clean.
7. **Generated artifacts.** Any output written under a temp dir or a
   `.gitignore`d path; not into the source tree.

## Procedure

1. Locate the `sim/` (or equivalent) root.
2. Walk the tree for the seven checks above.
3. Report findings with file:line.

## Output

Severities: `blocker`, `concern`, `nit`.

## Related

- `project-smoke-runner` — knows the per-project smoke command.
