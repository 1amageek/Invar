---
name: invar
description: Use Invar for development or project verification in the current chat. For a verification request, prepare missing project inputs and run the applicable checks.
---

# Develop and verify with Invar

1. Load `skill://invar/verify-project/SKILL.md` with Invar MCP `resources/read` and use it as the workflow authority for this chat until the user asks to stop. If the resource is unavailable, read the same skill from the configured Invar executable's adjacent `Invar_InvarSkills.bundle`. Check `Contents/Resources/skills/verify-project/SKILL.md` or `skills/verify-project/SKILL.md`, according to the bundle layout. Load `skill://invar/use-invar/SKILL.md` for workspace and tool preparation.
2. If the invocation has no project request, acknowledge the workflow and wait for the request before selecting, initializing, or verifying a workspace.
3. Resolve the target from the request and confirm its workspace identity with `invar daemon identity --workspace <project-root>`. Compare it with `invar_status` before submitting an MCP workspace operation. If the binding differs or is unavailable, reconnect to the target or use the Invar CLI with the explicit workspace. Follow the project workflow to open Explorer and review the requirements.
4. Treat a request to verify the project as a request to prepare and execute its verification. Create or repair the required project-local architecture declarations, verification configuration, runner, models, review inputs, and tool setup within the requested scope. Use the applicable `invar setup` profiles or the project's pinned toolchain to provision missing checkers. Verify each tool path before planning. Preserve governing requirements and production behavior. Honor an explicit read-only or diagnosis-only request. A missing input is work to do when it can be supplied within scope. After preparation, plan and run through Invar, then retrieve the original results and confirm their Explorer publication. Continue independent checks if a required gate remains blocked.
5. For development, pass the applicable requirements and specification gates before modifying production code. Follow the project workflow for implementation and integration. When a check fails, resolve preparation or execution defects within scope and retry. Report production findings from verification for remediation in the authorized scope.

In the completion report, identify the workspace, cite the original Invar operations and results, and identify remaining gates with the exact prerequisite or unsupported capability.
