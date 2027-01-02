---
name: aruuz-library
description: Applies Aruuz Python library standards for packaging, public API, typing, data files, and verification in the aruuz-nigar repository. Use when creating, refactoring, reviewing, packaging, or testing the installable aruuz library under aruuz/. Do not apply this skill to Nigar, MCP, launcher, templates, Docker, or desktop packaging.
---

# Aruuz library standards

Use this skill only for the installable Aruuz library: `aruuz/` and the packaging that installs that library.

Keep Nigar and other application surfaces out of scope: `nigar/`, root wrappers (`app.py`, `launcher.py`, `mcp/`, `serve_flask_mcp.py`), templates, static assets, Docker, and desktop builds.

Follow the package boundary in `AGENTS.md`. `aruuz/` may contain scansion, meters, rhyme, dictionary lookup, and packaged data (`database/*.db`, `database/*.pkl`, `database/*.json`). Keep Flask/UI, presentation helpers, corpus browsers, runtime caches, and logs outside `aruuz/`. Do not write runtime files into the package directory.

Aruuz is a reusable library published as `aruuz`. Prioritize public API stability, quiet imports, strict typing on public surfaces, empty runtime dependencies, and unchanged scansion/rhyme behavior unless the task is an accuracy change.

## 1. Layout

Keep the current monorepo layout. Do not move the package to `src/aruuz/` unless the user explicitly asks for that migration.

```text
aruuz-nigar/
├── pyproject.toml               # library packaging and uv project config
├── uv.lock                      # committed lockfile
├── aruuz/
│   ├── __init__.py              # __version__, NullHandler; re-exports optional
│   ├── py.typed                 # empty PEP 561 marker
│   ├── models.py
│   ├── meters.py
│   ├── scansion/
│   ├── rhyme/
│   ├── tree/
│   ├── utils/
│   └── database/                # lookup code + packaged data files
└── tests/                       # library tests live here, never under aruuz/
```

`src/` layout is optional later. Current imports, editable installs, and desktop bundles already use `aruuz/` at the repository root.

## 2. Packaging and dependencies

- The refactor starts with uv: root `pyproject.toml`, committed `uv.lock`, and `uv sync` / `uv run` for library work.
- Package only `aruuz` and its subpackages. Nigar must not be installed as part of the library wheel.
- Keep runtime `dependencies` empty unless the engine truly needs a third-party package.
- Use loose lower bounds (`>=`) for any future runtime dependency. Avoid upper-bound caps unless a known break exists.
- Put Flask, FastMCP, pytest, ruff, and pyright in optional extras or dependency groups, never in Aruuz runtime dependencies.
- Include packaged data in the wheel: `aruuz/database/*.db`, `*.pkl`, and `*.json`.
- Include the empty marker file `aruuz/py.typed` in the source tree and in the built wheel. That file tells downstream type checkers that Aruuz ships inline annotations.
- Use PEP 621 `pyproject.toml` with hatchling or setuptools. Keep a working editable install for contributors (`uv sync` locally; `pip install aruuz` remains valid for PyPI users).
- Library version lives in `aruuz.__version__`. App changelog and app version live in `docs/CHANGELOG.md` and are a separate release concern.

## 3. Public API and encapsulation

Supported consumer imports:

- `from aruuz.scansion import Scansion`
- `from aruuz.models import Lines, Words, LineScansionResult, LineScansionResultFuzzy`
- `from aruuz.rhyme import check_radeef, check_kafiya`
- `from aruuz.rhyme.kafiya_dict import KafiyaDict, KafiyaResult, KafiyaMatch`

Treat those modules and names as the public surface unless a task is explicitly redefining the API. `aruuz.database` has no public import surface. Path helpers stay internal; callers use `Scansion()` and `KafiyaDict.load()`. Other modules (`tree`, syllabifier, scoring internals, length scanners, deprecated helpers) are internal.

- Define `__all__` on public modules.
- Keep `__init__.py` limited to version, logging setup, and re-exports.
- Importing `aruuz` or its public modules must not open the database, create `logs/`, configure root logging, or print.
- Resolve data paths on first use. Documented environment overrides are allowed: `ARUUZ_DB_PATH`, `KAFIYA_INDEX_PATH`, `WORD_METADATA_PATH`, `WORD_VAZN_METADATA_PATH`.
- Use `logging.getLogger(__name__)`. Keep `NullHandler` on the `aruuz` logger. Explain records belong on `aruuz.explain`; applications attach handlers.
- Prefer a small Aruuz exception type for data-file and lookup failures over bare `Exception`.
- Pass configuration through constructors and function arguments. `Scansion(word_lookup=...)` is the existing injection point.

## 4. Typing and models

- Ship `aruuz/py.typed`.
- Annotate public functions, methods, and constants.
- Use `X | None` and built-in generics in new code. Keep supported Python at `>=3.12`.
- Use keyword-only arguments on new public APIs after the first one or two positional parameters. Changing existing signatures is a versioned API change.
- `Words` and `Lines` are mutable working objects used during scansion. Keep that design.
- Use `@dataclass(frozen=True, slots=True)` for new immutable result or value objects.
- Do not add Pydantic to the library.
- `Scansion.get_scansion()` currently returns nested dictionaries. Preserve that contract unless the task is an explicit API change.

## 5. Tests and docs

- Put tests in `tests/`.
- Keep engine accuracy tests passing. A canonical bahr match does not cover a dictionary-code change.
- Add public-surface tests that import the supported consumer paths above.
- CI runs `uv run pytest tests --ignore=tests/legacy`.
- Write Google-style docstrings on public modules, classes, and functions: parameters, returns, and raised errors.
- Do not change meter matching, dictionary codes, or rhyme results as a side effect of packaging, typing, or layout work.

## 6. Verification gates

Before finishing an Aruuz library, packaging, or public-API change, run:

```bash
uv run ruff format --check aruuz tests
uv run ruff check aruuz tests
uv run pyright
uv run pytest tests --ignore=tests/legacy
```

When packaging, exports, or package data change:

```bash
uv build --no-sources
```

Confirm the wheel contains `aruuz/py.typed` and the packaged database files, does not install `tests`, and that a scan from the installed wheel does not create `logs/`.

## 7. Reject

- Moving presentation, Flask, or Nigar helpers into `aruuz/`
- Adding Flask or MCP dependencies to the Aruuz wheel
- Import-time database access, log-file creation, or `print()` in library code
- Mutable default arguments
- Rewriting `Words` / `Lines` as frozen dataclasses during unrelated work
- Treating every current `aruuz.scansion` re-export as a permanent public API
