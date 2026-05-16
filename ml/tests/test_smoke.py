"""Phase 0 smoke — proves the fixtures package imports."""

import fixtures


def test_package_imports() -> None:
    assert fixtures is not None
