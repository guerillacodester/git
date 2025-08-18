import platform, shutil
from rich.table import Table
from datetime import datetime

class EnvCheckPlugin:
    name = "env.check"

    def run(self, ctx):
        checks = {
            "python": platform.python_version(),
            "git": shutil.which("git"),
            "project_root": str(ctx["project_root"].resolve()),
        }
        table = Table(title="Environment Check")
        table.add_column("Check")
        table.add_column("Result")
        for k, v in checks.items():
            table.add_row(k, str(v))
        ctx["console"].print(table)
        ctx["log"].info(f"Environment check passed at {datetime.now()}")

PLUGIN = EnvCheckPlugin()
