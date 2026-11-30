---
name: invar-development
description: Start Invar before creating a software project or app, implementing a feature or behavior change, or verifying a whole project. Applies to new workspaces and requests that omit the Invar name. Use ordinary workflows for read-only questions and documentation-only edits.
---

# Start development with Invar

1. Resolve the project the user wants to develop or verify. When the request creates a project in a new directory, that directory is the target even if the chat opened from another repository. Create the empty workspace and initialize its repository when needed for Invar. Keep this preparation free of production code.
2. Read `skill://invar/verify-project/SKILL.md` through Invar MCP resources and follow its workflow. If a resource call is unavailable, read the same skill in the configured Invar executable's adjacent `Invar_InvarSkills.bundle`. Look under `Contents/Resources/skills/verify-project/SKILL.md` or `skills/verify-project/SKILL.md`, according to the bundle layout. Resolve missing setup with `skill://invar/use-invar/SKILL.md`. The Invar skills own verification stages, project preparation, and completion evidence.
3. Get the target's identity with `invar daemon identity --workspace <project-root>`. Compare the workspace ID with `invar_status` before making a workspace operation through MCP. For a different or unavailable binding, connect to the target or use the Invar CLI with an explicit target workspace. Confirm the target identity before planning or running anything. An existing daemon for another repository gives no evidence about this project.
4. Review and verify the applicable specification through Invar before writing production code. Use the source-free path for a new project. If Invar or a required input is unavailable, identify the unmet gate, continue work that can resolve it, and keep implementation pending. Use original Invar executions as gate evidence. Proceed with a different development workflow only when the user explicitly chooses it.

Report the target, the original Invar run or operation for each checked gate, and any unmet gate. A post-implementation audit follows the existing-code path and cannot retroactively establish the pre-implementation gate.
