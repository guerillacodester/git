"""
Scaffold module for project initialization.
"""

from pathlib import Path
import json

def create_project(base: Path, name: str, version: str, repo_url: str):
    """
    Create a minimal project structure for tests.

    Args:
        base (Path): Base directory to create the project in.
        name (str): Project name.
        version (str): Project version tag.
        repo_url (str): Git repository URL.

    Returns:
        Path: Path to the created project directory.
    """
    project_path = Path(base)
    project_path.mkdir(parents=True, exist_ok=True)

    state_dir = project_path / "state"
    workspace_dir = project_path / "workspace"
    logs_dir = project_path / "logs"

    for d in (state_dir, workspace_dir, logs_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Root-level config.json
    config = {
        "name": name,
        "version": version,
        "repo_url": repo_url,
    }
    (project_path / "config.json").write_text(json.dumps(config, indent=2))

    # Also keep state/project.json for internal use
    (state_dir / "project.json").write_text(json.dumps(config, indent=2))

    return project_path
