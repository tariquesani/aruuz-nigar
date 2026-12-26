# -*- coding: utf-8 -*-
"""/api/poets/index?p=<slug>: GET one summary row per ghazal of a poet."""
import logging

from aruuz import poets

logger = logging.getLogger(__name__)


def handle(request):
    if request.method != "GET":
        return ({"error": "Method not allowed"}, 405)
    slug = request.args.get("p", "")
    try:
        data = poets.index(slug)
    except Exception:
        logger.exception("Error in /api/poets/index")
        return ({"error": "Could not load this poet's ghazals"}, 500)
    if data is None:
        return ({"error": f"No poet {slug!r}"}, 404)
    return data
