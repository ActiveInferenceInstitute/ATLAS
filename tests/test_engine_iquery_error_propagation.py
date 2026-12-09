"""Engine and iQuery handlers degrade only for the errors they expect.

Narrowed from ``except Exception`` (ATLAS issue 006): data errors still turn
into ``False``/empty results, while unexpected errors now propagate.
"""

import networkx as nx
import pytest

from atlas.core.engine import ATLASEngine
from atlas.queries.iquery import iQuery


class Unexpected(RuntimeError):
    pass


class ReconcileFails(ATLASEngine):
    def __init__(self, error):
        super().__init__()
        self.error = error

    def reconcile_graph(self, *args, **kwargs):
        if self.error is not None:
            raise self.error
        return super().reconcile_graph(*args, **kwargs)


class ExplodingText:
    __slots__ = ()

    def __str__(self):
        raise Unexpected("text unavailable")


class ExplodingResult(dict):
    def __contains__(self, key):
        raise Unexpected("result index unavailable")


@pytest.mark.parametrize("method", ["add_entity", "add_pattern", "add_query"])
def test_graph_errors_still_report_false(method):
    engine = ReconcileFails(nx.NetworkXError("bad graph"))
    assert getattr(engine, method)("a", {"name": "a"}) is False


@pytest.mark.parametrize("method", ["add_entity", "add_pattern", "add_query"])
def test_unexpected_add_errors_propagate(method):
    engine = ReconcileFails(Unexpected("reconcile crashed"))
    with pytest.raises(Unexpected):
        getattr(engine, method)("a", {"name": "a"})


def test_unexpected_relationship_errors_propagate():
    engine = ReconcileFails(None)
    engine.add_entity("a", {})
    engine.add_entity("b", {})
    engine.error = Unexpected("reconcile crashed")
    with pytest.raises(Unexpected):
        engine.add_relationship("a", "b", "rel")
    with pytest.raises(Unexpected):
        engine.get_relationships("a")


def test_unexpected_query_matching_errors_propagate():
    engine = ATLASEngine()
    engine.add_entity("a", {"value": ExplodingText()})
    with pytest.raises(Unexpected):
        engine.query("anything")


def test_unhashable_node_id_still_returns_none():
    assert ATLASEngine().get_node(["unhashable"]) is None


def test_unexpected_export_errors_propagate(monkeypatch):
    engine = ATLASEngine()
    engine.add_entity("a", {"name": "a"})

    def crash(graph):
        raise Unexpected("writer crashed")

    monkeypatch.setattr(nx, "generate_graphml", crash)
    with pytest.raises(Unexpected):
        engine.export_graph("graphml")
    assert engine.export_graph("no-such-format") == ""


def test_malformed_query_result_still_reports_false():
    query = iQuery()
    assert query.add_result(5) is False


def test_unexpected_query_result_errors_propagate():
    query = iQuery()
    with pytest.raises(Unexpected):
        query.add_result(ExplodingResult(entity_id="a"))
    query.results[:] = [ExplodingResult(entity_id="a")]
    with pytest.raises(Unexpected):
        query.calculate_quality_score()
    with pytest.raises(Unexpected):
        query.calculate_confidence_score()
    with pytest.raises(Unexpected):
        query.start_execution()
