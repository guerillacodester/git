from pathlib import Path
import yaml
from host_tool.core.config import ProjectConfig

def create_project_scaffold(cfg: ProjectConfig, base_dir: Path) -> Path:
    base_dir.mkdir(parents=True, exist_ok=True)
    project_root = base_dir / cfg.project_name
    (project_root / "logs").mkdir(parents=True, exist_ok=True)
    (project_root / "state").mkdir(parents=True, exist_ok=True)
    (project_root / "workspace").mkdir(parents=True, exist_ok=True)

    # Persist config
    with (project_root / "project.yaml").open("w", encoding="utf-8") as f:
        yaml.safe_dump(
            {
                "project_name": cfg.project_name,
                "kernel_tag": cfg.kernel_tag,
                "git_repo": cfg.git_repo,
                "folders": ["logs", "state", "workspace"],
            },
            f,
            sort_keys=False,
        )
    return project_root
