"""Error paths kept after narrowing the broad excepts in helpers and the HTTP interface."""

import pytest

from atlas.interfaces.prompt_interface import HTTPPromptInterface
from atlas.utils.helpers import calculate_metrics


ZEROED = {'mean': 0.0, 'median': 0.0, 'std': 0.0, 'min': 0.0, 'max': 0.0, 'count': 0}


def test_non_numeric_values_degrade_to_zeroed_metrics():
    assert calculate_metrics(["a", "b"]) == ZEROED


def test_overflowing_variance_degrades_to_zeroed_metrics():
    assert calculate_metrics([1e308, -1e308, 10**400]) == ZEROED


def test_unexpected_errors_are_no_longer_swallowed():
    class Exploding(float):
        def __lt__(self, other):
            raise RuntimeError("comparison unavailable")

    with pytest.raises(RuntimeError, match="comparison unavailable"):
        calculate_metrics([Exploding(1.0), Exploding(2.0)])


def test_http_transform_reraises_unsupported_method():
    interface = HTTPPromptInterface("http://127.0.0.1:9", method="PUT")
    with pytest.raises((ValueError, ImportError)):
        interface.transform({"q": 1})


def test_http_failure_becomes_a_failure_result_through_execute():
    interface = HTTPPromptInterface("http://127.0.0.1:9", method="PUT")
    result = interface.execute({"q": 1})
    assert result["success"] is False and result["data"] is None
    assert interface.error_count == 1
