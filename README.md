<p align="center">
  <a href="https://tariquesani.github.io/aruuz-nigar/">
    Visit project website for more details! 
  </a>
</p>


# Aruuz Nigar - Urdu Poetry Scansion Tool

## What is Aruuz Nigar?

Aruuz Nigar is an Urdu poetry tool that helps poets and readers work with **arūz** and **ghazal rhyme**. For meter, it infers the taqti of individual lines and matches them against known **bahrs**. For ghazals, it can check **radeef** and **kafiya** (strict Urdu-script radeef detection, kafiya consistency against the matla, plus phonetic hints where applicable). It also ships with a **basic kafiya dictionary**: look up an Urdu word and browse rhyming words grouped by match quality. An **MCP server** exposes the same scansion and analysis capabilities to compatible AI assistants and editors.

The project has two parts: **Aruuz**, a reusable Python library (scansion, meter matching, and rhyme utilities), and **Nigar**, a Flask-based web frontend that exposes scansion, islah-style radeef/kafiya feedback, and the dictionary UI.

## Why create Aruuz Nigar?

Aruuz Nigar was created for my understanding of Urdu arūz. While tools such as Rekhta's taqti and Aruuz.com are available, Rekhta is proprietary and the publicly available Aruuz.com codebase is more than a decade old, written in C#. Aruuz Nigar aims to provide a modern, open source, developer friendly alternative with a clear semantic core that can run on both desktops and servers.

## How to use Aruuz Nigar?

### For Windows end-users

Download [**aruuznigar.exe**](https://github.com/tariquesani/aruuz-nigar/releases/latest/download/aruuznigar.exe), save it, and double-click it. It starts the web UI and the MCP server together, then opens your browser. If it does not, open `http://127.0.0.1:5000` manually. **No install, setup, or Python needed.**

**Note**: The executable runs locally: Flask on port **5000** (web UI and API) and the MCP server on port **8765** (SSE at `http://127.0.0.1:8765/sse`). All processing stays on your machine; no external network access is required for normal use. To connect a compatible AI assistant, point it at that MCP endpoint or install the [**Aruuz-Nigar.mcpb**](https://github.com/tariquesani/aruuz-nigar/releases/latest/download/Aruuz-Nigar.mcpb) bundle for tools such as Claude Desktop while Aruuz Nigar is running.

### For macOS end-users

This build is for Apple silicon Macs (M1 or newer). **No install, setup, or Python needed.**

1. Download [**AruuzNigar-macos-arm64.zip**](https://github.com/tariquesani/aruuz-nigar/releases/latest/download/AruuzNigar-macos-arm64.zip) and unzip it. You get **Aruuz Nigar**.
2. Double-click **Aruuz Nigar**. macOS reports that the developer cannot be verified.
3. Open **System Settings → Privacy & Security** and click **Open Anyway** next to Aruuz Nigar, then confirm **Open**. This approval is remembered.
4. The app stays in the Dock, starts the local servers, and opens your browser. If the browser does not open, go to `http://127.0.0.1:5000`. Choose **Quit** from the Dock icon when you are finished.

The app uses the same local ports as the Windows executable: Flask on **5000** and the MCP server on **8765** (`http://127.0.0.1:8765/sse`). If it cannot start, a dialog explains the failure. Details are saved in `Library/Logs/Aruuz Nigar/aruuznigar.log` inside your home folder.

All downloads, including older versions, are on the [**Releases**](https://github.com/tariquesani/aruuz-nigar/releases) page.

### For everyone else

**Installation:**

1. **Clone the repository:**
   ```bash
   git clone https://github.com/tariquesani/aruuz-nigar.git
   cd aruuz-nigar/
   ```

2. **Setup Virtual Environment**

   **Windows:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install --upgrade pip
   pip install -e .
   pip install -r requirements.txt
   ```

   **Linux/Mac:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install --upgrade pip
   pip install -e .
   pip install -r requirements.txt
   ```

3. **Run Aruuz Nigar (web + MCP):**
   ```bash
   python launcher.py
   ```
   This starts the Flask app at `http://127.0.0.1:5000` and the MCP server at `http://127.0.0.1:8765/sse` (same behavior as the Windows executable and the macOS app).

   For development you can run services separately: `python app.py` for the web UI only, and `python mcp/aruuznigar.py` for MCP after Flask is up. See `nigar/mcp/README.md` for the FastMCP dev inspector workflow.

4. **Docker (optional):**
   ```bash
   docker compose up -d
   ```
   Web UI: `http://<host>:5000`, MCP: `http://<host>:8765/sse`

5. **For developers, use as a Python library (Aruuz):**

   The installable library is `aruuz`. After the first PyPI release:

   ```bash
   pip install aruuz
   ```

   ```python
   from aruuz.scansion import Scansion
   from aruuz.models import Lines

   scanner = Scansion()
   line = Lines("نقش فریادی ہے کس کی شوخیِ تحریر کا")
   scanner.add_line(line)
   results = scanner.scan_lines()
   ```

## How accurate is Aruuz Nigar?

The test corpus has 14 poets, 20,826 lines, 10,413 shers, 3,742 poems.

| What you give it | All poets |
|---|---|
| A ghazal of three or more shers | 98.8% |
| One sher, the opening couplet | 94.7% |
| One line, a single misra | 80.7% |

Shorter input is less reliable. Give atleast four shers for relaible answers. The dataset used will soon be made public


## Project Structure

- `aruuz/` — Core Python library (scansion, meters, rhyme, trees)
    - `scansion/` — Scansion engine (`core.py`, word analysis/assignment, length scanners, meter matching, prosodic rules, scoring, `explanation_builder.py`)
    - `tree/` — Pattern matching (`code_tree.py`, `pattern_tree.py`, `state_machine.py`)
    - `database/` — Word lookup and packaged data (`word_lookup.py`, `aruuz_nigar.db`, `kafiya_index.pkl`, `word_metadata.json`, `word_vazn_metadata.json`)
    - `rhyme/` — Ghazal rhyme (`radeef.py`, `kafiya.py`, `kafiya_dict.py`, `text_utils.py`)
    - `utils/` — Text/diacritics and alignment (`text.py`, `araab.py`, `aligner.py`, `meter_align.py`, `meter_summaries.py`)
    - `meters.py`, `models.py` — Bahr definitions and data models
- `nigar/` — Flask UI, API, launcher, and MCP server
    - `app.py` — Flask application (Nigar web UI and `/api` routes)
    - `launcher.py` — Starts Flask + MCP together
    - `paths.py` — Resolves the repository root for source runs and desktop builds
    - `web/` — Frontend
        - `logging_config.py` — Flask logging setup for `debug.log` and `explain.log`
        - `templates/` — `index.html` (scansion), `islah.html`, `kafiya.html` (qafiya dictionary UI)
        - `api/` — JSON handlers (`scan.py`, `islah.py`, `meter_dominant.py`, `meter_distance.py`, `radeefkafiya.py`; discovery-based routing)
        - `static/` — CSS, JS, fonts, images
    - `mcp/` — MCP server (`aruuznigar.py`) for AI tool integration; see `nigar/mcp/README.md`
- Root wrappers, kept so existing commands, Docker, and desktop packaging still work
    - `app.py` — Starts the Flask app from `nigar.app`
    - `launcher.py` — Starts Flask + MCP from `nigar.launcher` (used by `aruuznigar.exe`, **Aruuz Nigar.app**, and recommended for local runs)
    - `mcp/aruuznigar.py` — Starts the MCP server from `nigar.mcp`
    - `serve_flask_mcp.py` — Alternate subprocess launcher for Flask + MCP
- `docs/` — MkDocs content (`index.md`, `CHANGELOG.md`, `guides/`, `api/openapi.yml`)
- `mkdocs/` — MkDocs config (`mkdocs.yml`), theme overrides, and `requirements-docs.txt`
- `scripts/` — CLI and maintenance tools
    - Scansion: `scan_poetry.py`, `scan_word.py`, `show_tree.py`
    - Rhyme/qafiya: `check_kafiya.py`, `check_radeef.py`, `get_kafiya.py`, `build_words_index.py`
    - Metadata: `build_word_metadata_json.py`, `build_word_vazn_json.py`
    - Releases: `release.py`
- `tests/` — `test_canonical_sher_to_bahr_mapping.py`, `test_aligner.py`, `legacy/` (older suites)
- Packaging and release
    - `setup.py`, `MANIFEST.in`, `requirements.txt` — Library install and app dependencies
    - `constraints-release.txt` — Pinned dependency versions for release builds
    - `aruuznigar.spec`, `aruuznigar.ico` — PyInstaller build for Windows `aruuznigar.exe` and the macOS **Aruuz Nigar.app**
    - `docker-compose.yml`, `Dockerfile.main`, `docker-entrypoint-main.sh` — Container deployment
- `.github/workflows/` — Release builds, PyPI publish, and docs deploy
- `CONTRIBUTING.md` — setup, package boundary, tests, and pull-request notes


## Notes

Word-level scansion intentionally over-generates. Canonical selection happens at line/meter level.

## Attribution

Based on the original [Aruuz](https://github.com/sayedzeeshan/Aruuz) by [Sayed Zeeshan Asghar](https://github.com/sayedzeeshan) (thank you!)

Urdu word list for the kafiya dictionary index: [urduhack/urdu-words](https://github.com/urduhack/urdu-words).

Original: GPL-2.0 licensed  
Aruuz Nigar Python port: GPL-3.0 licensed  
Ported by Dr. Tarique Sani, 2026

## Status

**In Development** 
- Works well for regular meters (bahr)
- Will work with some caveats for bahr-e-hindi and bahr-e-zamzama
- Does not support Rubai well

**Bug Reports and Feedback very welcome**

Aruuz Nigar is under active development, and bugs or incorrect scansion results are expected.
If you encounter issues, please report them using [GitHub Issues](https://github.com/tariquesani/aruuz-nigar/issues).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, where changes go, the `aruuz/` package boundary, and how to run the engine tests.

## Releasing

1. Add a `## 1.3.0 - YYYY-MM-DD` section to `docs/CHANGELOG.md` and commit it.
2. Push a matching tag: `git tag 1.3.0 && git push origin 1.3.0`.
3. The [Release](https://github.com/tariquesani/aruuz-nigar/actions/workflows/release.yml) workflow tests and builds the Windows app, the macOS app, and the MCP bundle, checks that the docs build, and creates a draft release.
4. Review the draft on the [Releases](https://github.com/tariquesani/aruuz-nigar/releases) page and publish it.
5. The [Deploy docs](https://github.com/tariquesani/aruuz-nigar/actions/workflows/docs.yml) workflow publishes the docs site from that tag.

Tags such as `1.3.0-beta` are marked as prereleases and do not update the docs site. To test the builds without creating a release, run the Release workflow manually from the Actions tab. To publish a docs-only fix between releases, run the Deploy docs workflow manually.

## Documentation
The core Python library (`aruuz/`) is extensively documented using module-level docstrings and inline explanations for all public classes and functions. These docstrings describe the intended behavior, inputs, outputs, and design rationale of the scansion engine, meter matching, tree traversal, scoring, rhyme (radeef/kafiya), kafiya dictionary lookup, and utility modules.

The existing source documentation is suitable for automatic API documentation generation using tools such as Sphinx or similar docstring-based systems. Generated API documentation is not published yet and will be added once the public interfaces stabilize further.


## License

GPL V3.0, See [LICENSE](./LICENSE) file in parent directory.
