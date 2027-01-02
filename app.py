#!/usr/bin/env python3
"""Root wrapper for the Nigar Flask application."""

from nigar.app import app

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)
