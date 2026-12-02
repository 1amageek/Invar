# Invar

Invar captures workspace inputs, runs verification, and publishes the evidence to the matching Architecture Explorer snapshot. Agents and the CLI use the same local daemon. Swift applications can connect through the client SDK.

## Install or update Invar

Use macOS 27 or later on Apple Silicon, Swift 6.4.1, and [Mint](https://github.com/yonaskolb/Mint). Add Mint's bin directory, normally `~/.mint/bin`, to your `PATH`.

Run the same commands to install Invar for the first time or update an existing Mint installation. The second command should print `invar 0.1.10`.

```sh
mint install 1amageek/Invar@0.1.10 invar
invar --version
```

## Open your project

From the root of the project you want to verify, start Invar and open Architecture Explorer.

```sh
invar --workspace .
```

Invar starts the workspace daemon and opens Explorer. Confirm that Explorer shows the intended workspace path. Pass the project path explicitly when running from another directory. Use `invar --workspace . --no-open` to print the local URL and open it yourself while the command is running. Check the Invar daemon with `invar status --workspace .`.

## Connect an agent

Register the Invar stdio MCP server in your agent. Run the command for your client. Use the Mint launcher path so future Mint updates use the same registration.

```sh
codex mcp add invar -- "$HOME/.mint/bin/invar" mcp
claude mcp add --scope user --transport stdio invar -- "$HOME/.mint/bin/invar" mcp
```

If you installed Invar elsewhere, use the absolute path returned by `command -v invar`. Open the project you want to verify as the agent's working directory. If the MCP server is connected to a different workspace, reconnect it to the project before running a check. [Workspace selection](Sources/InvarSkills/skills/use-invar/SKILL.md#confirm-the-target-workspace)

### Enable the Invar skill in Codex

Install the [Codex entry-point skill](Integrations/Codex/invar/SKILL.md) locally. When you select `invar`, Codex loads the workflow from Invar MCP.

Run these commands from the root of the Invar checkout at the installed version's tag. Run them again when you update the local entry-point skill.

```sh
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/invar"
mkdir -p "$skill_dir/agents"
cp Integrations/Codex/invar/SKILL.md "$skill_dir/SKILL.md"
cp Integrations/Codex/invar/agents/openai.yaml "$skill_dir/agents/openai.yaml"
```

Select `invar` in the desktop composer’s skill picker, or use `$invar` in the Codex CLI. Include the project and what you want to verify or build. If you select the skill by itself, Codex loads the workflow and waits for your request.

### How Invar uses specialist skills

The [invar workflow](Sources/InvarSkills/skills/invar/SKILL.md#use-skills-at-the-owning-stage) selects the skills needed for the current stage. It uses `use-invar` for workspace and tool preparation, `verify-spec` for independent TLC and Lean checks, and `formal-verification` for implementation-model and correspondence checks. The workflow lists all specialist skills and the results they provide.

When updating a project that pins bundled helpers, resolve their paths under `invar/scripts/` in the new installation’s skill directory. Update the `reportBuilder` path, affected `toolDigests` entries, and runner references. Prepare a new plan with the updated configuration. [Execution contract](Sources/InvarSkills/skills/invar/references/project-verification.md#execution-transport)

## Run verification

With the agent, start from the acceptance conditions in `SPEC.md`. For an existing product, trace each condition to the app or service path that exercises it. For a new project, define the requirements and verify the applicable specification before implementing production code. The agent prepares missing verification inputs and runs the applicable checks through Invar. [Project verification workflow](Sources/InvarSkills/skills/invar/SKILL.md)

If you prepare the tools yourself, run `invar setup --workspace . --tools formal` for the managed formal checkers. Add `deslop` for applicable Swift structure checks, or select `formal-cli` if your runner calls the standalone Formal executable. For a project with a reviewed STITCH++ check, select `stitch` and supply its language with `--stitch-language`. STITCH++ image preparation uses a running local Docker engine. Review the returned readiness and tool paths before planning a check. [Tool preparation](Sources/InvarSkills/skills/use-invar/SKILL.md#prepare-verification-tools)

![The verification workflow from requirements review to Explorer publication.](Documentation/Diagrams/verification-workflow.svg)

Review each gate before proceeding. Run Specification Verification on requirements-derived models, then check generated production models during Implementation Model Verification. Source-to-Model Validation checks whether a generated model preserves the relevant source behavior. The current generated-model workflow reports that step as `UNVALIDATED`. [Evidence contract](Sources/InvarSkills/skills/invar/references/project-verification.md)

### Run and check the report in Explorer

1. On the Map, select the system or container you want to verify and choose **Verify project**. The action reads `Verification/Project/invar.json` relative to that subject's declaration directory. The configuration's `project.subjectID` must match the selected entity. For a source-free specification, use the **Workspace** subject. For a check scoped to a source node, choose **Verify model**. [Project action contract](Sources/InvarSkills/SPEC.md#project-verification-action)
2. If an agent submits the run through MCP, have it pass the plan ID, snapshot ID, and entity ID to `invar_run`. Wait for the original operation's publication to become `committed`.
3. On the original snapshot, open the report from the subject's **Verification reports** or **Published evidence**. If the report is missing from the subject's list, find the matching Invar publication under **More actions**, then **Extensions**. Choose **Open in Canvas**, return to the subject, and reopen the report from its list. [Explorer completion and recovery](Sources/InvarSkills/skills/invar/references/explorer-completion.md)
4. Check the requirement results and the five gates. A completed run can publish an `incomplete` verdict. Follow the report's earliest unmet gate to see which evidence or review is still needed.

Select a Map object to inspect its **Owned elements** and **Outgoing dependencies**. Open an owned declaration to inspect the indexed source. During integration, the agent records those observations against the same workspace, snapshot and requirements. Missing entries and stale or incomplete traces leave integration open. [Architecture trace contract](Sources/InvarSkills/skills/invar/references/project-verification.md#architecture-trace-coverage)

## Generate the Map

Run `invar map` with the CLI on your `PATH`. Supply workspace-relative paths and repeat `--package` for each additional package. [Map generator design](Sources/InvarMap/DESIGN.md)

```sh
invar map --workspace . --system "Demo" --package . --out ARCHITECTURE.dsl
```

## Reference

- [Repository workflow and agent guidance](AGENTS.md)
- [Supported profile and limits](Documentation/SUPPORT.md)
- [Trust and execution boundaries](Documentation/TRUST.md)
- [Requirements and verification ownership](Documentation/Requirements/README.md)
- [Serialized schemas](Schemas/README.md)
- [System design](DESIGN.md)
- [Development history](PROGRESS.md)
