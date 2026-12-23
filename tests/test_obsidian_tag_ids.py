"""Tag-to-pattern ids keep distinct tags distinct."""

from atlas.integrations.obsidian import ObsidianIntegration


def test_distinct_tags_keep_distinct_pattern_ids():
    tags = ("a-b", "a_b", "a/b", "a:b")
    ids = {ObsidianIntegration._tag_pattern_id(tag) for tag in tags}
    assert len(ids) == len(tags)
