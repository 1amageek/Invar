---
name: invar
description: Use Invar for development in the current chat. Select this skill before starting a software project, implementing a behavior change, or running project verification.
---

# Develop with Invar

1. Load `skill://invar/verify-project/SKILL.md` with Invar MCP `resources/read` and use it as the workflow authority for development in this chat until the user asks to stop. If the resource is unavailable, read the same skill from the configured Invar executable's adjacent `Invar_InvarSkills.bundle`. Check `Contents/Resources/skills/verify-project/SKILL.md` or `skills/verify-project/SKILL.md`, according to the bundle layout. Use `skill://invar/use-invar/SKILL.md` to resolve setup gaps.
2. If the invocation has no development request, acknowledge that Invar will be used in this chat and ask for the work. Report a missing workflow if it could not be loaded. Wait for the request before selecting, initializing, or verifying a workspace.
3. For each development request, including one supplied with the invocation, resolve the target from the user's request. The selected project may differ from the chat's working directory. Follow the project verification skill to prepare the workspace, open Explorer, and review requirements. Confirm the workspace identity with `invar daemon identity --workspace <project-root>` and compare it with `invar_status` before submitting any MCP workspace operation. If the binding differs or is unavailable, use Invar with the explicit workspace or reconnect to the target.
4. Pass the applicable Invar requirements and specification gates before modifying production code. Follow the same workflow for implementation and integration. If a required gate is blocked, report the missing input or failed check and keep the affected implementation pending while resolving it.

In the completion report, identify the workspace, cite the original Invar operations for the checked gates, and identify any missing evidence.
