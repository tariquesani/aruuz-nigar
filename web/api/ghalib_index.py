# -*- coding: utf-8 -*-
"""/api/ghalib/index: GET one summary row per ghazal of Ghalib's divan."""
import logging

from aruuz import ghalib

logger = logging.getLogger(__name__)


def handle(request):
    if request.method != "GET":
        return ({"error": "Method not allowed"}, 405)
    try:
        return ghalib.index()
    except Exception:
        logger.exception("Error in /api/ghalib/index")
        return ({"error": "Could not load the divan index"}, 500)
