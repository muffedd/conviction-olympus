"""CLI entry: `python -m conviction` delegates to conviction.cli.main."""

import sys

from .cli import main

sys.exit(main())
