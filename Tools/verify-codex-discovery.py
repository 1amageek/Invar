#!/usr/bin/env python3
"""Check the Invar entry point in Codex's pre-tool startup context."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "Integrations/Codex/invar-development/SKILL.md"
INSTRUCTION = "Before project development, check the applicability of $invar-development and follow its entry point."


def prompt_input(workspace, profile):
    result = subprocess.run(
        ["codex", "debug", "prompt-input"],
        cwd=workspace,
        env=os.environ | {"CODEX_HOME": str(profile)},
        capture_output=True,
        text=True,
        check=True,
        timeout=20,
    )
    return json.loads(result.stdout)


with tempfile.TemporaryDirectory(prefix="invar-codex-discovery-") as directory:
    root = Path(directory).resolve()
    workspace = root / "project"
    workspace.mkdir()
    profile = root / "codex"
    profile.mkdir()
    installed_skill = profile / "skills/invar-development/SKILL.md"

    before = json.dumps(prompt_input(workspace, profile))
    assert str(installed_skill) not in before

    installed_skill.parent.mkdir(parents=True)
    shutil.copyfile(SKILL, installed_skill)
    (profile / "AGENTS.md").write_text(f"# AGENTS.md\n\n{INSTRUCTION}\n")

    after = json.dumps(prompt_input(workspace, profile))
    assert str(installed_skill) in after, "Codex did not expose the skill in the empty workspace."
    assert INSTRUCTION in after, "Codex did not load the explicit user-level invocation."
    assert not list(workspace.iterdir()), "Discovery should work before project files exist."

print("Codex startup exposes the Invar entry point and explicit invocation in an empty workspace.")
