"""Server-side access list — fail-closed membership check.

The list lives in `Settings.access_list` so it can be swapped without code
changes during the research pilot. Comparison is case-insensitive on the local
part *and* the domain (RFC 5321 allows case sensitivity but real-world inboxes
do not).
"""

from __future__ import annotations

from collections.abc import Iterable


def _normalise(email: str) -> str:
    return email.strip().lower()


def is_on_access_list(email: str, access_list: Iterable[str]) -> bool:
    target = _normalise(email)
    if not target:
        return False
    return any(target == _normalise(allowed) for allowed in access_list)
