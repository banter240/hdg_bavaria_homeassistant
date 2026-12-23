"""Config entry migration steps for HDG Bavaria Boiler."""

from __future__ import annotations

from typing import Any

# Ordered (target_version, migration_fn) pairs; a step runs when
# entry.version < target_version.
MIGRATION_STEPS: list[tuple[int, Any]] = []
