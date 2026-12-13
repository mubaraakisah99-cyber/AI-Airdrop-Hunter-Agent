package airdropregistry

type Project struct {
    Name          string
    Website       string
    EvidenceNote  string
    SafetyScore   int
    EvidenceScore int
}

var projects []Project

// Checks whether a website uses HTTPS.
func isValidWebsite(website string) bool {
    if len(website) <= 8 {
        return false
    }

    if website[:8] != "https://" {
        return false
    }

    domain := website[8:]

    if domain == "" || domain[0] == '.' {
        return false
    }

    if !containsCharacter(domain, ".") {
        return false
    }

    if domain[len(domain)-1] == '.' {
        return false
    }

    return true
}

func containsCharacter(value string, character string) bool {
    for i := 0; i < len(value); i++ {
        if value[i:i+1] == character {
            return true
        }
    }

    return false
}

// AddProject stores a project without scores.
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

// AddProjectWithScores stores a project with scores.
func AddProjectWithScores(
    _ realm,
    name string,
    website string,
    evidenceNote string,
    safetyScore int,
    evidenceScore int,
) int {
    if name == "" || !isValidWebsite(website) || evidenceNote == "" {
        return len(projects)
    }

    if safetyScore < 0 || safetyScore > 100 ||
        evidenceScore < 0 || evidenceScore > 100 {
        return len(projects)
    }

    for _, existing := range projects {
        if existing.Name == name {
            return len(projects)
        }
    }

    project := Project{
        Name:          name,
        Website:       website,
        EvidenceNote:  evidenceNote,
        SafetyScore:   safetyScore,
        EvidenceScore: evidenceScore,
    }

    projects = append(projects, project)
    return len(projects)
}

func GetProjectCount() int {
    return len(projects)
}

func GetProjectByName(name string) Project {
    for _, project := range projects {
        if project.Name == name {
            return project
        }
    }

    return Project{}
}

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

func RemoveProject(_ realm, name string) bool {
    for i, project := range projects {
        if project.Name == name {
            projects = append(projects[:i], projects[i+1:]...)
            return true
        }
    }

    return false
}

func GetProject(index int) Project {
    if index < 0 || index >= len(projects) {
        return Project{}
    }

    return projects[index]
}

func Render(path string) string {
    output := "# AI Airdrop Hunter Agent\n\n"

    if len(projects) == 0 {
        return output + "No projects recorded yet."
    }

    for _, project := range projects {
        output += "## " + project.Name + "\n"
        output += "Website: " + project.Website + "\n"
        output += "Evidence: " + project.EvidenceNote + "\n"
        output += "Safety Score: " + intToString(project.SafetyScore) + "\n"
        output += "Evidence Score: " + intToString(project.EvidenceScore) + "\n\n"
    }

    return output
}


// Converts an integer from 0 to 100 into decimal text.
func intToString(n int) string {
    if n == 0 {
        return "0"
    }

    digits := "0123456789"
    result := ""

    for n > 0 {
        digit := n % 10
        result = digits[digit:digit+1] + result
        n = n / 10
    }

    return result
}

// UpdateProjectScores updates the scores of an existing project.
func UpdateProjectScores(
    _ realm,
    name string,
    safetyScore int,
    evidenceScore int,
) bool {
    if name == "" {
        return false
    }

    if safetyScore < 0 || safetyScore > 100 ||
        evidenceScore < 0 || evidenceScore > 100 {
        return false
    }

    for i, project := range projects {
        if project.Name == name {
            projects[i].SafetyScore = safetyScore
            projects[i].EvidenceScore = evidenceScore
            return true
        }
    }

    return false
}
