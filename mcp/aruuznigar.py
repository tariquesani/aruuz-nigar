#!/usr/bin/env python3
"""Root wrapper for the Nigar MCP server.

The Docker entrypoint rewrites the host string below from 127.0.0.1 to 0.0.0.0
so the SSE server is reachable on the mapped container port.
"""

import sys
from pathlib import Path

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from nigar.mcp.aruuznigar import mcp

if __name__ == "__main__":
    mcp.run(transport="sse", host="127.0.0.1", port=8765)
