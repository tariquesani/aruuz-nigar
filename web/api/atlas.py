# -*- coding: utf-8 -*-
"""
/api/atlas: GET the map of bahrs: every meter with its feet, family,
variants and zihaf derivation; Khalil's circles; the zihaf table; the
meter graph; and which Ghalib ghazals use each meter.
"""
import logging

from aruuz.prosody_atlas import atlas

logger = logging.getLogger(__name__)


def handle(request):
    if request.method != "GET":
        return ({"error": "Method not allowed"}, 405)
    try:
        return atlas()
    except Exception:
        logger.exception("Error in /api/atlas")
        return ({"error": "Could not build the bahr atlas"}, 500)
