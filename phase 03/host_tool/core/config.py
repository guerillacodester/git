from dataclasses import dataclass, field
from typing import Optional, List

@dataclass
class ProjectConfig:
    project_name: str
    git_repo: str
    kernel_tag: Optional[str] = None   # optional; may be discovered post-build
    folders: List[str] = field(default_factory=lambda: ["logs", "state", "workspace"])
