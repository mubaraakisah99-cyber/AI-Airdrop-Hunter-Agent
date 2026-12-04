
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
