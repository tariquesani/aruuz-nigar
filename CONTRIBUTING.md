# Contributing to Aruuz Nigar

Thanks for helping with Aruuz Nigar. This project has two parts:

- **Aruuz** — the installable Python library in `aruuz/`
- **Nigar** — the Flask UI, API, launcher, and MCP server in `nigar/`

Please keep those parts separate. Agent-specific rules also live in [`AGENTS.md`](AGENTS.md).

## Setup

```bash
git clone https://github.com/tariquesani/aruuz-nigar.git
cd aruuz-nigar/
```

Install [uv](https://docs.astral.sh/uv/), then:

```bash
uv sync
```

Run the app with `uv run python launcher.py`. Library use starts from `aruuz.scansion.Scansion`. See [`README.md`](README.md) for ports and desktop builds.

Build the docs with the `docs` group:

```bash
uv sync --group docs
uv run python -m mkdocs build -f mkdocs/mkdocs.yml
```

## Where changes go

| Change | Location |
|---|---|
| Scansion, meters, rhyme, dictionary lookup | `aruuz/` |
| Flask routes and JSON API | `nigar/app.py`, `nigar/web/api/` |
| HTML, CSS, JS, fonts, images | `nigar/web/` |
| MCP server | `nigar/mcp/` |
| Compatibility wrappers | `app.py`, `launcher.py`, `mcp/aruuznigar.py` |
| Engine tests | `tests/` |
| User and developer docs | `docs/` for content; `mkdocs/` for config and theme overrides |
| Review notes | `reviews/` |

`docs/` is the MkDocs content. Config and theme overrides live in `mkdocs/`. Docs dependencies are the uv `docs` group in `pyproject.toml`. `reviews/` is for review notes and is not published unless that is the intent.

## Package boundary

`aruuz/` is the installable library. Keep it free of frontend and presentation code.

Allowed in `aruuz/`:

- scansion, meters, rhyme, and dictionary lookup
- `aruuz/database/*.db`
- `aruuz/database/*.pkl`
- `aruuz/database/*.json`

Keep outside `aruuz/`:

- Flask/UI, Studio, brand assets, and HTML/JS/CSS
- corpus browsers, poet indexes, atlas views, and feedback forms
- presentation helpers such as taqti display and word notes
- corpus JSON, runtime caches, and feedback logs

`pyproject.toml` packages `aruuz` and its subpackages, so any module placed under `aruuz/` is installed with the library. Desktop builds also bundle the whole `aruuz/` folder. Do not write runtime files into the package directory.

## Tests

After a scansion, meter, lookup, or rhyme change, run:

```bash
uv run pytest tests/test_canonical_sher_to_bahr_mapping.py tests/test_aligner.py tests/test_dual_five_letter_readings.py tests/test_prosodic_rules_once.py
```

A passing canonical dominant bahr does not cover a dictionary-code change. If lookup codes moved, compare before/after codes as well.

New tests belong in `tests/`, not in `aruuz/`.

## Bug reports

Open a [GitHub issue](https://github.com/tariquesani/aruuz-nigar/issues). For a wrong bahr, use the sher template and include:

- the sher in Urdu
- the bahr you expected
- the bahr Aruuz Nigar returned
- whether Rekhta Taqti or Aruuz.com agrees

## Pull requests

- Keep the PR scoped to one kind of change.
- Say whether the change is library, UI, docs, or packaging
- Do not add corpus data, caches, or UI modules under `aruuz/`

By contributing, you agree that your work is licensed under GPL-3.0, the same license as this repository.
