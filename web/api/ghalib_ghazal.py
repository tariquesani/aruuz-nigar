# -*- coding: utf-8 -*-
"""/api/ghalib/ghazal?n=<number>: GET the full classical view of one ghazal."""
import logging

from aruuz import ghalib

logger = logging.getLogger(__name__)


def handle(request):
    if request.method != "GET":
        return ({"error": "Method not allowed"}, 405)
    try:
        number = int(request.args.get("n", ""))
    except ValueError:
        return ({"error": "Give the ghazal number as ?n=<number>"}, 400)
    try:
        data = ghalib.ghazal(number)
    except Exception:
        logger.exception("Error in /api/ghalib/ghazal")
        return ({"error": "Could not scan this ghazal"}, 500)
    if data is None:
        return ({"error": f"No ghazal numbered {number}"}, 404)
    return data
