workspace {
  !impliedRelationships false
  model {
    group "Operations" {
      operator = person "Operator"
      example = softwareSystem "Typed Map" {
        scheduler = container "Schedule" "" "Shared runtime" "scheduler"
        identity = container "Sign-in" "" "Shared runtime" "identity-provider"
        inference = container "Predictions" "" "Shared runtime" "model-service"
        stream = container "Events" "" "Shared runtime" "event-stream"
        vault = container "Secrets" "" "Shared runtime" "secret-store"
        indexer = container "Search" "" "Shared runtime" "search-index"
      }
    }
    operator -> example "Uses"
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
