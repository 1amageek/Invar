import Foundation

/// Runs the unmodified production architecture predicate on finite comparison inputs.
@main struct DifferentialMain {
    static func main() throws {
        let data = try Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[1]))
        guard let cases = try JSONSerialization.jsonObject(with: data) as? [[String: Any]] else {
            throw InvarError("INVALID_FIXTURE", "Expected a finite case array")
        }
        var results: [Bool] = []
        for item in cases {
            guard let index = item["index"] as? [String: Any],
                  let reviews = item["reviews"] as? [[String: Any]],
                  let requirements = item["requirements"] as? [String] else {
                throw InvarError("INVALID_FIXTURE", "Expected normalized architecture inputs")
            }
            do {
                results.append(try ProjectArchitectureAssessment.complete(
                    index: index, reviews: reviews, requirements: Set(requirements)))
            } catch {
                results.append(false)
            }
        }
        let output = try JSONSerialization.data(withJSONObject: results)
        FileHandle.standardOutput.write(output)
    }
}
