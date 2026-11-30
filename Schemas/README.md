# Serialized schemas

| Record | Contract |
|---|---|
| Plans, input references, job descriptors, scheduling metadata, evidence, associations, and runs | [Shared version 2 definitions](types.schema.json) |
| Verification configuration | [Version 1 configuration](configuration.schema.json) |
| Whole-project verification report | [Manifest, receipts, and report contract](../Sources/InvarSkills/skills/verify-project/references/project-verification.md) |

Run the read-only schema check against an existing store from the repository root.

```sh
python3 Tools/check-schemas.py --store /private/path/verification.sqlite
```

The checker reports the namespaces it validates. Swift owners and behavioral tests cover authorization, input and configuration binding, hash identity, retention, and verdicts. [Verification plan](../Documentation/VERIFICATION-PLAN.md)
