# -*- mode: python ; coding: utf-8 -*-
# pyinstaller spec file for Aruuz Nigar
# Run with: uv sync --group desktop, then uv run pyinstaller --clean --noconfirm aruuznigar.spec
# Releases are built by .github/workflows/release.yml.
# Set ARUUZ_NIGAR_VERSION to stamp the macOS bundle version.
#
# Windows: onefile console executable (aruuznigar.exe)
# macOS: windowed onefile wrapped as "Aruuz Nigar.app"
#        Requires aruuznigar.icns beside this file. The macOS workflow
#        builds that icon from nigar/web/static/img/android-chrome-512x512.png.

import os
import sys

from PyInstaller.utils.hooks import collect_submodules, copy_metadata

block_cipher = None

def _include_mcp_submodule(name: str) -> bool:
    # mcp.cli requires typer (optional); launcher only needs server/SSE runtime.
    return not name.startswith("mcp.cli")


_mcp_hiddenimports = (
    collect_submodules("mcp", filter=_include_mcp_submodule)
    + collect_submodules("fastmcp")
    + collect_submodules("rich._unicode_data")
)

# fastmcp reads __version__ via importlib.metadata at import time
_mcp_datas = copy_metadata("fastmcp", recursive=True) + copy_metadata("mcp")

# nigar.web.api discovers its routes at runtime, so every module must be bundled.
_api_hiddenimports = [
    f"nigar.web.api.{name[:-3]}"
    for name in sorted(os.listdir(os.path.join(SPECPATH, "nigar", "web", "api")))
    if name.endswith(".py") and name != "__init__.py"
]

_app_version = os.environ.get("ARUUZ_NIGAR_VERSION", "0.1.0").split("-", 1)[0]


def _bundled(relative):
    """
    Source and destination for PyInstaller datas.

    Dest is a directory inside the bundle. For a file, that is its parent
    folder (e.g. nigar/mcp/aruuznigar.py -> nigar/mcp). For a folder, dest matches source.
    """
    path = os.path.join(*relative.split("/"))
    if os.path.isfile(path):
        dest = os.path.dirname(path)
        return path, dest if dest else "."
    return path, path


a = Analysis(
    ["launcher.py"],
    pathex=[],
    binaries=[],
    datas=[
        _bundled("nigar/web/templates"),
        _bundled("nigar/web/static"),
        _bundled("aruuz"),
        _bundled("nigar/mcp/aruuznigar.py"),
    ]
    + _mcp_datas,
    hiddenimports=[
        "flask",
        "jinja2",
        "markupsafe",
        "pkgutil",
        "httpx",
        "httpcore",
        "h11",
        "anyio",
        "starlette",
        "uvicorn",
        "sse_starlette",
        "pydantic",
        "pydantic_core",
        "nigar.web.logging_config",
        "nigar.app",
        "nigar.launcher",
    ]
    + _api_hiddenimports
    + _mcp_hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["mcp.cli"],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data)

if sys.platform == "darwin":
    _icns = os.path.join(SPECPATH, "aruuznigar.icns")
    if not os.path.isfile(_icns):
        raise SystemExit(
            "Missing aruuznigar.icns next to aruuznigar.spec. "
            "Generate it from nigar/web/static/img/android-chrome-512x512.png "
            "before building on macOS."
        )

    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        name="aruuznigar",
        debug=False,
        console=False,
        argv_emulation=False,
        icon=_icns,
    )
    app = BUNDLE(
        exe,
        name="Aruuz Nigar.app",
        icon=_icns,
        bundle_identifier="io.github.tariquesani.aruuz-nigar",
        info_plist={
            "CFBundleName": "Aruuz Nigar",
            "CFBundleDisplayName": "Aruuz Nigar",
            "CFBundleShortVersionString": _app_version,
            "CFBundleVersion": _app_version,
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "11.0",
        },
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        name="aruuznigar",
        debug=False,
        console=True,   # set True temporarily if you want a console
        icon="aruuznigar.ico",
    )
