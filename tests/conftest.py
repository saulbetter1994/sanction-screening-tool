"""Test configuration — override database URL before any app imports."""

import os

# Override DATABASE_URL to use SQLite before app modules are imported
os.environ["DATABASE_URL"] = "sqlite+aiosqlite:///file::memory:?cache=shared&uri=true"
