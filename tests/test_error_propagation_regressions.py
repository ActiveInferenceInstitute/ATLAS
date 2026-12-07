"""Invalid input still reports False; a programming error is not hidden.

The mutators in ``atlas.entities`` and ``atlas.patterns`` catch only the
exception classes invalid input raises (TypeError, ValueError, regex errors)
and let anything else propagate.
"""

import pytest

from atlas.entities.attribute import Attribute
from atlas.entities.entity import Entity
from atlas.patterns.pattern import Pattern
from atlas.patterns.pattern_engine import PatternEngine


def test_entity_rejects_an_unhashable_key_with_false():
    entity = Entity(entity_id="e")
    assert entity.add_attribute(["not", "hashable"], 1) is False
    assert entity.attributes == {}


def test_entity_does_not_hide_broken_metadata():
    entity = Entity(entity_id="e")
    entity.metadata = None
    with pytest.raises(AttributeError):
        entity.add_attribute("key", 1)


def test_attribute_validation_failures_report_false():
    attribute = Attribute(attribute_id="a", value=1)
    attribute.add_validation_rule("range", {"min": "not-a-number"})
    assert attribute.set_value(5) is False
    assert attribute.value == 1

    attribute = Attribute(attribute_id="b", value="x")
    attribute.add_validation_rule("pattern", {"regex": "("})
    assert attribute.set_value("y") is False
    assert attribute.value == "x"


def test_attribute_does_not_hide_a_failing_type_inference():
    class BrokenInference(Attribute):
        def _infer_data_type(self, value):
            raise RuntimeError("inference bug")

    attribute = BrokenInference(attribute_id="a", value=1, data_type="int")
    with pytest.raises(RuntimeError, match="inference bug"):
        attribute.set_value(2)


def test_pattern_rejects_an_unhashable_instance_with_false():
    pattern = Pattern(pattern_id="p")
    assert pattern.remove_instance(["not", "hashable"]) is False


def test_pattern_does_not_hide_broken_metadata():
    pattern = Pattern(pattern_id="p")
    pattern.metadata = None
    with pytest.raises(AttributeError):
        pattern.add_parent("q")


def test_engine_does_not_hide_a_non_pattern_argument():
    engine = PatternEngine()
    with pytest.raises(AttributeError):
        engine.add_pattern(object())
    assert engine.patterns == {}
