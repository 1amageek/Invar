import Foundation

/// Reconciles verified location checks with the exact reviewed subjects and their typed relations.
enum ProjectArchitectureAssessment {
    /// Compare declared operations with the independent contract sealed before the runner was admitted.
    static func declarationsMatch(baseline: [String: Any]?, documents: [[String: Any]],
                                  index: [String: Any]?, requirements: Set<String>) throws -> Bool {
        guard let baseline, baseline["schemaVersion"] as? Int == 1,
              let selections = baseline["specifications"] as? [[String: Any]], !selections.isEmpty,
              let expected = baseline["subjects"] as? [[String: Any]], !expected.isEmpty,
              let declared = index?["subjects"] as? [[String: Any]],
              try selectionKeys(selections) == selectionKeys(documents) else { return false }
        let byID = Dictionary(grouping: declared) { $0["id"] as? String }
        var seen = Set<String>()
        for item in expected {
            guard let id = item["id"] as? String, !id.isEmpty, seen.insert(id).inserted,
                  let ids = item["requirements"] as? [String], !ids.isEmpty, Set(ids).count == ids.count,
                  Set(ids).isSubset(of: requirements), let candidates = byID[id],
                  candidates.count == 1, let subject = candidates.first else { return false }
            if subject["kind"] as? String == "relationship" || ["source", "target", "operation", "location"].contains(where: { item[$0] != nil }) {
                guard subject["kind"] as? String == "relationship",
                      let source = item["source"] as? String, !source.isEmpty, source == subject["source"] as? String,
                      let target = item["target"] as? String, !target.isEmpty, target == subject["target"] as? String,
                      let operation = item["operation"] as? String, !operation.isEmpty, operation == subject["name"] as? String,
                      let anchor = item["location"] as? [String: Any], let path = anchor["path"] as? String,
                      let digest = anchor["sha256"] as? String, let line = anchor["line"] as? Int, line > 0,
                      let citations = subject["citations"] as? [[String: Any]],
                      citations.contains(where: { $0["path"] as? String == path && $0["digest"] as? String == digest && $0["line"] as? Int == line })
                else { return false }
            }
        }
        return true
    }

    private static func selectionKeys(_ documents: [[String: Any]]) throws -> Set<Data> {
        var keys = Set<Data>()
        for document in documents {
            guard let source = document["source"] as? [String: Any],
                  let sections = document["sections"] as? [[String: Any]] else {
                throw ProjectReportAssessment.invalid("Invalid specification selection")
            }
            let reference = try ProjectReportAssessment.referenceKey(source)
            keys.insert(try JSONSerialization.data(withJSONObject: [reference]))
            for section in sections {
                keys.insert(try JSONSerialization.data(withJSONObject: [reference, section], options: .sortedKeys))
            }
        }
        return keys
    }

    static func complete(index: [String: Any]?, reviews: [[String: Any]], requirements: Set<String>,
                         expectations: [[String: Any]]? = nil) throws -> Bool {
        guard let index, let workspace = index["workspaceID"] as? String, !workspace.isEmpty,
              let snapshot = index["snapshotID"] as? String, !snapshot.isEmpty,
              let subjects = index["subjects"] as? [[String: Any]], !subjects.isEmpty else { return false }
        var expected: [String: [String: Any]] = [:], covered = Set<String>(), tracedRequirements = Set<String>()
        var expectedAssociations: [String: Set<String>] = [:], observedAssociations: [String: Set<String>] = [:]
        var anchors: [String: NSDictionary] = [:]
        for item in expectations ?? [] {
            guard let id = item["id"] as? String, let ids = item["requirements"] as? [String] else { return false }
            expectedAssociations[id] = Set(ids)
            anchors[id] = item["location"] as? NSDictionary
        }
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
                if expectations != nil {
                    guard let allowed = expectedAssociations[id], Set(ids).isSubset(of: allowed),
                          anchors[id].map({ $0.isEqual(to: location) }) ?? true else { return false }
                }
                observedAssociations[id, default: []].formUnion(ids)
                covered.insert(id)
                tracedRequirements.formUnion(ids)
            }
        }
        return covered == Set(expected.keys) && tracedRequirements == requirements
            && (expectations == nil || expectedAssociations == observedAssociations)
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
