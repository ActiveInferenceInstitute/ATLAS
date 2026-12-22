"""Narrowed visualization handlers (ATLAS issue 008).

Expected data/graph/I-O errors still degrade exactly as before; an unexpected
error (here a RuntimeError from a broken engine) now propagates instead of
being swallowed into an error result or logged as a plotting failure.
"""

import logging

import pytest

pytest.importorskip("matplotlib", reason="needs the viz extra")

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import networkx as nx  # noqa: E402

from atlas.visualization.graph_viz import GraphVisualizer  # noqa: E402
from atlas.visualization.metrics_viz import MetricsVisualizer  # noqa: E402
from atlas.visualization.network_viz import NetworkVisualizer  # noqa: E402
from atlas.visualization.pattern_viz import PatternVisualizer  # noqa: E402


class BrokenEngine:
    """Truthy engine whose every attribute access fails unexpectedly."""

    def __getattr__(self, name):
        raise RuntimeError(f"engine unavailable: {name}")


class GraphEngine:
    """Minimal engine serving a fixed graph."""

    def __init__(self, graph, export=""):
        self.graph = graph
        self.export = export
        self.patterns = {}

    def reconcile_graph(self):
        return self.graph

    def get_pattern_hierarchy_graph(self):
        return self.graph

    def export_graph(self, format_name):
        if isinstance(self.export, Exception):
            raise self.export
        return self.export


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


# graph_viz ---------------------------------------------------------------

def test_graph_statistics_engine_value_error_still_degrades():
    class ValueErrorEngine:
        def reconcile_graph(self):
            raise ValueError("no graph")

    assert GraphVisualizer(ValueErrorEngine()).generate_graph_statistics() == {
        "error": "no graph"
    }


def test_graph_statistics_unexpected_error_propagates():
    with pytest.raises(RuntimeError, match="engine unavailable"):
        GraphVisualizer(BrokenEngine()).generate_graph_statistics()


def test_graph_export_refused_serialization_is_skipped(tmp_path):
    engine = GraphEngine(nx.DiGraph(), export="")
    assert GraphVisualizer(engine).export_graph_formats(str(tmp_path / "g")) == {}


def test_graph_export_unexpected_error_propagates(tmp_path):
    engine = GraphEngine(nx.DiGraph(), export=RuntimeError("exporter crashed"))
    with pytest.raises(RuntimeError, match="exporter crashed"):
        GraphVisualizer(engine).export_graph_formats(str(tmp_path / "g"))


# network_viz -------------------------------------------------------------

def test_network_analysis_graph_errors_still_degrade_to_error_result(caplog):
    # A multigraph: eigenvector centrality degrades to {} (NetworkXNotImplemented,
    # logged as a warning); clustering then fails the same way and the whole
    # analysis degrades to an error result, as before the narrowing.
    graph = nx.MultiGraph([("a", "b"), ("a", "b"), ("b", "c")])
    with caplog.at_level(logging.WARNING, logger="atlas.visualization.network_viz"):
        analysis = NetworkVisualizer(GraphEngine(graph)).analyze_network_structure()
    assert analysis == {"error": "not implemented for multigraph type"}
    assert "Eigenvector centrality calculation failed" in caplog.text


def test_network_analysis_unexpected_error_propagates():
    with pytest.raises(RuntimeError, match="engine unavailable"):
        NetworkVisualizer(BrokenEngine()).analyze_network_structure()


# pattern_viz -------------------------------------------------------------

def test_pattern_hierarchy_falls_back_when_graphviz_unavailable(monkeypatch):
    def missing_graphviz(*args, **kwargs):
        raise ImportError("requires pygraphviz")

    monkeypatch.setattr(nx.nx_agraph, "graphviz_layout", missing_graphviz)
    graph = nx.DiGraph([("p1", "p2")])
    fig = PatternVisualizer(GraphEngine(graph)).visualize_pattern_hierarchy(
        layout="hierarchical", show_qkit_size=False
    )
    assert fig is not None


def test_pattern_hierarchy_unexpected_layout_error_propagates(monkeypatch):
    def broken_layout(*args, **kwargs):
        raise RuntimeError("layout backend crashed")

    monkeypatch.setattr(nx.nx_agraph, "graphviz_layout", broken_layout)
    graph = nx.DiGraph([("p1", "p2")])
    with pytest.raises(RuntimeError, match="layout backend crashed"):
        PatternVisualizer(GraphEngine(graph)).visualize_pattern_hierarchy(
            layout="hierarchical", show_qkit_size=False
        )


# metrics_viz (log-and-reraise handlers) ---------------------------------

def test_metrics_unexpected_error_is_not_logged_as_plot_failure(caplog):
    with caplog.at_level(logging.ERROR, logger="atlas.visualization.metrics_viz"):
        with pytest.raises(RuntimeError, match="engine unavailable"):
            MetricsVisualizer(BrokenEngine()).visualize_system_overview()
    assert "Failed to create system overview" not in caplog.text


def test_metrics_expected_error_is_logged_and_reraised(caplog):
    class KeyErrorEngine:
        def get_statistics(self):
            raise KeyError("entities")

        def __getattr__(self, name):
            raise KeyError(name)

    with caplog.at_level(logging.ERROR, logger="atlas.visualization.metrics_viz"):
        with pytest.raises(KeyError):
            MetricsVisualizer(KeyErrorEngine()).visualize_system_overview()
    assert "Failed to create system overview" in caplog.text
