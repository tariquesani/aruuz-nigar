# -*- coding: utf-8 -*-
"""
/api/taqti: POST poetry lines, return the classical taqti view for each line
(syllables under feet, sabab/watad parts, moving/still letter marks).
"""
import logging

from aruuz.utils.taqti_view import build_poem_view
from aruuz.utils.meter_blame import blame_line

logger = logging.getLogger(__name__)

MAX_LINES = 40
# Scan time grows faster than line length (a misra repeated 30 times does not
# finish in minutes), so overlong lines are refused rather than tying up a worker.
MAX_LINE_CHARS = 120
MAX_LINE_WORDS = 20
MAX_BLAME_WORDS = 12


def _get_text(req):
    data = req.get_json(force=True, silent=True)
    if isinstance(data, dict) and isinstance(data.get("text"), str):
        return data["text"]
    if req.form and "text" in req.form:
        return req.form.get("text", "")
    return req.get_data(as_text=True) or ""


def handle(request):
    """Handle /api/taqti. POST only; body is JSON {"text": "..."}, a form field, or raw text."""
    if request.method != "POST":
        return ({"error": "Method not allowed"}, 405)
    lines = [l.strip() for l in _get_text(request).split("\n") if l.strip()]
    if not lines:
        return ({"error": "Please enter at least one line of Urdu poetry"}, 400)
    if len(lines) > MAX_LINES:
        return ({"error": f"Please enter at most {MAX_LINES} lines"}, 400)
    for n, line in enumerate(lines, 1):
        if len(line) > MAX_LINE_CHARS or len(line.split()) > MAX_LINE_WORDS:
            return ({"error": f"Line {n} is too long for one misra (at most {MAX_LINE_WORDS} words, "
                              f"{MAX_LINE_CHARS} characters). Put each misra on its own line."}, 400)
    try:
        view = build_poem_view(lines)
        dom = view.get("dominant")
        if dom:
            # which word keeps a line out of the poem's bahr, and what would fit
            for text, line in zip(lines, view["lines"]):
                if not line.get("fits_dominant") and len(text.split()) <= MAX_BLAME_WORDS:
                    try:
                        line["blame"] = blame_line(text, dom["meter_name"])
                    except Exception:
                        line["blame"] = None
        return view
    except Exception:
        logger.exception("Error in /api/taqti")
        return ({"error": "Error processing lines"}, 500)
