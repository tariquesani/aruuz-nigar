# -*- coding: utf-8 -*-
"""
/api/taqti: POST poetry lines, return the classical taqti view for each line
(syllables under feet, sabab/watad parts, moving/still letter marks).
"""
import logging

from aruuz.utils.taqti_view import build_poem_view

logger = logging.getLogger(__name__)

MAX_LINES = 40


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
    try:
        return build_poem_view(lines)
    except Exception:
        logger.exception("Error in /api/taqti")
        return ({"error": "Error processing lines"}, 500)
