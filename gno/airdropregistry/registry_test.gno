package airdropregistry

import "testing"

func TestProjectRegistry(cur realm, t *testing.T) {
    AddProject(cross(cur), "Alpha", "https://alpha.example", "Official website available")

    if GetProjectCount() != 1 {
        t.Fatal("Project count test failed")
    }

    page := Render("")

    if page == "" {
        t.Fatal("Render test failed")
    }
}
