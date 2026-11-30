# Invar

Invar captures workspace inputs, runs verification, and publishes the evidence to the matching Architecture Explorer snapshot. Agents and the CLI use the same local daemon. Swift applications can connect through the client SDK.

## Install and open a workspace

Use macOS 27 or later on Apple Silicon, Swift 6.4.1, and [Mint](https://github.com/yonaskolb/Mint). Add Mint's bin directory, normally `~/.mint/bin`, to your `PATH`.

```sh
mint install 1amageek/Invar@0.1.9 invar
invar
```

Run `invar` from a Git checkout or worktree to start the verification daemon and bundled Architecture Explorer. Use `--workspace PATH` to select a workspace and `--no-open` to print its browser URL. Use `invar status` to check the services and `invar stop` to stop them.

When upgrading an active workspace, close Explorer and stop both services using the installed binaries before replacing them.

```sh
old_invar=$(realpath "$(command -v invar)")
"$old_invar" stop
old_host="$(dirname "$old_invar")/Invar_invar.bundle/Contents/Resources/architecture-host"
"$old_host" stop --workspace "$PWD"
```

Launch the new `invar` from the same workspace to resume with its existing evidence. If the verification configuration still includes a legacy `approved` field, remove the field and capture a fresh plan.

## Connect an agent

Register the Invar stdio MCP server with your agent. Use the path from `command -v invar`. To build from a checkout, run `swift build --product invar` and use the absolute path to `.build/debug/invar`.

```sh
codex mcp add invar -- /absolute/path/to/invar mcp
claude mcp add --scope user --transport stdio invar -- /absolute/path/to/invar mcp
```

Open the target repository as the agent's working directory. Keep the registered executable path stable across upgrades.

### Enable `/invar` in Codex

Install the [Codex entry-point skill](Integrations/Codex/invar/SKILL.md) locally so Codex can list it in the slash menu. This is the only Invar skill you install in Codex. When you select it, Codex reads the development workflow from Invar MCP.

Run these commands from the root of the Invar checkout.

```sh
skill_dir="${CODEX_HOME:-$HOME/.codex}/skills/invar"
mkdir -p "$skill_dir/agents"
cp Integrations/Codex/invar/SKILL.md "$skill_dir/SKILL.md"
cp Integrations/Codex/invar/agents/openai.yaml "$skill_dir/agents/openai.yaml"
```

In the Codex composer, type `/invar` and select the `invar` skill. You can also select it by typing `$invar`. Send the selection on its own, or include your development request in the same message. When you send the selection on its own, Codex waits for your request before selecting a workspace. Invar applies to development in that chat after you select the skill.

### Skills supplied by Invar MCP

The MCP server provides these skills on request. The Codex entry-point skill loads `verify-project` for the development workflow and refers to `use-invar` for setup.

| Skill | Use it to |
|---|---|
| [`use-invar`](Sources/InvarSkills/skills/use-invar/SKILL.md) | Check workspace readiness and prepare the tools the project needs. |
| [`verify-project`](Sources/InvarSkills/skills/verify-project/SKILL.md) | Review the full requirements inventory, run the gates, and publish the report. |
| [`verify-spec`](Sources/InvarSkills/skills/verify-spec/SKILL.md) | Check independent TLA+ models and Lean proofs against the requirements. |
| [`formal-verification`](Sources/InvarSkills/skills/formal-verification/SKILL.md) | Check named properties on models generated from production code. |
| [`generate-architecture`](Sources/InvarSkills/skills/generate-architecture/SKILL.md) and [`generate-sequences`](Sources/InvarSkills/skills/generate-sequences/SKILL.md) | Prepare the architecture Map and use-case sequences for Explorer. |

The MCP catalog also includes [requirements engineering](Sources/InvarSkills/skills/requirements-engineering/SKILL.md), [scope analysis](Sources/InvarSkills/skills/scope-analysis/SKILL.md), [scope management](Sources/InvarSkills/skills/scope-management/SKILL.md), and [code review](Sources/InvarSkills/skills/code-review/SKILL.md). [MCP Skills extension](https://modelcontextprotocol.io/extensions/skills/overview)

## Run verification

Use `invar setup` to prepare tool paths. Select applicable tools with `--tools` using `formal`, `deslop`, `stitch`, or `formal-cli`. Add `--stitch-language` for a reviewed STITCH++ harness. STITCH++ image preparation requires a running local Docker engine. [Component checks](Sources/InvarSkills/skills/verify-project/references/component-stitch.md)

![The verification workflow from requirements review to Explorer publication.](Documentation/Diagrams/verification-workflow.svg)

Review each gate before proceeding. Run Specification Verification on requirements-derived models, then check generated production models during Implementation Model Verification. Source-to-Model Validation checks whether a generated model preserves the relevant source behavior. The current generated-model workflow reports that step as `UNVALIDATED`. [Evidence contract](Sources/InvarSkills/skills/verify-project/references/project-verification.md)

Choose **Verify project** from a system or container in Explorer. The action reads `Verification/Project/invar.json` relative to the selected declaration directory. On a source node, choose **Verify model**. Existing-code audits can retain downstream observations while an earlier gate remains incomplete. [Project action contract](Sources/InvarSkills/SPEC.md#project-verification-action)

Open the original report from the verified subject in Explorer and check its verdict. A completed execution can publish `incomplete` with the earliest unmet gate, even while a decision awaits the user and no checker has run. Whole-project success requires all assessments, coverage of declared production inputs, and current reviews at all five gates. [Explorer completion and recovery](Sources/InvarSkills/skills/verify-project/references/explorer-completion.md)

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
