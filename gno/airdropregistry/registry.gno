
package airdropregistry

type Project struct {
	Name         string
	Website      string
	EvidenceNote string
}

var projects []Project

// AddProject stores public project information.
func AddProject(_ realm, name string, website string, evidenceNote string) int {
	if name == "" {
		return len(projects)
	}

	project := Project{
		Name:         name,
		Website:      website,
		EvidenceNote: evidenceNote,
	}

	projects = append(projects, project)
	return len(projects)
}

// GetProjectCount returns the number of saved projects.
func GetProjectCount() int {
	return len(projects)
}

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
