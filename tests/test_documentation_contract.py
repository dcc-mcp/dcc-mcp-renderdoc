from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE_FLOOR = "0.22.2"
CORE_FLOOR_PR_URL = "https://github.com/dcc-mcp/dcc-mcp-renderdoc/pull/50"


def test_readme_uses_official_cli_as_primary_install_path() -> None:
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    cli_section = readme.split("## Install and enable", 1)[1].split(
        "### Adapter-owned installation", 1
    )[0]
    assert "https://github.com/dcc-mcp/dcc-mcp-cli" not in cli_section
    assert "raw.githubusercontent.com/dcc-mcp/dcc-mcp-cli/main/scripts/install-cli" in (
        cli_section
    )
    assert "dccmcp install --dcc-type renderdoc --json" in cli_section
    assert "dcc-types" in cli_section
    assert "dccmcp doctor" in cli_section
    assert "pip install dcc-mcp-renderdoc" not in cli_section

    legacy_section = readme.split("### Adapter-owned installation", 1)[1]
    assert "python -m pip install dcc-mcp-renderdoc" in legacy_section
    assert "Install SOP" in legacy_section


def test_readme_and_install_runbook_share_the_core_floor() -> None:
    pyproject = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    requirement = re.search(r"dcc-mcp-core>=([^,<]+),<1\.0\.0", pyproject)
    assert requirement is not None
    floor = tuple(int(part) for part in requirement.group(1).split("."))
    expected = tuple(int(part) for part in CORE_FLOOR.split("."))
    if floor < expected:
        assert CORE_FLOOR_PR_URL in readme_with_core_floor_handoff()

    for name in ("README.md", "install.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert CORE_FLOOR in text, name


def readme_with_core_floor_handoff() -> str:
    return (ROOT / "README.md").read_text(encoding="utf-8")


def test_markdown_contract_holds_for_public_docs() -> None:
    for name in ("README.md", "install.md"):
        text = (ROOT / name).read_text(encoding="utf-8")
        assert text.endswith("\n"), name
        assert "\t" not in text, name
        assert text.count("```") % 2 == 0, name
        assert not re.search(r"(?m)^#{1,6}\s+.*[\U0001f300-\U0001faff]", text), name

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for target in re.findall(r"\[[^]]+\]\(([^)]+)\)", readme):
        if not target.startswith(("http://", "https://", "#", "mailto:")):
            assert (ROOT / target.split("#", 1)[0]).exists(), target
