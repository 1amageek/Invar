workspace "Invar" {
  !impliedRelationships false
  model {
    group "Project verification" {
      // Source: DESIGN.md:7 sha256=81afc8b4b72426420fcc30e8db541aab7784a4c698579551d66619f9bd7aa50b
      invar = softwareSystem "Invar" "Verifies software against its reviewed requirements" {
        // Source: Sources/invar/InvarApp.swift:15 sha256=1fc80a1fc23d0bb295455157e8e402a56b68b366268033674a48e3f7ca6813d1
        // Entry: file 0..<6231 sha256=1fc80a1fc23d0bb295455157e8e402a56b68b366268033674a48e3f7ca6813d1 Sources/invar/InvarApp.swift
        runtime = container "Invar runtime" "Accepts workspace commands and dispatches verification" "Swift" "application"
      }
    }
  }
}
