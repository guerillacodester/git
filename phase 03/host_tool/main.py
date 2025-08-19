# host_tool/main.py
from pathlib import Path
from typing import Optional, List

import typer
from rich.console import Console
from rich.panel import Panel
import yaml

from host_tool.core.config import ProjectConfig
from host_tool.core.fs import create_project_scaffold
from host_tool.core.plugins import discover_plugins
from host_tool.core.logging import setup_logging
from host_tool.ui.header import render_header

app = typer.Typer(help="ROCKS0-KERNEL-MVP-UI host tool")
console = Console()

@app.command("init")
def init(
    project: str = typer.Option(..., "--project", "-p", help="Project name"),
    git_repo: str = typer.Option(..., "--git", "-g", help="Kernel git repository URL"),
    kernel_tag: Optional[str] = typer.Option(
        None, "--kernel-tag", "-k", help="Optional kernel tag/branch (KVER)"
    ),
    base_dir: Path = typer.Option(Path("projects"), "--base-dir", help="Base projects directory"),
):
    """
    Initialize a new project scaffold and write projects/<project>/project.yaml.
    Note: kernel_tag is optional; KVER is derived later from built artifacts.
    """
    cfg = ProjectConfig(project_name=project, git_repo=git_repo, kernel_tag=kernel_tag)
    project_root = create_project_scaffold(cfg, base_dir=base_dir)
    console.print(Panel.fit(
        f"[bold green]Project initialized[/bold green]\n"
        f"[white]Root:[/white] {project_root}\n"
        f"[white]Config:[/white] {project_root / 'project.yaml'}",
        title="ROCKS0-KERNEL-MVP-UI",
    ))

@app.command("run")
def run(
    project: str = typer.Option(..., "--project", "-p", help="Project name"),
    plugins: List[str] = typer.Option(..., "--plugin", "-P", help="Plugin name(s) to run", show_default=False),
    base_dir: Path = typer.Option(Path("projects"), "--base-dir", help="Base projects directory"),
):
    """
    Execute one or more plugins inside an existing project.
    """
    project_root = base_dir / project
    cfg_data = yaml.safe_load((project_root / "project.yaml").read_text())
    cfg = ProjectConfig(**cfg_data)

    log, session_id, log_path = setup_logging(project_root)
    render_header(console, cfg, session_id, log_path)

    all_plugins = discover_plugins()
    for name in plugins:
        if name not in all_plugins:
            console.print(f"[red]Plugin {name} not found[/red]")
            raise typer.Exit(1)
        plugin = all_plugins[name]
        ctx = {
            "project_root": project_root,
            "config": cfg_data,
            "log": log,
            "console": console,
            "session_id": session_id,
        }
        plugin.run(ctx)

# console_scripts entry point target
def main():
    app()

if __name__ == "__main__":
    app()
