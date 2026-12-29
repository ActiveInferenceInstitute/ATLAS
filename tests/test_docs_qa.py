"""Regression coverage for documentation links and gate arm discovery."""

import importlib.util
from pathlib import Path
import shlex
import subprocess
import tomllib

import pytest


ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location(
    "docs_qa", ROOT / "scripts/docs_qa.py"
)
docs_qa = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(docs_qa)


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("#source-heading", []),
        ("#missing-heading", [
            "docs/source.md: broken anchor #missing-heading"
        ]),
        ("other.md#target-heading", []),
        ("../target.md#target-heading", []),
        ("other.md#missing-heading", [
            "docs/source.md: broken anchor 'other.md#missing-heading'"
        ]),
        ("other.md#source-heading", [
            "docs/source.md: broken anchor 'other.md#source-heading'"
        ]),
        ("missing.md#target-heading", [
            "docs/source.md: broken link 'missing.md#target-heading'"
        ]),
        ("other.md", []),
        ("https://example.org/other.md#missing-heading", []),
    ],
)
def test_heading_fragments(tmp_path, monkeypatch, target, expected):
    monkeypatch.setattr(docs_qa, "ROOT", tmp_path)
    docs = tmp_path / "docs"
    docs.mkdir()
    source = docs / "source.md"
    source.write_text(
        f"# Source Heading\n\n[link]({target})\n", encoding="utf-8"
    )
    (docs / "other.md").write_text("# Target Heading\n", encoding="utf-8")
    (tmp_path / "target.md").write_text("# Target Heading\n", encoding="utf-8")

    errors = []
    docs_qa.check_links([source], errors)

    assert errors == expected


def _gate_commands():
    result = subprocess.run(
        [str(ROOT / "gate"), "--list"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    return dict(line.split("\t", 1) for line in result.stdout.splitlines())


def test_gate_setup_covers_all_declared_extras():
    setup = shlex.split(_gate_commands()["setup"])
    assert setup[setup.index("-e") + 1] == ".[all]"
    with (ROOT / "pyproject.toml").open("rb") as stream:
        extras = tomllib.load(stream)["project"]["optional-dependencies"]
    assert "http" in extras
    assert set(extras["all"]) == {
        requirement
        for name, requirements in extras.items() if name != "all"
        for requirement in requirements
    }


def test_types_policy_matches_mypy_configuration():
    with (ROOT / "pyproject.toml").open("rb") as stream:
        settings = tomllib.load(stream)["tool"]["mypy"]
    backlog = (ROOT / "TO-DO.md").read_text(encoding="utf-8")
    policy = backlog.split("- Types —", 1)[1].split("\n- ", 1)[0]
    for option in (
        "check_untyped_defs", "disallow_untyped_defs", "disallow_incomplete_defs"
    ):
        assert settings[option] is True
        assert f"`{option}`" in policy
    assert not settings.get("strict", False)
    assert "--strict" not in shlex.split(_gate_commands()["types"])
    assert "`--strict` deferred" in policy


def test_gate_lists_every_supported_arm():
    arms = _gate_commands()

    assert set(arms) == {
        "setup", "lint", "types", "docs", "fast", "test", "gnn", "all", "measure"
    }
    assert arms["all"] == " && ".join(
        arms[arm] for arm in ("lint", "types", "docs", "test")
    )
    assert arms["measure"].endswith(" scripts/gate_metrics.py")
