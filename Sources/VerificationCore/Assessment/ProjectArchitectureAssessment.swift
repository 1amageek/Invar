import Foundation

/// Reconciles verified location checks with the exact reviewed subjects and their typed relations.
enum ProjectArchitectureAssessment {
    static func complete(index: [String: Any]?, reviews: [[String: Any]], requirements: Set<String>) throws -> Bool {
        guard let index, let workspace = index["workspaceID"] as? String, !workspace.isEmpty,
              let snapshot = index["snapshotID"] as? String, !snapshot.isEmpty,
              let subjects = index["subjects"] as? [[String: Any]], !subjects.isEmpty else { return false }
        var expected: [String: [String: Any]] = [:], covered = Set<String>(), tracedRequirements = Set<String>()
        for subject in subjects {
            guard let id = subject["id"] as? String, !id.isEmpty, expected.updateValue(subject, forKey: id) == nil else {
                throw ProjectReportAssessment.invalid("Duplicate or invalid architecture subject")
            }
        }
        for review in reviews where review["stage"] as? String == "integration" && review["decision"] as? String == "passed" && review["bindingComplete"] as? Bool == true {
            guard let ids = review["validatedSubjectIDs"] as? [String], !ids.isEmpty else { continue }
            guard let trace = review["architectureTrace"] as? [String: Any],
                  trace["workspaceID"] as? String == workspace, trace["snapshotID"] as? String == snapshot,
                  let rows = trace["observations"] as? [[String: Any]], rows.count == ids.count,
                  Set(rows.compactMap { $0["id"] as? String }) == Set(ids), Set(ids).count == ids.count,
                  let requirements = review["requirements"] as? [String],
                  let inputs = review["inputs"] as? [[String: Any]] else {
                throw ProjectReportAssessment.invalid("Reviewed architecture trace differs from its coverage or snapshot")
            }
            let basis = try ProjectReportAssessment.referenceKeys(inputs)
            guard let traceReference = review["architectureTraceReference"] as? [String: Any],
                  try basis.contains(ProjectReportAssessment.referenceKey(traceReference)) else {
                throw ProjectReportAssessment.invalid("Architecture review omits its captured observation file")
            }
            for row in rows {
                guard let id = row["id"] as? String, let subject = expected[id],
                      let ids = row["requirements"] as? [String], !ids.isEmpty, Set(ids).isSubset(of: requirements),
                      let location = row["location"] as? [String: Any], let line = location["line"] as? Int, line > 0,
                      try basis.contains(ProjectReportAssessment.referenceKey(location)),
                      matches(row: row, subject: subject, location: location, line: line) else {
                    throw ProjectReportAssessment.invalid("Architecture observation is inconsistent with the indexed subject or review inputs")
                }
                covered.insert(id)
                tracedRequirements.formUnion(ids)
            }
        }
        return covered == Set(expected.keys) && tracedRequirements == requirements
    }

    private static func matches(row: [String: Any], subject: [String: Any], location: [String: Any], line: Int) -> Bool {
        for field in ["owned", "dependencies"] {
            guard let observed = row[field] as? [String], let indexed = subject[field] as? [String],
                  observed.sorted() == indexed.sorted() else { return false }
        }
        for field in ["entryID", "source", "target"] where row[field] as? String != subject[field] as? String { return false }
        guard let path = location["path"] as? String, let digest = location["sha256"] as? String else { return false }
        if subject["kind"] as? String == "runtime" {
            guard let entry = subject["entry"] as? [String: Any], let entryID = subject["entryID"] as? String,
                  entry["id"] as? String == entryID else { return false }
            return entry["path"] as? String == path && entry["digest"] as? String == digest
        }
        guard let citations = subject["citations"] as? [[String: Any]] else { return false }
        return citations.contains { $0["path"] as? String == path && $0["digest"] as? String == digest && $0["line"] as? Int == line }
    }
}
