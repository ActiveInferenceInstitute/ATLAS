"""Error paths kept after narrowing the broad excepts in helpers and the HTTP interface."""

import sys
import types

import pytest

from atlas.interfaces.prompt_interface import HTTPPromptInterface
from atlas.utils.helpers import calculate_metrics


ZEROED = {'mean': 0.0, 'median': 0.0, 'std': 0.0, 'min': 0.0, 'max': 0.0, 'count': 0}


def test_non_numeric_values_degrade_to_zeroed_metrics():
    assert calculate_metrics(["a", "b"]) == ZEROED


def test_empty_values_include_zero_count():
    assert calculate_metrics([]) == ZEROED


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


def test_http_transform_passes_configured_timeout(monkeypatch):
    calls = []

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"ok": True}

    def get(url, **kwargs):
        calls.append(("GET", kwargs))
        return Response()

    def post(url, **kwargs):
        calls.append(("POST", kwargs))
        return Response()

    monkeypatch.setitem(
        sys.modules, "requests", types.SimpleNamespace(get=get, post=post)
    )

    get_interface = HTTPPromptInterface(
        "https://example.invalid/api", method="GET", timeout=5.5
    )
    assert get_interface.transform({"q": 1}) == {"ok": True}
    assert calls[-1] == (
        "GET",
        {"params": {"q": 1}, "headers": {}, "timeout": 5.5},
    )

    post_interface = HTTPPromptInterface(
        "https://example.invalid/api", method="POST", timeout=2
    )
    assert post_interface.transform({"q": 1}) == {"ok": True}
    assert calls[-1] == (
        "POST",
        {"json": {"q": 1}, "headers": {}, "timeout": 2.0},
    )


@pytest.mark.parametrize("timeout", [0, -1, float("inf"), float("nan")])
def test_http_timeout_must_be_positive_and_finite(timeout):
    with pytest.raises(ValueError, match="positive finite"):
        HTTPPromptInterface("https://example.invalid/api", timeout=timeout)
