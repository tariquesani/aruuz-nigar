# -*- coding: utf-8 -*-
"""/api/poets/ghazal?p=<slug>&n=<number>: GET the full classical view of one ghazal."""
import logging

from aruuz import poets

logger = logging.getLogger(__name__)


def handle(request):
    if request.method != "GET":
        return ({"error": "Method not allowed"}, 405)
    slug = request.args.get("p", "")
    try:
        number = int(request.args.get("n", ""))
    except ValueError:
        return ({"error": "Give the ghazal number as ?n=<number>"}, 400)
    try:
        data = poets.ghazal(slug, number)
    except Exception:
        logger.exception("Error in /api/poets/ghazal")
        return ({"error": "Could not scan this ghazal"}, 500)
    if data is None:
        return ({"error": f"No ghazal {number} for {slug!r}"}, 404)
    return data
