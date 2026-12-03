# WG16-WG19 specification result

| Check | Result |
|---|---|
| Independent formalization | Separate reviewed baseline, architecture declarations, captured index, observed requirement pairs, selected specification sections and normalized inventory |
| Lean | All 13 named theorems checked by the actual Invar isolated runner; no admissions; axioms limited to propext and Quot.sound |
| Witnesses | A nonempty consistent baseline can pass; missing send edge, wrong operation anchor, wrong requirement pair and omitted subordinate specification return to their specified owners |
| Compatibility | Missing legacy baseline returns to requirements; source-free specification remains possible |
| Reviewed gates | requirements / specification passed; returnTo implementation |
| Publication | Committed and complete; current applicability matchesInputs; diagnosticCount 0 |

Actual checker run: `DEA4D18B-69A7-4132-A55D-9705DCA3E496`; original receipt archive: `f9fcb321fe2d59e4d0e7ca5c07d6acbccb6777270e7fb81375af63f7e4779803`. `receipt-provenance.json` binds the original execution and exact preserved receipt/output copies. The unchanged specification evidence was reused for the reviewed aggregation.

Reviewed Invar run: `BCCBAFBE-6D41-43C8-8281-15F7DBA668B0`; plan: `066f9485dd9141689d9fbff72ae8972d60bc466a49ac54de294bed840a5e5267`; operation: `3c5180b3c63e2ec580340ab412ad7dedb467442627a6bb111d5418d2f82e68f6`; snapshot: `A8F9D20E-1C2F-40CC-8B35-9B7794AFD766`; view: `da205b16a227a0540f3cf27a054021204a526e58d55a5da9b9ab9a00f6fe4dba`.

Original retained report: `aa15e86b06627fe79e9d5f24a14bbe5f49b43328a7e229becd64b11f0d7f91b9`; evidence: `52c9e9640b52d51ff1efbdfb123ed2d63dd3420523fb079980f2245c6bb2119b`. These original artifacts remain in Invar; no duplicate report export is necessary.

Workspace ID: `ae-f4424d911edba22cb48be9cea711b9e64a96a3179adeb37ef62b628849403547`. Architecture subject: `ae-fc0fdb414c9aecd11fb6e0a4813dabb41554782a9df1ee0639c9e020089ba8e0`.

Scope: these are independent requirements models, not implementation-derived models. Edge operation/anchor comparisons model implemented sends. External-boundary navigation and unique same-snapshot typed entries remain WG15 obligations. Authenticity of baseline review and capture, concrete parsing, implementation behavior and source correspondence remain post-implementation obligations. Overall project verdict is incomplete because those downstream stages are not claimed. TLA+ is outside this finite comparison/return-owner scope, which introduces no temporal or concurrency obligation. The parent workflow owns Explorer result display confirmation.
