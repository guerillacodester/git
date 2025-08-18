from pathlib import Path
import yaml
from host_tool.core.config import ProjectConfig
from host_tool.core.fs import create_project_scaffold

def test_scaffold(tmp_path: Path):
    cfg = ProjectConfig(project_name="demo", kernel_tag="6.1.68-20-stable", git_repo="https://example.com/kernel.git")
    root = create_project_scaffold(cfg, base_dir=tmp_path)

    assert (root / "logs").is_dir()
    assert (root / "state").is_dir()
    assert (root / "workspace").is_dir()

    cfg_file = root / "project.yaml"
    assert cfg_file.is_file()
    data = yaml.safe_load(cfg_file.read_text())
    assert data["project_name"] == "demo"
    assert data["kernel_tag"] == "6.1.68-20-stable"
    assert data["git_repo"] == "https://example.com/kernel.git"
