from pathlib import Path
import typer
from rich.console import Console
from rich.panel import Panel
import yaml

from host_tool.core.config import ProjectConfig
from host_tool.core.fs import create_project_scaffold
from host_tool.core.plugins import discover_plugins
from host_tool.core.logging import setup_logging
from host_tool.ui.header import render_header

# Create the Typer app
app = typer.Typer(help="ROCKS0-KERNEL-MVP-UI host tool")
console = Console()

@app.command("init")
def init(
    project: str = typer.Option(..., "--project", "-p", help="Project name"),
    kernel_tag: str = typer.Option(..., "--kernel-tag", "-k", help="Kernel tag (e.g., 6.1.68-20-stable)"),
    git_repo: str = typer.Option(..., "--git", "-g", help="Kernel git repository URL"),
    base_dir: Path = typer.Option(Path("projects"), "--base-dir", help="Base projects directory"),
):
    """Initialize a new project scaffold and write projects/<project>/project.yaml."""
    cfg = ProjectConfig(project_name=project, kernel_tag=kernel_tag, git_repo=git_repo)
    project_root = create_project_scaffold(cfg, base_dir=base_dir)
    console.print(Panel.fit(
        f"[bold green]Project initialized[/bold green]\n"
        f"[white]Root:[/white] {project_root}\n"
        f"[white]Config:[/white] {project_root / 'project.yaml'}",
        title="ROCKS0-KERNEL-MVP-UI",
    ))

@app.command("run")
def run(
    project: str = typer.Option(..., "--project", "-p", help="Existing project name"),
    plugins: list[str] = typer.Option(..., "--plugin", "-P", help="Plugin(s) to run in order"),
):
    """Execute one or more plugins inside an existing project."""
    project_root = Path("projects") / project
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

# --- Compatibility wrapper for console_scripts entry point (host_tool.main:main)
def main():
    """Entry point for console_scripts (rocks0tool)."""
    app()

if __name__ == "__main__":
    app()
