"""
Setup script for Aruuz Python package
"""
from setuptools import find_packages, setup

LONG_DESCRIPTION = """\
# Aruuz

Aruuz is a Python library for Urdu poetry scansion, meter matching, and kafiya lookup.

```python
from aruuz.scansion import Scansion
from aruuz.models import Lines

scanner = Scansion()
scanner.add_line(Lines("نقش فریادی ہے کس کی شوخیِ تحریر کا"))
results = scanner.scan_lines()
```

The package includes the lexicon database and kafiya dictionary data used by the engine.

Project site: https://tariquesani.github.io/aruuz-nigar/
"""

setup(
    name="aruuz",
    version="0.1.0",
    description="Urdu poetry scansion, meter matching, and kafiya lookup",
    long_description=LONG_DESCRIPTION,
    long_description_content_type="text/markdown",
    author="Dr. Tarique Sani",
    license="GPL-3.0-only",
    license_files=["LICENSE"],
    url="https://github.com/tariquesani/aruuz-nigar",
    project_urls={
        "Homepage": "https://tariquesani.github.io/aruuz-nigar/",
        "Source": "https://github.com/tariquesani/aruuz-nigar",
        "Issues": "https://github.com/tariquesani/aruuz-nigar/issues",
    },
    packages=find_packages(include=["aruuz", "aruuz.*"]),
    python_requires=">=3.12",
    install_requires=[],
    include_package_data=True,
    package_data={
        "aruuz": [
            "database/*.db",
            "database/*.pkl",
            "database/*.json",
        ],
    },
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Developers",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.12",
        "Topic :: Text Processing :: Linguistic",
    ],
)
