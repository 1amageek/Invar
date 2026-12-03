import Foundation

/// Runs the original native report assessment without collapsing invalid reports into a return owner.
@main struct RoutingChecker {
    static func main() throws {
        let input = try Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1]))
        guard let documents = try JSONSerialization.jsonObject(with: input) as? [[String: Any]] else {
            throw InvarError("INVALID_FIXTURE", "Expected report documents")
        }
        let results: [String] = documents.map { document in
            do {
                let data = try JSONSerialization.data(withJSONObject: document)
                let outcome = try ProjectReportAssessment.outcome(data)
                guard let metadata = document["metadata"] as? [String: Any],
                      let report = metadata["verificationReport"] as? [String: Any],
                      let workflow = report["workflow"] as? [String: Any] else { return "invalid" }
                return outcome == "passed" ? "ready" : workflow["returnTo"] as? String ?? "invalid"
            } catch {
                return "invalid: " + String(describing: error)
            }
        }
        FileHandle.standardOutput.write(try JSONSerialization.data(withJSONObject: results))
    }
}
