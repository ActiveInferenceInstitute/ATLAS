"""Obsidian integration: expected I/O and parse errors still degrade per file
or per record, while unexpected errors propagate instead of being recorded."""

import os
from pathlib import Path


import pytest

pytest.importorskip("yaml", reason="needs the obsidian extra")

from atlas.core.engine import ATLASEngine
from atlas.integrations.obsidian import ObsidianIntegration, ObsidianParser


def _write(root, files):
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')


class _ExplodingParser(ObsidianParser):
    def parse_note(self, file_path):
        raise RuntimeError("parser bug")


class _ExplodingEngine(ATLASEngine):
    def add_entity(self, *args, **kwargs):
        raise RuntimeError("engine bug")


class _ExplodingExport(ObsidianIntegration):
    def _export_entity_as_note(self, *args, **kwargs):
        raise RuntimeError("export bug")


def test_undecodable_note_and_template_are_recorded(tmp_path):
    _write(tmp_path, {'Good.md': 'Readable.'})
    (tmp_path / 'Bad.md').write_bytes(b'\xff')
    (tmp_path / 'Templates').mkdir()
    (tmp_path / 'Templates' / 'Broken.md').write_bytes(b'\xff')
    vault = ObsidianParser().parse_vault(tmp_path)
    assert set(vault.notes) == {'Good'}
    assert set(vault.errors) == {'Bad.md', 'Templates/Broken.md'}


def test_unexpected_parse_error_propagates(tmp_path):
    _write(tmp_path, {'Good.md': 'Readable.'})
    with pytest.raises(RuntimeError, match="parser bug"):
        _ExplodingParser().parse_vault(tmp_path)


def test_unexpected_engine_error_propagates_from_import(tmp_path):
    _write(tmp_path, {'Note.md': 'Content.'})
    integration = ObsidianIntegration(_ExplodingEngine())
    with pytest.raises(RuntimeError, match="engine bug"):
        integration.import_vault(tmp_path, create_patterns_from_tags=False)


@pytest.mark.skipif(os.geteuid() == 0, reason="root ignores directory permissions")
def test_export_write_failure_is_recorded(tmp_path):
    _write(tmp_path / 'vault', {'Note.md': 'Content.'})
    integration = ObsidianIntegration()
    integration.import_vault(tmp_path / 'vault')
    entities = tmp_path / 'out' / 'V' / 'Entities'
    entities.mkdir(parents=True)
    entities.chmod(0o500)  # writing the note fails with PermissionError
    try:
        stats = integration.export_to_vault(tmp_path / 'out', 'V')
    finally:
        entities.chmod(0o700)
    assert stats['entities_exported'] == 0
    assert any('Permission denied' in error for error in stats['errors'])


def test_unexpected_export_error_propagates(tmp_path):
    _write(tmp_path / 'vault', {'Note.md': 'Content.'})
    importer = ObsidianIntegration()
    importer.import_vault(tmp_path / 'vault')
    with pytest.raises(RuntimeError, match="export bug"):
        _ExplodingExport(importer.atlas).export_to_vault(tmp_path / 'out', 'V')


def test_unserialisable_json_export_is_a_failure_result(tmp_path):
    integration = ObsidianIntegration()
    integration.atlas.entities['odd'] = {'value': object()}
    result = integration.export_data_as_json(tmp_path / 'atlas.json')
    assert result['success'] is False


def test_hidden_directory_components_are_excluded(tmp_path):
    _write(tmp_path, {
        'Visible.md': 'Visible.',
        '.obsidian/Workspace.md': 'Settings.',
        '.trash/Deleted.md': 'Deleted.',
        '.git/README.md': 'Git.',
        'Folder/.hidden/Note.md': 'Hidden.',
    })
    (tmp_path / '.obsidian').mkdir(exist_ok=True)
    hidden_attachment = tmp_path / '.obsidian' / 'image.png'
    hidden_attachment.write_bytes(b'png')
    visible_attachment = tmp_path / 'image.png'
    visible_attachment.write_bytes(b'png')

    vault = ObsidianParser().parse_vault(tmp_path)

    assert set(vault.notes) == {'Visible'}
    assert vault.note_ids == {'Visible'}
    assert vault.attachments == {visible_attachment}
    assert vault.errors == {}


@pytest.mark.parametrize(
    'vault_name',
    ['', '.', '..', '../escape', 'a/b', '..\\escape'],
)
def test_export_rejects_unsafe_vault_name(tmp_path, vault_name):
    integration = ObsidianIntegration()
    output = tmp_path / 'out'
    with pytest.raises(ValueError, match='vault_name'):
        integration.export_to_vault(output, vault_name)
    assert not output.exists()


def test_export_rejects_absolute_vault_name(tmp_path):
    integration = ObsidianIntegration()
    output = tmp_path / 'out'
    escape = tmp_path / 'escape'

    with pytest.raises(ValueError, match='vault_name'):
        integration.export_to_vault(output, str(escape))

    assert not output.exists()
    assert not escape.exists()


@pytest.mark.parametrize('sync_mode', ['export', 'bidirectional'])
def test_sync_exports_to_current_directory_via_parent_alias(
    tmp_path, monkeypatch, sync_mode
):
    subdir = tmp_path / 'subdir'
    subdir.mkdir()
    _write(tmp_path, {'Note.md': 'Content.'})
    monkeypatch.chdir(tmp_path)
    integration = ObsidianIntegration()

    stats = integration.sync_vault(Path('subdir/..'), sync_mode=sync_mode)

    assert stats['mode'] == sync_mode
    assert stats['export_stats']['errors'] == []
    assert (tmp_path / 'README.md').is_file()
    assert not (subdir / 'README.md').exists()
    if sync_mode == 'bidirectional':
        assert stats['import_stats']['entities_created'] == 1
        assert stats['export_stats']['entities_exported'] == 1
    else:
        assert stats['import_stats'] == {}


@pytest.mark.parametrize('sync_mode', ['export', 'bidirectional'])
@pytest.mark.parametrize('create_file', [False, True], ids=['missing', 'file'])
def test_sync_rejects_invalid_parent_alias(
    tmp_path, monkeypatch, sync_mode, create_file
):
    child = tmp_path / 'child'
    if create_file:
        child.write_text('Not a directory.', encoding='utf-8')
    monkeypatch.chdir(tmp_path)

    with pytest.raises(ValueError, match='Invalid vault path'):
        ObsidianIntegration().sync_vault(Path('child/..'), sync_mode=sync_mode)

    assert list(tmp_path.iterdir()) == ([child] if create_file else [])


def test_sync_export_still_rejects_escaping_named_symlink(tmp_path):
    outside = tmp_path / 'outside'
    outside.mkdir()
    parent = tmp_path / 'parent'
    parent.mkdir()
    vault = parent / 'vault'
    vault.symlink_to(outside, target_is_directory=True)

    with pytest.raises(ValueError, match='vault_name escapes'):
        ObsidianIntegration().sync_vault(vault, sync_mode='export')

    assert not (outside / 'README.md').exists()
