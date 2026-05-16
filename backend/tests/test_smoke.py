"""Phase 0 smoke test — proves the package imports."""

import app


def test_package_imports() -> None:
    assert app.__version__ == "0.1.0"
