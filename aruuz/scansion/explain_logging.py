"""
Explain Logging Helper

Provides access to the explain logger for user-facing semantic event logging.
"""

import logging


def get_explain_logger():
    """
    Get the explain logger instance.

    The explain logger is named ``aruuz.explain``. Applications that want
    explain records written to a file should attach their own handlers.
    Library use leaves the logger unconfigured, so a normal scan stays quiet
    and does not create a ``logs/`` directory.

    Returns:
        Logger instance named 'aruuz.explain'
    """
    return logging.getLogger('aruuz.explain')
