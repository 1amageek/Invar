# WG15 specification gate

| Evidence | Result |
|---|---|
| Authority | `Sources/InvarSkills/SPEC.md`, Architecture trace coverage, WG15 |
| TLC | 13,124 generated / 3,045 distinct states; exhaustive depth 7; NoUncoveredIntegration, NoPlannedIntegration and CurrentReviewOnly hold within the recorded bounds |
| Lean | Five named theorems elaborate successfully; runtimeEntryMustBeUnique uses only propext; the other four use no axioms |
| Vacuity | Specification and integration success are reachable; removing IntegrationPass coverage checks produces a missing-evidence counterexample |
| Requirements / specification reviews | Passed over exact governing inputs and original checker receipts |
| Published project result | Incomplete, returning to implementation; no implementation or source correspondence claim |

The original checker execution is Invar run `B2CA1EF3-FDF0-47A4-8BFE-F958DB0AA792`, operation `9ae972a5d246ef2f4fba9ccee82daeba0be7e5ced5c61b9e6eab2dfe9bdc2048`, snapshot `366A8B3D-9CC3-479F-A3DF-E1699326D7DE`. `receipt-provenance.json` binds its retained archive and the unmodified local receipt/log copies.

The reviewed result reuses those unchanged checker receipts through Invar plan `7c7f067c6be50c7eab450c49102901b3baba3a9bbebb614b3e5d113f40324516`, run `82BB794F-AAC5-430C-892B-BAB56E7EF095`, operation `bcc32c3b20f424c5d066be0f09d48b7b7382411210bd8c1e1d177e86c229d46a`, and snapshot `395AFF7A-23CF-4046-A28E-F2B1360565E7`. Publication is committed and complete. Its immutable view is `96c979dff575a50455fdfdf2d5a4eaf1fc0bf7150137c8074b6fdf6129515ef7`; evidence is `a81b782200e477359978fa4c0016a461dcbd85632e009bd30839445ea40be40b`.

Workspace: `/Users/1amageek/Desktop/Invar`, ID `ae-f4424d911edba22cb48be9cea711b9e64a96a3179adeb37ef62b628849403547`. Architecture subject: `ae-fc0fdb414c9aecd11fb6e0a4813dabb41554782a9df1ee0639c9e020089ba8e0`. `Project/Report.json` and its manifest are byte-for-byte copies from the retained Invar archive.

Tool identities are pinned by `invar.json`. Setup returned the path `tlc-1.8.0.jar`, but its actual manifest is TLA+ Tools 2.0, 2026-11-28, revision 40a7882, SHA-256 `df7cef5d37bcca879817424c001696e07fd094d68a72690449af3045fd972469`. That exact build ran successfully in the network-isolated Invar worker. The path name is not used as a version assertion. The repository's installed host is 0.1.9 and the connected MCP entry is 0.1.10; both identify the same workspace. No existing tool or running host was replaced.

Limits: these are independent requirement models, not implementation-generated models. The evidence booleans assume truthful observations by the responsible owner. Concrete typed-entry resolution, navigation, classification, source correspondence and runtime behavior remain post-implementation obligations. Parent workflow owns the final Explorer display confirmation.
