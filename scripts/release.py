"""Helpers used by .github/workflows/release.yml."""

import argparse
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHANGELOG = ROOT / "docs" / "CHANGELOG.md"
VERSION_RE = re.compile(r"^\d+\.\d+\.\d+(-[0-9A-Za-z][0-9A-Za-z.-]*)?$")
HEADING_RE = re.compile(r"^## +(\S+)(?: +-.*)? *$")

FLASK_URL = "http://127.0.0.1:5000"
MCP_PORT = 8765
SMOKE_TIMEOUT_S = 90


def changelog_sections(text: str) -> dict[str, str]:
    """Map each `## <version>` heading in the changelog to its body."""
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            match = HEADING_RE.match(line)
            current = match.group(1) if match else None
            if current is not None:
                sections[current] = []
            continue
        if current is not None:
            sections[current].append(line)
    return {version: "\n".join(body).strip() for version, body in sections.items()}


def load_sections() -> dict[str, str]:
    return changelog_sections(CHANGELOG.read_text(encoding="utf-8"))


def resolve_version(version: str | None) -> str:
    sections = load_sections()
    if not version:
        version = next((v for v in sections if VERSION_RE.match(v)), None)
        if version is None:
            raise SystemExit("No version found in docs/CHANGELOG.md")
    if not VERSION_RE.match(version):
        raise SystemExit(f"Invalid version {version!r}; expected a form like 1.3.0 or 1.3.0-beta")
    if not sections.get(version):
        raise SystemExit(f"docs/CHANGELOG.md has no section for {version}")
    return version


def release_notes(version: str, repo: str) -> str:
    changes = load_sections()[version]
    return f"""Windows users can download `aruuznigar.exe` from the assets below.

macOS users on Apple silicon (M1 or newer) can download `AruuzNigar-macos-arm64.zip`. Unzip it to get **Aruuz Nigar**. The app is unsigned, so on first launch allow it from **System Settings → Privacy & Security → Open Anyway**.

The MCP server can be installed in compatible clients using `Aruuz-Nigar.mcpb`. This bundle is for Windows and needs Aruuz Nigar to be running.

{changes}

See the complete list of changes in the [CHANGELOG](https://github.com/{repo}/blob/{version}/docs/CHANGELOG.md).

Please report any bugs using the [GitHub Issues](https://github.com/{repo}/issues).
"""


def stage_mcpb(version: str, dest: Path) -> None:
    """Copy nigar/mcp/ to dest and stamp the release version into its manifest."""
    shutil.copytree(
        ROOT / "nigar" / "mcp",
        dest,
        ignore=shutil.ignore_patterns("__pycache__", "__init__.py"),
    )
    manifest_path = dest / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["version"] = version
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _status(url: str) -> int | None:
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except (urllib.error.URLError, TimeoutError, OSError):
        return None


def _port_open(port: int) -> bool:
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=2):
            return True
    except OSError:
        return False


def _wait_for(proc: subprocess.Popen, check, what: str) -> None:
    deadline = time.monotonic() + SMOKE_TIMEOUT_S
    while time.monotonic() < deadline:
        if check():
            return
        if proc.poll() is not None:
            raise RuntimeError(f"App exited with code {proc.returncode} before {what} was ready")
        time.sleep(0.5)
    raise RuntimeError(f"{what} was not ready within {SMOKE_TIMEOUT_S}s")


def _stop(proc: subprocess.Popen) -> None:
    if os.name == "nt":
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True)
    else:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    proc.wait(timeout=30)


def smoke_test(executable: Path) -> None:
    """Start a packaged build and check that its servers and API routes respond."""
    if _port_open(5000) or _port_open(MCP_PORT):
        raise SystemExit("Port 5000 or 8765 is already in use")

    log_path = Path(tempfile.gettempdir()) / "aruuznigar-smoke.log"
    with open(log_path, "wb") as log:
        proc = subprocess.Popen(
            [str(executable.resolve())],
            stdout=log,
            stderr=subprocess.STDOUT,
            start_new_session=os.name != "nt",
        )
        try:
            _wait_for(proc, lambda: _status(f"{FLASK_URL}/heartbeat") == 200, "Flask")
            _wait_for(proc, lambda: _port_open(MCP_PORT), "MCP server")

            status = _status(f"{FLASK_URL}/")
            if status != 200:
                raise RuntimeError(f"/ returned {status}")

            modules = [
                module
                for module in sorted((ROOT / "nigar" / "web" / "api").glob("*.py"))
                if module.name != "__init__.py"
            ]
            if not modules:
                raise RuntimeError("No API route modules found to smoke test")
            for module in modules:
                route = "/api/" + module.stem.replace("_", "/")
                status = _status(FLASK_URL + route)
                if status is None or status == 404 or status >= 500:
                    raise RuntimeError(f"{route} returned {status}")
                print(f"{route}: {status}")
        except Exception as exc:
            _stop(proc)
            log.flush()
            print(log_path.read_text(encoding="utf-8", errors="replace"), file=sys.stderr)
            raise SystemExit(f"Smoke test failed: {exc}")
        _stop(proc)
    print("Smoke test passed")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    version_cmd = commands.add_parser("version", help="Validate a release version")
    version_cmd.add_argument("version", nargs="?", default="")

    notes_cmd = commands.add_parser("notes", help="Write release notes")
    notes_cmd.add_argument("version")
    notes_cmd.add_argument("--repo", required=True)
    notes_cmd.add_argument("--output", type=Path, required=True)

    mcpb_cmd = commands.add_parser("stage-mcpb", help="Stage a versioned copy of nigar/mcp/")
    mcpb_cmd.add_argument("version")
    mcpb_cmd.add_argument("dest", type=Path)

    smoke_cmd = commands.add_parser("smoke", help="Smoke test a packaged build")
    smoke_cmd.add_argument("executable", type=Path)

    args = parser.parse_args()
    if args.command == "version":
        print(resolve_version(args.version))
    elif args.command == "notes":
        version = resolve_version(args.version)
        args.output.write_text(release_notes(version, args.repo), encoding="utf-8")
    elif args.command == "stage-mcpb":
        stage_mcpb(resolve_version(args.version), args.dest)
    elif args.command == "smoke":
        smoke_test(args.executable)


if __name__ == "__main__":
    main()
