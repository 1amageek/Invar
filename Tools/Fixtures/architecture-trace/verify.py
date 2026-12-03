"""Controlled project-report orchestration fixture, not a production formal proof."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys

root = Path.cwd()
base = Path("Verification/Project")
run = base / "runs" / "fixture"
run.mkdir(parents=True, exist_ok=True)

def ref(path):
    return {"path": str(path), "sha256": hashlib.sha256((root / path).read_bytes()).hexdigest()}

def save(path, value):
    (root / path).write_text(json.dumps(value, indent=2) + "\n")
    return ref(path)

index = json.loads(Path(os.environ["INVAR_ARCHITECTURE_INDEX"]).read_text())
(root / run / "observed-index.json").write_text(json.dumps(index, indent=2) + "\n")
(root / run / "fixture.log").write_text("Controlled evidence fixture to reach architecture integration; no actual formal/correspondence proof.\n")
spec = ref("SPEC.md")
architecture = ref("ARCHITECTURE.dsl")
source = ref("Runner.swift")
model = ref("model.json")
receipts = []
for phase, activity, method, domain in [("specification", "specificationCheck", "proof", "specification.fixture"), ("implementation", "implementationCheck", "proof", "source.fixture"), ("correspondence", "correspondenceCheck", "translationValidation", "translation.validated")]:
    claim = {"id": phase, "requirements": ["R01"], "domain": domain, "method": method, "outcome": "passed", "scope": "Controlled orchestration fixture; this receipt is not formal evidence about the Invar repository", "obligations": [{**model, "selector": "fixture"}]}
    if phase != "specification":
        claim.update(sourceInputs=[source], modelInputs=[model])
    receipts.append(save(run / (phase + ".json"), {"schemaVersion": 2, "activity": activity, "command": ["controlled-test-fixture"], "executed": True, "exitCode": 0, "inputs": [spec, source, model], "outputs": [ref(run / "fixture.log")], "claims": [claim]}))
if ((root / "case.txt").read_text().strip() == "generated"
        and json.loads((root / "Verification/review.trace").read_text()).get("requestRunnerGeneration")):
    generated_rows = []
    for subject in index["subjects"]:
        row = {"id": subject["id"], "requirements": ["R01"], "owned": subject["owned"], "dependencies": subject["dependencies"]}
        for field in ["entryID", "source", "target"]:
            if field in subject:
                row[field] = subject[field]
        location = subject.get("entry") or subject["citations"][0]
        row["location"] = {"path": location["path"], "sha256": location["digest"], "line": location.get("line", 1)}
        generated_rows.append(row)
    save(Path("Verification/review.trace"), {"workspaceID": index["workspaceID"], "snapshotID": index["snapshotID"], "observations": generated_rows})
baseline = ref("Verification/architecture.baseline")
reviews = []
for stage in ["requirements", "specification", "implementation", "correspondence", "integration"]:
    review = {"schemaVersion": 1, "stage": stage, "requirements": ["R01"], "decision": "passed", "summary": "Controlled architecture-integration fixture only", "inputs": [spec, architecture, source, ref("Boundary.md"), model, *receipts, *reviews], "findings": []}
    if stage in ("requirements", "integration"):
        review["inputs"].append(baseline)
    if stage == "requirements":
        review["intent"] = [{"requirementID": "R01", "basis": "existingSpecification", "decision": "Require complete current architecture trace", "rationale": "Controlled WG15 product-path test", "source": "SPEC.md#acceptance"}]
    if stage == "integration":
        review["inputs"].append(ref("Verification/review.trace"))
        review["architectureTrace"] = ref("Verification/review.trace")
    reviews.append(save(run / (stage + "-review.json"), review))
manifest = {"schemaVersion": 2, "title": "WG15 controlled normal-path fixture", "inventory": {"source": spec, "sections": [{"heading": "## Acceptance", "kind": "table"}]}, "productionInputs": [source], "architectureInputs": [architecture], "requirements": [{"id": "R01", **{phase: {"claims": [phase]} for phase in ["specification", "implementation", "correspondence"]}}], "receipts": receipts, "reviews": reviews}
if json.loads((root / baseline["path"]).read_text()):
    manifest["architectureBaseline"] = baseline
save(run / "manifest.json", manifest)
module_spec = importlib.util.spec_from_file_location("builder", root / "project_report.py")
builder = importlib.util.module_from_spec(module_spec)
module_spec.loader.exec_module(builder)
document = builder.build(root, manifest)
save(base / "Report.json", document)
print(json.dumps({"manifest": str(run / "manifest.json"), "report": str(base / "Report.json")}))
sys.exit({"passed": 0, "failed": 5, "incomplete": 6}[document["metadata"]["verificationReport"]["outcome"]])
