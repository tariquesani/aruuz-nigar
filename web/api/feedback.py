# -*- coding: utf-8 -*-
"""
/api/feedback
  GET  ?poet=<slug>&ghazal=<n>   tallies of readers' verdicts on the engine's guesses
  POST {poet, ghazal, line, word, kind, verdict: "right"|"wrong"}   record one verdict
"""
import logging

from aruuz import feedback

logger = logging.getLogger(__name__)


def handle(request):
    try:
        if request.method == "GET":
            g = request.args.get("ghazal")
            return {"tallies": feedback.tallies(request.args.get("poet") or None, int(g) if g and g.isdigit() else None)}
        if request.method == "POST":
            data = request.get_json(silent=True) or {}
            tally = feedback.record(data)
            if tally is None:
                return ({"error": "Give poet, ghazal, line, word, kind and verdict (right or wrong)"}, 400)
            return {"ok": True, "tally": tally}
    except Exception:
        logger.exception("Error in /api/feedback")
        return ({"error": "Could not store the feedback"}, 500)
    return ({"error": "Method not allowed"}, 405)
