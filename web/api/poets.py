# -*- coding: utf-8 -*-
"""/api/poets: GET every poet in the studio with totals and top bahrs."""
import logging

from aruuz import poets

logger = logging.getLogger(__name__)


def handle(request):
    if request.method != "GET":
        return ({"error": "Method not allowed"}, 405)
    try:
        return poets.poets()
    except Exception:
        logger.exception("Error in /api/poets")
        return ({"error": "Could not list the poets"}, 500)
