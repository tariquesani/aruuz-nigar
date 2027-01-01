"""
Database configuration module for Aruuz.

Provides database path resolution with environment variable override support.
"""

import os
from functools import lru_cache
from pathlib import Path


# Database filename
DB_FILENAME = 'aruuz_nigar.db'
KAFIYA_INDEX_FILENAME = 'kafiya_index.pkl'
WORD_METADATA_FILENAME = 'word_metadata.json'
WORD_VAZN_METADATA_FILENAME = 'word_vazn_metadata.json'

# Environment variable name for database path override
DB_PATH_ENV_VAR = 'ARUUZ_DB_PATH'
KAFIYA_INDEX_ENV_VAR = 'KAFIYA_INDEX_PATH'
WORD_METADATA_ENV_VAR = 'WORD_METADATA_PATH'
WORD_VAZN_METADATA_ENV_VAR = 'WORD_VAZN_METADATA_PATH'


def _resolve_data_path(filename: str, env_var: str) -> str:
    """Return an existing package data file, honoring an environment override."""
    env_path = os.getenv(env_var)
    if env_path:
        data_path = os.path.abspath(env_path)
    else:
        data_path = str(Path(__file__).resolve().parent / filename)

    if not os.path.exists(data_path):
        raise FileNotFoundError(
            f"Data file not found at: {data_path}\n"
            f"Set {env_var} environment variable to override the default path."
        )
    return data_path


@lru_cache(maxsize=1)
def _default_db_path() -> str:
    """The dictionary beside this file; resolving the path is slow on Windows."""
    return str(Path(__file__).resolve().parent / DB_FILENAME)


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
    # Check environment variable first
    env_path = os.getenv(DB_PATH_ENV_VAR)
    if env_path:
        db_path = os.path.abspath(env_path)
    else:
        # Fall back to default path: database file in the same directory as config.py
        # This module is at: python/aruuz/database/config.py
        # Database is at: python/aruuz/database/aruuz_nigar.db
        db_path = _default_db_path()
    
    # Validate file exists
    if not os.path.exists(db_path):
        # Provide helpful error message with what we tried
        config_file_loc = Path(__file__).resolve()
        config_dir_loc = config_file_loc.parent
        raise FileNotFoundError(
            f"Database file not found at: {db_path}\n"
            f"Config file location: {config_file_loc}\n"
            f"Config directory: {config_dir_loc}\n"
            f"Set {DB_PATH_ENV_VAR} environment variable to override the default path."
        )
    
    return db_path


def get_kafiya_index_path() -> str:
    """Return the packaged kafiya index path, or KAFIYA_INDEX_PATH if set."""
    return _resolve_data_path(KAFIYA_INDEX_FILENAME, KAFIYA_INDEX_ENV_VAR)


def get_word_metadata_path() -> str:
    """Return the packaged word metadata path, or WORD_METADATA_PATH if set."""
    return _resolve_data_path(WORD_METADATA_FILENAME, WORD_METADATA_ENV_VAR)


def get_word_vazn_metadata_path() -> str:
    """Return the packaged vazn metadata path, or WORD_VAZN_METADATA_PATH if set."""
    return _resolve_data_path(WORD_VAZN_METADATA_FILENAME, WORD_VAZN_METADATA_ENV_VAR)

