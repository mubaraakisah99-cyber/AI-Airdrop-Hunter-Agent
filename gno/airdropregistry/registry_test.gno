
package airdropregistry

import "testing"

func TestProjectRegistry(cur realm, t *testing.T) {
    AddProject(
        cross(cur),
        "Alpha",
        "https://alpha.example",
        "Official website available",
    )

    if GetProjectCount() != 1 {
        t.Fatal("Alpha count test failed")
    }

    project := GetProject(0)

    if project.Name != "Alpha" {
        t.Fatal("GetProject returned the wrong project")
    }

    if project.Website != "https://alpha.example" {
        t.Fatal("Website test failed")
    }

    if project.EvidenceNote != "Official website available" {
        t.Fatal("Evidence note test failed")
    }

    // Test finding a project by name.
    found := GetProjectByName("Alpha")
    if found.Name != "Alpha" {
        t.Fatal("GetProjectByName failed")
    }

    missing := GetProjectByName("Unknown")
    if missing.Name != "" {
        t.Fatal("Unknown project should return an empty project")
    }

    // Test updating an existing project.
    updated := UpdateProject(
        cross(cur),
        "Alpha",
        "https://alpha-updated.example",
        "Updated evidence",
    )

    if !updated {
        t.Fatal("UpdateProject failed")
    }

    alpha := GetProjectByName("Alpha")

    if alpha.Website != "https://alpha-updated.example" {
        t.Fatal("Website was not updated")
    }

    if alpha.EvidenceNote != "Updated evidence" {
        t.Fatal("Evidence note was not updated")
    }

    // Test updating a project that does not exist.
    missingUpdate := UpdateProject(
        cross(cur),
        "Unknown",
        "https://unknown.example",
        "Unknown evidence",
    )

    if missingUpdate {
        t.Fatal("Unknown project should not be updated")
    }

// Test rejecting HTTP website during update.
invalidUpdate := UpdateProject(
    cross(cur),
    "Alpha",
    "http://alpha-invalid.example",
    "Invalid website test",
)

if invalidUpdate {
    t.Fatal("HTTP website should not be accepted during update")
}

    // Test second project.
    AddProject(
        cross(cur),
        "Beta",
        "https://beta.example",
        "Beta official website",
    )

    if GetProjectCount() != 2 {
        t.Fatal("Beta was not added")
    }

    beta := GetProject(1)
    if beta.Name != "Beta" {
        t.Fatal("Second project retrieval failed")
    }

    // Test duplicate prevention.
    AddProject(
        cross(cur),
        "Alpha",
        "https://alpha.example",
        "Duplicate project",
    )

    if GetProjectCount() != 2 {
        t.Fatal("Duplicate project was added")
    }

    // Test empty name prevention.
    AddProject(
        cross(cur),
        "",
        "https://empty.example",
        "Empty name test",
    )

    if GetProjectCount() != 2 {
        t.Fatal("Empty name project was added")
    }

    // Test missing website prevention.
    AddProject(
        cross(cur),
        "NoWebsite",
        "",
        "Evidence available",
    )

    if GetProjectCount() != 2 {
        t.Fatal("Project without website was added")
    }

    // Test missing evidence prevention.
    AddProject(
        cross(cur),
        "NoEvidence",
        "https://no-evidence.example",
        "",
    )

    if GetProjectCount() != 2 {
        t.Fatal("Project without evidence was added")
    }

// Test invalid HTTP website prevention.
AddProject(
    cross(cur),
    "InvalidWebsite",
    "http://example.com",
    "Invalid website test",
)

if GetProjectCount() != 2 {
    t.Fatal("HTTP website should not be accepted")
}

    // Test invalid index.
    invalidProject := GetProject(10)
    if invalidProject.Name != "" {
        t.Fatal("Invalid index test failed")
    }

    // Test rejecting an incomplete HTTPS URL.
    AddProject(
        cross(cur),
        "InvalidDomain",
        "https://",
        "Invalid domain test",
    )

    if GetProjectCount() != 2 {
        t.Fatal("Incomplete HTTPS URL should not be accepted")
    }

    // Test rejecting a malformed domain.
    AddProject(
        cross(cur),
        "MalformedDomain",
        "https://.example.com",
        "Malformed domain test",
    )

    if GetProjectCount() != 2 {
        t.Fatal("Malformed domain should not be accepted")
    }

// Test project scores.
AddProjectWithScores(
    cross(cur),
    "Gamma",
    "https://gamma.example",
    "Security review completed",
    90,
    100,
)

    // Test updating project scores.
    scoreUpdated := UpdateProjectScores(
        cross(cur),
        "Gamma",
        85,
        95,
    )

    if !scoreUpdated {
        t.Fatal("UpdateProjectScores failed")
    }

    gamma := GetProjectByName("Gamma")

    if gamma.SafetyScore != 85 || gamma.EvidenceScore != 95 {
        t.Fatal("Project scores were not updated")
    }

    // Reject invalid scores.
    invalidScores := UpdateProjectScores(
        cross(cur),
        "Gamma",
        120,
        95,
    )

    if invalidScores {
        t.Fatal("Invalid scores should not be accepted")
    }

    // Reject updating an unknown project.
    unknownScores := UpdateProjectScores(
        cross(cur),
        "Unknown",
        80,
        80,
    )

    if unknownScores {
        t.Fatal("Unknown project scores should not be updated")
    }

    // Test rendering.
    page := Render("")

    if !contains(page, "Alpha") {
        t.Fatal("Render is missing Alpha")
    }

    if !contains(page, "Beta") {
        t.Fatal("Render is missing Beta")
    }

    // Test removing an existing project.
    removed := RemoveProject(cross(cur), "Beta")

    if !removed {
        t.Fatal("RemoveProject failed")
    }

    if GetProjectCount() != 2 {
        t.Fatal("Project count after removal is incorrect")
    }

    if GetProjectByName("Beta").Name != "" {
        t.Fatal("Removed project still exists")
    }

    // Test removing a project that does not exist.
    missingRemoval := RemoveProject(cross(cur), "Unknown")

    if missingRemoval {
        t.Fatal("Unknown project should not be removed")
    }
}

func contains(text string, search string) bool {
    return len(text) >= len(search) &&
        (text == search || findText(text, search))
}

func findText(text string, search string) bool {
    for i := 0; i <= len(text)-len(search); i++ {
        if text[i:i+len(search)] == search {
            return true
        }
    }
    return false
}
