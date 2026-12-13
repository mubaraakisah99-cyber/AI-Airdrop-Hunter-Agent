package airdroptrust

import "testing"

func TestGetProjectCount(t *testing.T) {
    if GetProjectCount() != 0 {
        t.Errorf("Expected 0 projects initially")
    }
}

func TestGetProject(t *testing.T) {
    project := GetProject("unknown")

    if project.ID != "" {
        t.Errorf("Expected empty project ID")
    }
}

func TestRegisterProject(t *testing.T) {
    ok := RegisterProject("test-1", "Test Project", "https://example.com")

    if !ok {
        t.Errorf("Expected project registration to succeed")
    }

    project := GetProject("test-1")

    if project.Name != "Test Project" {
        t.Errorf("Project name was not saved")
    }
}

func TestDuplicateProject(t *testing.T) {
    RegisterProject("duplicate-1", "Project A", "")

    if RegisterProject("duplicate-1", "Project B", "") {
        t.Errorf("Expected duplicate registration to fail")
    }
}

func TestInvalidProject(t *testing.T) {
    if RegisterProject("", "Project", "") {
        t.Errorf("Expected empty ID to fail")
    }

    if RegisterProject("test-2", "", "") {
        t.Errorf("Expected empty name to fail")
    }
}

func TestRender(t *testing.T) {
    expected := "AirdropTrust - Community Trust Intelligence"
    actual := Render("")

    if actual != expected {
        t.Errorf("Expected %q, got %q", expected, actual)
    }
}
