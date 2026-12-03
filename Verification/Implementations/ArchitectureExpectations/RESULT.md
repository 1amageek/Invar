# WG16-WG19 bounded implementation verification

The actual Invar checker run established the eight source-derived Lean obligations and semantic equality of the first return owner on all 256 inputs in the declared finite projection. Python, the unmodified native report assessment, the executable proved Lean function and the independent finite oracle agree: requirements=240, integration=15, ready=1; mismatches=0. This is a bounded correspondence pass, not a whole-program equivalence claim.

| Evidence | Original result |
|---|---|
| Independent specification gate | BCCBAFBE-6D41-43C8-8281-15F7DBA668B0; requirements/specification passed |
| Original implementation/correspondence checker run | F2F22834-5C00-4FFC-8762-BAAAB47F70F4; actual comparison and Lean execution succeeded |
| Reviewed aggregate run | 7306FAF5-FE3C-492E-B2DF-86AA62CADF12 |
| Aggregate stages | requirements → specification → implementation → correspondence: passed; integration: incomplete |
| Publication | committed / complete, generation15, view4c23ffaaa4c84528e2297b3e5bd4ef0e25ce57a7715a8cfa74f13d5ecd885df1 |

`receipt-provenance.json` identifies the original execution and archive. `final-provenance.json` identifies the reviewed plan/run/operation, workspace, subject and snapshot. Original checker receipts/output and the final `Project/Report.json` and manifest were copied byte-for-byte from SHA256-validated retained Invar archives. The original receipts are reused unchanged in the reviewed aggregate. The aggregate deliberately returns to integration because no global integration review was submitted; the scoped implementation and correspondence results themselves passed.

## Contract and limits

The model is manually derived from the captured production routing, separately from the requirements-derived model. The 256 inputs exhaust four independent Boolean flags (baseline authority, producer edge, exact operation anchor, applicable specification selection) and all16 subject/requirement pair subsets over two directed relationships and two requirements. The wrong-operation witness uses another existing line in the same file/digest. The swapped-pair witness retains both independent unions. The omitted-document witness removes its requirement from the runner's own rows as well, leaving the independent baseline to detect the omission.

`compare.py` executes the real Python `build()` through a controlled input fixture and the actual `ProjectReportAssessment.outcome` entry compiled from unchanged production sources. Native exceptions remain distinct invalid outcomes. The Lean evaluator is the exact `Routing.project` function checked by the eight named theorems; no `sorryAx` occurs. Source/model inputs are identical in both actual receipts. The final Python SHA256 is `7d86771325210c54d566fd471768bd50b857efbf7e1733818244d2b8cd01ebbe`; native/support source, compiler, frontend and binary identities are in `native-provenance.json`.

Other stage receipts, exact source/snapshot/review preprocessing and citation validity are held valid. Arbitrary parser/filesystem/UI behavior, arbitrary architecture sizes, baseline semantic authorship and multi-review composition are outside this finite claim. Controlled fixture phase claims are test inputs only; they are never adopted as real formal evidence for the repository. No new temporal/concurrency property is introduced in this projection.

## Host and complementary current product checks

The root MCP transport used the already-running Invar0.1.9 daemon, engine9200f3a410fb1f8ef1bd1a73b82d4ec28d0a0b3b4866ddb1a6a9c5d148baa09f, epoch9351A8DB-012C-400C-91FA-C6CB074E586A, protocol3. The separately installed CLI reported0.1.10. The frozen bootstrap builder `Verification/Specifications/ArchitectureTrace/project_report.py` (SHA256be1cd55eff0c231571ed80f281632cc96209b2e38fbc1c08c919a22fcccc5a93) transports and aggregates receipts without requiring the feature being verified to approve itself. Neither that historical host nor that bootstrap establishes the newly changed product semantics. The Invar-owned comparison directly executes the current captured Python and the newly compiled current native predicates.

The coordinating integration review separately observed the current built CLI and Explorer paths using the portable `Tools/verify-architecture-trace.py` harness: valid runAC2BA612-1A8C-499B-8AC8-57DB33CE526D passed; missing run3C39BCEA-CE6B-465A-9F63-DE65F3414A0C remained incomplete; runner-generated evidence was refused at the plan boundary, with no published run. Fresh MCP negotiated both supported versions and delivered skill bytes; the two scoped Explorer subjects were opened. These are complementary concrete product-path observations, not substitutes for the finite checker receipt. No private external-project inputs or paths are retained here.

## Rebuild and replay

Keep this historical evidence unchanged. In a fresh worktree of the commit containing these artifacts, move `observations/`, `Project/`, `native-provenance.json`, and the two implementation/correspondence reviews into a separate historical directory before starting a fresh execution. Preserve `tools.json` until preparation replaces it. Provision the Lean path recorded in `Verification/Specifications/ArchitectureTrace/tools.json` through the supported Invar formal setup, updating that replay-only tool path if the local installation differs.

Run preparation with the fixed Swift6.4.1 compiler and matching native macOS SDK; both have explicit override options. No machine-specific binary is checked in:

```sh
python3 -B Verification/Implementations/ArchitectureExpectations/prepare.py --refresh-config
```

This rebuilds the checker outside the sandbox and regenerates `tools.json`, compiler/source/binary provenance, and the Invar configuration's temporary native path/digest and builder/Lean paths/digests. Remove absent historical outputs/reviews from the replay configuration before its first capture:

```sh
python3 -B - <<'PY'
import json
from pathlib import Path
path = Path('Verification/Implementations/ArchitectureExpectations/invar.json')
config = json.loads(path.read_text())
config['project']['contracts'] = [value for value in config['project']['contracts'] if Path(value).is_file()]
path.write_text(json.dumps(config, indent=2) + '\n')
PY
```

Submit that configuration through `invar_plan` and execute its retained plan with `invar_run` in the same workspace/subject/snapshot. `verify.py` then executes the comparison, writes new receipts and leaves absent reviews incomplete. Retrieve the new immutable outputs from the original archive, review those exact inputs, and capture a second plan for reviewed aggregation. Reusing the original receipts instead is valid only while their entire source/model/checker-output closure still matches; it is not a new checker execution. Rebuild preparation has a180-second timeout; the Invar-owned comparison has a110-second timeout with smaller child-process limits.
