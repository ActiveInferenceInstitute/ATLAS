"""Creation counters measure new registrations, not repeated updates."""

from atlas import ATLASEngine


def test_repeated_registration_does_not_inflate_creation_counters():
    engine = ATLASEngine()
    assert engine.add_entity("entity-1", {"kind": "first"})
    assert engine.add_entity("entity-1", {"kind": "updated"})
    assert engine.add_pattern("pattern-1", {"qkit": ["first"]})
    assert engine.add_pattern("pattern-1", {"qkit": ["updated"]})

    metrics = engine.get_metrics()
    assert metrics["entities_created"] == 1
    assert metrics["patterns_created"] == 1
