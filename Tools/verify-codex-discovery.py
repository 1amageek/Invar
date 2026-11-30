#!/usr/bin/env python3
"""Check that Codex lists Invar for explicit selection in a new workspace."""

import asyncio
import json
import os
from pathlib import Path
import shutil
import tempfile

SKILL = Path(__file__).resolve().parents[1] / "Integrations/Codex/invar"


async def list_skills(workspace, environment):
    process = await asyncio.create_subprocess_exec(
        "codex", "app-server", "--listen", "stdio://",
        cwd=workspace, env=environment,
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE,
        limit=1024 * 1024,
    )

    async def send(message):
        process.stdin.write((json.dumps(message) + "\n").encode())
        await process.stdin.drain()

    async def request(request_id, method, params):
        await send(dict(id=request_id, method=method, params=params))
        while line := await process.stdout.readline():
            response = json.loads(line)
            if response.get("id") == request_id:
                assert "result" in response, response
                return response["result"]
        raise RuntimeError(f"Codex app-server closed during {method}")

    try:
        await request(1, "initialize", {
            "clientInfo": {"name": "invar-skill-check", "version": "1"},
        })
        await send({"method": "initialized"})
        result = await request(2, "skills/list", {
            "cwds": [str(workspace)], "forceReload": True,
        })
        return [skill for entry in result["data"] for skill in entry["skills"]]
    finally:
        if process.returncode is None:
            process.kill()
        await process.wait()


async def prompt_input(workspace, environment):
    process = await asyncio.create_subprocess_exec(
        "codex", "debug", "prompt-input",
        cwd=workspace, env=environment, stdout=asyncio.subprocess.PIPE,
    )
    try:
        output, _ = await process.communicate()
        assert process.returncode == 0
        return json.dumps(json.loads(output))
    finally:
        if process.returncode is None:
            process.kill()
        await process.wait()


async def verify():
    with tempfile.TemporaryDirectory(prefix="invar-codex-discovery-") as directory:
        root = Path(directory).resolve()
        workspace = root / "project"
        workspace.mkdir()
        profile = root / "codex"
        profile.mkdir()
        environment = os.environ | {"CODEX_HOME": str(profile)}
        installed = profile / "skills/invar"

        initial = await list_skills(workspace, environment)
        assert all(skill["name"] != "invar" for skill in initial)

        shutil.copytree(SKILL, installed)
        discovered, = [
            skill for skill in await list_skills(workspace, environment)
            if skill["name"] == "invar"
        ]
        skill_path = str(installed / "SKILL.md")
        assert discovered["enabled"] and discovered["path"] == skill_path, discovered
        context = await prompt_input(workspace, environment)
        assert skill_path not in context, "Codex advertised the skill implicitly."

        (installed / "agents/openai.yaml").unlink()
        context = await prompt_input(workspace, environment)
        assert skill_path in context, "The test could not detect implicit skill loading."
        assert not list(workspace.iterdir()), "Discovery wrote to the empty project."

    print("Codex lists Invar in an empty workspace and honors explicit-only invocation.")


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(verify(), timeout=35))
