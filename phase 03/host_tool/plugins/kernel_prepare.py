import json, os, shutil, time
from pathlib import Path
from rich.table import Table

class KernelPreparePlugin:
    name = "kernel.prepare"
    REQUIRED = ["git","make","gcc-aarch64-linux-gnu","bc","bison","flex","dtc","xz","file","tar","cpio","kmod"]

    def run(self, ctx):
        console, log = ctx.get("console"), ctx.get("log")
        project_root = Path(ctx["project_root"])
        tolerant = os.getenv("ROCKS0_TOLERANT","0") == "1"

        checks = {b: shutil.which(b) is not None for b in self.REQUIRED}
        usage = shutil.disk_usage(project_root)
        gb_free = round(usage.free/(1024**3), 2)
        checks["disk_free_gb>=15"] = gb_free >= 15.0
        ok = all(checks.values())

        if console:
            table = Table(title="Kernel Prepare")
            table.add_column("Check"); table.add_column("Result")
            for k,v in checks.items(): table.add_row(k, "OK" if v else "MISSING")
            table.add_row("project_root", str(project_root))
            table.add_row("disk_free_gb", str(gb_free))
            console.print(table)

        recommend = []
        if not ok:
            recommend += [
                "sudo apt-get update",
                "sudo apt-get install -y gcc-aarch64-linux-gnu bc bison flex libssl-dev libelf-dev "
                "kmod cpio tar xz-utils file build-essential device-tree-compiler git make"
            ]

        state = {
            "checks": checks,
            "disk_gb_free": gb_free,
            "ok": ok,
            "recommend": recommend,
            "prepared_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        (project_root / "state").mkdir(parents=True, exist_ok=True)
        (project_root / "state" / "prepare.json").write_text(json.dumps(state, indent=2))

        if log: log.info(f"kernel.prepare: ok={ok} free_gb={gb_free}")
        if not ok and not tolerant and console:
            console.print("[red]kernel.prepare: prerequisites missing. See recommendations.[/red]")

PLUGIN = KernelPreparePlugin()
