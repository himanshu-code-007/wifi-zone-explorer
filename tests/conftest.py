from pathlib import Path

import pytest

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


@pytest.fixture
def fx():
    """fx('valid.csv') -> absolute path of a fixture file."""
    return lambda name: FIXTURES / name
