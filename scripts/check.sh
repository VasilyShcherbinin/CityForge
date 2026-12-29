#!/bin/sh
# Run from the checkout root with Python and npm caches provisioned.
set -eu
uv sync --locked --offline
npm ci --prefix trial --ignore-scripts --offline --no-fund --no-audit
.venv/bin/ruff check src tests
.venv/bin/ruff format --check src tests
.venv/bin/pytest -q
