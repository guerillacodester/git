from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from pathlib import Path
from host_tool.core.config import ProjectConfig

def render_header(console: Console, cfg: ProjectConfig, session_id: str, log_path: Path):
    table = Table.grid(padding=1)
    table.add_row("Project", cfg.project_name)
    table.add_row("Kernel Tag", cfg.kernel_tag)
    table.add_row("Repo", cfg.git_repo)
    table.add_row("Session", session_id)
    table.add_row("Log File", str(log_path))
    console.print(Panel(table, title="ROCKS0-KERNEL-MVP-UI", border_style="cyan"))
