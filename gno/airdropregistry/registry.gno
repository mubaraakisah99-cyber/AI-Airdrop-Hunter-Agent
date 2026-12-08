package airdropregistry

type Project struct {
    Name         string
    Website      string
    EvidenceNote string
}

var projects []Project

// AddProject stores public project information without duplicates.
func AddProject(_ realm, name string, website string, evidenceNote string) int {
    if name == "" || !isValidWebsite(website) || evidenceNote == "" {
    return len(projects)
}

    for _, existing := range projects {
        if existing.Name == name {
            return len(projects)
        }
    }

    project := Project{
        Name:         name,
        Website:      website,
        EvidenceNote: evidenceNote,
    }

    projects = append(projects, project)
    return len(projects)
}

// isValidWebsite checks for an HTTPS website address.
func isValidWebsite(website string) bool {
    return len(website) > 8 && website[:8] == "https://"
}

// GetProjectCount returns the number of saved projects.
func GetProjectCount() int {
    return len(projects)
}

// GetProjectByName finds a project using its name.
func GetProjectByName(name string) Project {
    for _, project := range projects {
        if project.Name == name {
            return project
        }
    }

    return Project{}
}

// UpdateProject updates an existing project's public information.
func UpdateProject(_ realm, name string, website string, evidenceNote string) bool {
    if name == "" || !isValidWebsite(website) || evidenceNote == "" {
        return false
    }
    for i, project := range projects {
        if project.Name == name {
            projects[i].Website = website
            projects[i].EvidenceNote = evidenceNote
            return true
        }
    }

    return false
}

// RemoveProject removes a project by name.
func RemoveProject(_ realm, name string) bool {
    for i, project := range projects {
        if project.Name == name {
            projects = append(projects[:i], projects[i+1:]...)
            return true
        }
    }

    return false
}

// GetProject returns a project by its index.
func GetProject(index int) Project {
    if index < 0 || index >= len(projects) {
        return Project{}
    }

    return projects[index]
}

// Render displays all saved projects.
func Render(path string) string {
    output := "# AI Airdrop Hunter Agent\n\n"

    if len(projects) == 0 {
        return output + "No projects recorded yet."
    }

    for _, project := range projects {
        output += "## " + project.Name + "\n"
        output += "Website: " + project.Website + "\n"
        output += "Evidence: " + project.EvidenceNote + "\n\n"
    }

    return output
}
