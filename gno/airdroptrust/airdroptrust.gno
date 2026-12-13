package airdroptrust

type Project struct {
    ID           string
    Name         string
    Website      string
    VouchCount   int
    CheckInCount int
}

var projects = map[string]Project{}

func RegisterProject(id, name, website string) bool {
    if id == "" || name == "" {
        return false
    }

    if _, exists := projects[id]; exists {
        return false
    }

    projects[id] = Project{
        ID:      id,
        Name:    name,
        Website: website,
    }

    return true
}

func GetProjectCount() int {
    return len(projects)
}

func GetProject(id string) Project {
    return projects[id]
}

func Render(path string) string {
    return "AirdropTrust - Community Trust Intelligence"
}
