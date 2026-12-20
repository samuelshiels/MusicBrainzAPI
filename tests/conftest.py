from collections.abc import Generator

import pytest

# tests/conftest.py
import responses as responses_lib
from responses import RequestsMock


@pytest.fixture
def responses() -> Generator[RequestsMock]:
    with responses_lib.RequestsMock() as rsps:
        yield rsps
