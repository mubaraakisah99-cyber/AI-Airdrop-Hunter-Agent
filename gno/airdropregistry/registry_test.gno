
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
        t.Fatal("Project count test failed")
    }

    // Test project retrieval.
    project := GetProject(0)

    if project.Name != "Alpha" {
        t.Fatal("GetProject returned the wrong project")
    }

    if project.Website != "https://alpha.example" {
        t.Fatal("Project website test failed")
    }

    // Test invalid index.
    invalidProject := GetProject(10)

    if invalidProject.Name != "" {
        t.Fatal("Invalid index should return an empty project")
    }

    // Test duplicate prevention.
    AddProject(
        cross(cur),
        "Alpha",
        "https://alpha.example",
        "Duplicate project",
    )

    if GetProjectCount() != 1 {
        t.Fatal("Duplicate project was added")
    }

    // Test rendering.
    page := Render("")

    if page == "" {
        t.Fatal("Render test failed")
    }
}

