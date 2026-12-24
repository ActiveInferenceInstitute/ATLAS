"""Regression contracts for records, relationship occurrences and exports."""

import copy
import io
import json
from datetime import date, datetime
from concurrent.futures import ThreadPoolExecutor
from threading import Event

import networkx as nx
import pytest

from atlas.core.engine import ATLASEngine


@pytest.mark.parametrize('kind', ['entity', 'pattern', 'query'])
def test_replacement_discards_old_attributes_without_losing_edges(kind):
    atlas = ATLASEngine()
    add = getattr(atlas, f'add_{kind}')
    assert add('record', {'obsolete': True, 'name': 'old'})
    assert atlas.add_entity('peer', {})
    assert atlas.add_relationship('record', 'peer', 'related')
    assert add('record', {'name': 'new'})
    assert atlas.graph.nodes['record'] == {'name': 'new', 'node_type': kind}
    assert atlas.get_relationships('record') == [('peer', 'related')]


@pytest.mark.parametrize('first', ['parent', 'child'])
def test_hierarchy_insertion_order_and_unresolved_declarations(first):
    atlas = ATLASEngine()
    records = {'parent': {}, 'child': {'parents': ['parent', 'absent']}}
    second = 'child' if first == 'parent' else 'parent'
    assert atlas.add_pattern(first, records[first])
    assert set(atlas.graph) == {first}
    assert atlas.add_pattern(second, records[second])
    assert set(atlas.get_pattern_hierarchy_graph().edges) == {
        ('parent', 'child'),
    }
    assert 'absent' not in atlas.graph
    assert records['child']['parents'] == ['parent', 'absent']
    assert atlas.add_pattern('absent', {})
    assert set(atlas.get_pattern_hierarchy_graph().edges) == {
        ('parent', 'child'), ('absent', 'child'),
    }


def test_hierarchy_replacement_preserves_peer_and_explicit_ownership():
    atlas = ATLASEngine()
    atlas.add_pattern('parent', {'children': ['child']})
    atlas.add_pattern('child', {'parents': ['parent']})
    atlas.add_pattern('parent', {})
    assert atlas.graph.has_edge('parent', 'child')
    atlas.add_relationship('parent', 'child', 'parent_of')
    atlas.add_relationship('parent', 'child', 'annotates')
    atlas.add_pattern('child', {})
    edge = atlas.graph.edges['parent', 'child']
    assert edge['relationship_type'] == 'annotates'
    assert set(atlas.get_pattern_hierarchy_graph().edges) == {
        ('parent', 'child'),
    }
    assert atlas.patterns['parent'] == {}
    assert atlas.patterns['child'] == {}


def test_mutable_declarations_reconcile_without_mirroring_or_placeholders():
    atlas = ATLASEngine()
    atlas.add_pattern('parent', {})
    atlas.add_pattern('child', {'parents': ['parent']})
    atlas.patterns['child']['parents'].clear()
    atlas.get_metrics()
    assert not atlas.graph.has_edge('parent', 'child')
    atlas.patterns['parent']['children'] = ['child', 'missing']
    hierarchy = atlas.get_pattern_hierarchy_graph()
    assert set(hierarchy.edges) == {('parent', 'child')}
    hierarchy.remove_edge('parent', 'child')
    assert atlas.graph.has_edge('parent', 'child')
    assert atlas.patterns['child']['parents'] == []
    assert 'missing' not in atlas.graph


def test_relationship_occurrences_keep_repeats_and_legacy_edge_indexing():
    atlas = ATLASEngine()
    atlas.add_entity('a', {})
    atlas.add_entity('b', {})
    for kind in ('first', 'second', 'second'):
        assert atlas.add_relationship('a', 'b', kind)
    assert type(atlas.graph) is nx.DiGraph
    assert atlas.graph.edges['a', 'b']['relationship_type'] == 'second'
    expected = [('b', 'first'), ('b', 'second'), ('b', 'second')]
    assert atlas.get_relationships('a') == expected
    data = json.loads(atlas.export_graph('json'))
    edges = data.get('edges', data.get('links'))
    assert [r['relationship_type'] for r in edges[0]['relationships']] == [
        'first', 'second', 'second',
    ]
    for format_name, reader in [
        ('graphml', nx.read_graphml), ('gexf', nx.read_gexf),
    ]:
        restored = reader(io.BytesIO(atlas.export_graph(format_name).encode()))
        records = json.loads(restored.edges['a', 'b']['relationships'])
        assert [r['relationship_type'] for r in records] == [
            'first', 'second', 'second',
        ]


def test_owned_relationship_refresh_does_not_remove_identical_manual_calls():
    atlas = ATLASEngine()
    for name in ('a', 'b', 'c'):
        atlas.add_entity(name, {})
    atlas.add_relationship('a', 'b', 'references')
    assert atlas.replace_owned_relationships(
        'source', [('a', 'b', 'references')],
    )
    assert atlas.get_relationships('a').count(('b', 'references')) == 2
    assert not atlas.replace_owned_relationships(
        'source', [('a', 'missing', 'references')],
    )
    assert atlas.get_relationships('a').count(('b', 'references')) == 2
    assert atlas.replace_owned_relationships(
        'source', [('a', 'c', 'references')],
    )
    assert atlas.get_relationships('a') == [
        ('b', 'references'), ('c', 'references'),
    ]
    assert atlas.replace_owned_relationships('source', [])
    assert atlas.get_relationships('a') == [('b', 'references')]
    assert not atlas.graph.has_edge('a', 'c')


def test_preview_owned_replacement_matches_reconciled_relationships_and_hierarchy():
    atlas = ATLASEngine()
    for name in ('parent', 'old', 'new', 'declared', 'peer', 'manual', 'kept'):
        assert atlas.add_pattern(name, {'qkit': ['needle']})
    assert atlas.add_entity('document', {'title': 'needle'})

    old = ('parent', 'old', 'parent_of')
    declared = ('parent', 'declared', 'parent_of')
    peer = ('parent', 'peer', 'parent_of')
    manual = ('parent', 'manual', 'parent_of')
    kept = ('parent', 'kept', 'references')
    assert atlas.replace_owned_relationships(
        'owner', [old, declared, peer, manual, kept, kept],
    )
    assert atlas.replace_owned_relationships('peer', [peer])
    assert atlas.add_relationship(*manual)
    assert atlas.add_relationship('parent', 'new', 'annotates')
    # An unreconciled authored declaration must inform the preview without
    # being published to the live graph by the preview.
    atlas.patterns['declared']['parents'] = ['parent']

    proposed = [
        kept, ('parent', 'old', 'references'), ('parent', 'new', 'parent_of'),
        ('parent', 'document', 'parent_of'),
    ]
    query_before = copy.deepcopy(atlas.query('needle'))
    graph_before = copy.deepcopy(atlas.graph)
    metrics_before = atlas.metrics.copy()
    summary = atlas.preview_owned_relationship_replacement('owner', proposed)
    assert summary is not None
    assert summary.removed == (old, declared, peer, manual, kept)
    assert summary.retained == (kept,)
    assert summary.introduced == tuple(proposed[1:])
    assert summary.hierarchy_removed == (('parent', 'old'),)
    assert summary.hierarchy_introduced == (('parent', 'new'),)
    assert not summary.query_results_changed
    assert nx.utils.graphs_equal(atlas.graph, graph_before)
    assert atlas.metrics == metrics_before

    hierarchy_before = set(atlas.get_pattern_hierarchy_graph().edges)
    assert atlas.replace_owned_relationships('owner', proposed)
    hierarchy_after = set(atlas.get_pattern_hierarchy_graph().edges)
    assert hierarchy_before - hierarchy_after == set(summary.hierarchy_removed)
    assert hierarchy_after - hierarchy_before == set(summary.hierarchy_introduced)
    assert hierarchy_after == {
        ('parent', 'declared'), ('parent', 'peer'), ('parent', 'manual'),
        ('parent', 'new'),
    }
    for target, occurrence in (
        ('declared', {'origin': 'declaration', 'relationship_type': 'parent_of'}),
        ('peer', {'origin': 'owned', 'owner': 'peer', 'relationship_type': 'parent_of'}),
        ('manual', {'origin': 'explicit', 'relationship_type': 'parent_of'}),
    ):
        assert atlas.graph.edges['parent', target]['relationships'] == [occurrence]
    assert ('old', 'parent_of') not in atlas.get_relationships('parent')
    assert ('old', 'references') in atlas.get_relationships('parent')
    assert atlas.query('needle') == query_before

    repeat = atlas.preview_owned_relationship_replacement('owner', proposed)
    assert repeat is not None
    assert repeat.retained == tuple(proposed)
    assert not (repeat.removed or repeat.introduced)
    assert not (repeat.hierarchy_removed or repeat.hierarchy_introduced)
    reconciled = copy.deepcopy(atlas.graph)
    assert atlas.replace_owned_relationships('owner', proposed)
    assert nx.utils.graphs_equal(atlas.graph, reconciled)


@pytest.mark.parametrize(('record', 'key', 'endpoint'), [
    ('child', 'parents', 'parent'),
    ('parent', 'children', 'child'),
])
def test_preview_preserves_pending_hierarchy_iterator(record, key, endpoint):
    atlas = ATLASEngine()
    assert atlas.add_pattern('parent', {})
    assert atlas.add_pattern('child', {})
    atlas.patterns[record][key] = iter([endpoint])

    proposed = [('parent', 'child', 'references')]
    summary = atlas.preview_owned_relationship_replacement('owner', proposed)
    assert summary is not None
    assert summary.introduced == tuple(proposed)
    assert not (summary.hierarchy_removed or summary.hierarchy_introduced)
    assert not atlas.graph.has_edge('parent', 'child')

    with pytest.raises(TypeError, match='one-shot declarations'):
        atlas.preview_owned_relationship_replacement(
            'owner', [('parent', 'child', 'parent_of')],
        )

    assert atlas.replace_owned_relationships('owner', proposed)
    assert atlas.graph.edges['parent', 'child']['relationships'] == [
        {'origin': 'declaration', 'relationship_type': 'parent_of'},
        {'origin': 'owned', 'owner': 'owner', 'relationship_type': 'references'},
    ]


@pytest.mark.parametrize('invalid', [
    ('missing', 'old', 'parent_of'), ('parent', 'missing', 'parent_of'),
])
def test_owned_replacement_missing_endpoint_leaves_graph_and_next_query_unchanged(invalid):
    atlas = ATLASEngine()
    for name in ('parent', 'old', 'new'):
        assert atlas.add_pattern(name, {'qkit': ['needle']})
    assert atlas.replace_owned_relationships(
        'owner', [('parent', 'old', 'parent_of')],
    )

    query_before = copy.deepcopy(atlas.query('needle'))
    graph_before = copy.deepcopy(atlas.graph)
    metrics_before = atlas.metrics.copy()
    proposed = [('parent', 'new', 'parent_of'), invalid]
    assert atlas.preview_owned_relationship_replacement('owner', proposed) is None
    assert not atlas.replace_owned_relationships('owner', proposed)
    assert nx.utils.graphs_equal(atlas.graph, graph_before)
    assert atlas.metrics == metrics_before
    assert atlas.query('needle') == query_before
    assert atlas.get_relationships('parent') == [('old', 'parent_of')]
    assert set(atlas.get_pattern_hierarchy_graph().edges) == {('parent', 'old')}


def test_preview_reports_when_an_owned_edge_shadows_unmanaged_hierarchy():
    atlas = ATLASEngine()
    assert atlas.add_pattern('parent', {})
    assert atlas.add_pattern('child', {})
    atlas.graph.add_edge('parent', 'child', relationship_type='parent_of')
    proposed = [('parent', 'child', 'references')]

    summary = atlas.preview_owned_relationship_replacement('owner', proposed)
    assert summary is not None
    assert summary.hierarchy_removed == (('parent', 'child'),)
    assert not summary.hierarchy_introduced
    assert set(atlas.get_pattern_hierarchy_graph().edges) == {('parent', 'child')}
    assert atlas.replace_owned_relationships('owner', proposed)
    assert not set(atlas.get_pattern_hierarchy_graph().edges)


@pytest.mark.parametrize('formats', [
    ('graphml', 'json', 'gexf'), ('json', 'gexf', 'graphml'),
])
def test_export_is_detached_and_preserves_json_nulls(formats):
    atlas = ATLASEngine()
    record = {
        'missing': None, 'nested': {'values': [1, None, {'ok': True}]},
        'set': {'b', 'a'}, 'date': date(2024, 1, 2),
        'time': datetime(2024, 1, 2, 3, 4, 5),
    }
    atlas.add_entity('a', record)
    atlas.add_entity('b', {})
    atlas.add_relationship('a', 'b', 'related')
    nodes_before = copy.deepcopy(dict(atlas.graph.nodes(data=True)))
    edges_before = copy.deepcopy(list(atlas.graph.edges(data=True)))
    for format_name in formats:
        content = atlas.export_graph(format_name)
        assert content
        if format_name == 'json':
            node = next(
                n for n in json.loads(content)['nodes'] if n['id'] == 'a'
            )
            assert node['missing'] is None
            assert node['nested'] == record['nested']
            assert node['set'] == ['a', 'b']
            assert node['date'] == '2024-01-02'
        else:
            reader = (
                nx.read_graphml if format_name == 'graphml' else nx.read_gexf
            )
            node = reader(io.BytesIO(content.encode())).nodes['a']
            assert 'missing' not in node
            assert json.loads(node['nested']) == record['nested']
        assert dict(atlas.graph.nodes(data=True)) == nodes_before
        assert list(atlas.graph.edges(data=True)) == edges_before
        assert atlas.entities['a'] is record


def test_failed_xml_writer_does_not_sanitize_live_data(monkeypatch):
    atlas = ATLASEngine()
    record = {'nested': [None, {'value': 1}], 'missing': None}
    atlas.add_entity('a', record)

    def fail(graph):
        raise ValueError('writer refused')

    monkeypatch.setattr(nx, 'generate_graphml', fail)
    assert atlas.export_graph('graphml') == ''
    assert atlas.graph.nodes['a']['nested'] is record['nested']
    assert atlas.graph.nodes['a']['missing'] is None
    restored = json.loads(atlas.export_graph('json'))['nodes'][0]
    assert restored['nested'] == record['nested']


def test_xml_keeps_networkx_default_metadata_structured():
    atlas = ATLASEngine()
    atlas.add_entity('a', {'tier': 'custom'})
    atlas.graph.graph['node_default'] = {'tier': 'standard', 'absent': None}
    exported = atlas.export_graph('graphml')
    restored = nx.read_graphml(io.BytesIO(exported.encode()))
    assert restored.nodes['a']['tier'] == 'custom'
    assert restored.graph['node_default']['tier'] == 'standard'
    assert atlas.graph.graph['node_default'] == {
        'tier': 'standard', 'absent': None,
    }


def test_reconciliation_serializes_concurrent_record_publication(monkeypatch):
    atlas = ATLASEngine()
    atlas.entities['seed'] = {}
    reconciling = Event()
    release = Event()
    contender_started = Event()
    contender_mutating = Event()
    replace_node = atlas._replace_node

    def observed_replace(node_id, node_type, data):
        if node_id == 'seed':
            reconciling.set()
            assert release.wait(5)
        elif node_id == 'contender':
            contender_mutating.set()
        replace_node(node_id, node_type, data)

    def add_contender():
        contender_started.set()
        return atlas.add_entity('contender', {})

    monkeypatch.setattr(atlas, '_replace_node', observed_replace)
    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(atlas.reconcile_graph)
        try:
            assert reconciling.wait(5)
            second = pool.submit(add_contender)
            assert contender_started.wait(5)
            assert not contender_mutating.wait(0.05)
        finally:
            release.set()
        assert first.result(timeout=5) is atlas.graph
        assert second.result(timeout=5)
    assert set(atlas.entities) == {'seed', 'contender'}
    assert atlas.metrics['entities_created'] == 1
