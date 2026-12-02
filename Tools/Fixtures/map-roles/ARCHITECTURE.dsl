workspace {
  !impliedRelationships false
  model {
    group "Operations" {
      operator = person "Operator"
      example = softwareSystem "Typed Map" {
        // Entry: file 0..<35 sha256=58fe40319e078c791e36bcdefa83d64dd5374fa0938e1c5d241789cba0af551f Sources/Core/Fixture.swift
        scheduler = container "Schedule" "" "Shared runtime" "scheduler"
        identity = container "Sign-in" "" "Shared runtime" "identity-provider"
        inference = container "Predictions" "" "Shared runtime" "model-service"
        stream = container "Events" "" "Shared runtime" "event-stream"
        vault = container "Secrets" "" "Shared runtime" "secret-store"
        indexer = container "Search" "" "Shared runtime" "search-index"
      }
    }
    operator -> example "Uses"
    // Source: Sources/Core/Fixture.swift:1 sha256=58fe40319e078c791e36bcdefa83d64dd5374fa0938e1c5d241789cba0af551f
    scheduler -> stream "Emits events"
    identity -> vault "Reads secrets"
    inference -> indexer "Queries"
  }
  views {
    systemContext example Context {
      include *
    }
    container example Containers {
      include *
    }
  }
}
