import tomllib


def project_info(text):
    project = tomllib.loads(text)["project"]
    return (
        project.get("name"),
        project.get("version"),
        project.get("requires-python"),
    )
