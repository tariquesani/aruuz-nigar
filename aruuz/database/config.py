"""
Database configuration module for Aruuz.

Provides database path resolution with environment variable override support.
"""

import os
from functools import lru_cache
from pathlib import Path


# Database filename
DB_FILENAME = 'aruuz_nigar.db'

# Environment variable name for database path override
DB_PATH_ENV_VAR = 'ARUUZ_DB_PATH'


def get_db_path() -> str:
    """
    Get the database path, checking environment variable first, then default.
    
    Checks ARUUZ_DB_PATH environment variable first. If not set, falls back
    to the default path: aruuz_nigar.db in the same directory as this config file
    (python/aruuz/database/aruuz_nigar.db).
    
    The function validates that the file exists and returns an absolute path.
    
    Returns:
        str: Absolute path to the database file
        
    Raises:
        FileNotFoundError: If the database file does not exist at the resolved path
    """
    env_path = os.getenv(DB_PATH_ENV_VAR)
    if env_path:
        return _existing(os.path.abspath(env_path))
    return _default_db_path()


@lru_cache(maxsize=1)
def _default_db_path() -> str:
    """
    The dictionary beside this file. It does not move while the program runs,
    so it is found once; a failure is not remembered.
    """
    return _existing(str(Path(__file__).resolve().parent / DB_FILENAME))


def _existing(db_path: str) -> str:
    """The path itself, or a FileNotFoundError that says what was tried."""
    if not os.path.exists(db_path):
        config_file_loc = Path(__file__).resolve()
        raise FileNotFoundError(
            f"Database file not found at: {db_path}\n"
            f"Config file location: {config_file_loc}\n"
            f"Config directory: {config_file_loc.parent}\n"
            f"Set {DB_PATH_ENV_VAR} environment variable to override the default path."
        )
    return db_path
