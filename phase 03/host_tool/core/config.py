from pydantic import BaseModel, Field

class ProjectConfig(BaseModel):
    project_name: str = Field(..., min_length=1)
    kernel_tag: str = Field(..., min_length=1)
    git_repo: str = Field(..., min_length=1)  # keep as str; may be local path or URL
