# host_tool/plugins/kernel_prepare.py
import json
import os
import shutil
import time
from pathlib import Path
from shutil import which
from rich.table import Table


class KernelPreparePlugin:
    name = "kernel.prepare"

    # Groups of acceptable binary names; any one found == OK
    REQUIRED_GROUPS = [
        ("git", ["git"]),
        ("make", ["make"]),
        ("gcc-aarch64", ["aarch64-linux-gnu-gcc", "gcc-aarch64-linux-gnu"]),
        ("bc", ["bc"]),
        ("bison", ["bison"]),
        ("flex", ["flex"]),
        ("dtc", ["dtc"]),
        ("xz", ["xz"]),
        ("file", ["file"]),
        ("tar", ["tar"]),
        ("cpio", ["cpio"]),
        ("kmod", ["kmod"]),
    ]

    def _detect_pm(self) -> str:
        """Detect a reasonable package manager for suggestions."""
        if which("apt-get"):
            return "apt-get"
        if which("dnf"):
            return "dnf"
        if which("pacman"):
            return "pacman"
        if which("zypper"):
            return "zypper"
        return "apt-get"  # sensible default for suggestions

    def _suggestions(self, pm: str) -> list[str]:
        """Return installation suggestions tailored to the detected PM."""
        # Base package set (Debian/Ubuntu names). Other PMs get best-effort equivalents.
        deb_pkgs = (
            "gcc-aarch64-linux-gnu device-tree-compiler libssl-dev libelf-dev "
            "bc bison flex kmod cpio tar xz-utils file git make"
        )
        if pm == "apt-get":
            return [
                "sudo apt-get update",
                f"sudo apt-get install -y {deb_pkgs}",
            ]
        if pm == "dnf":
            # Rough Fedora/RHEL equivalents
            dnf_pkgs = (
                "gcc-aarch64-linux-gnu dtc openssl-devel elfutils-libelf-devel "
                "bc bison flex kmod cpio tar xz file git make"
            )
            return [f"sudo dnf install -y {dnf_pkgs}"]
        if pm == "pacman":
            pacman_pkgs = (
                "aarch64-linux-gnu-gcc dtc openssl libelf bc bison flex kmod cpio tar xz file git make"
            )
            return [f"sudo pacman -S --needed {pacman_pkgs}"]
        if pm == "zypper":
            zypper_pkgs = (
                "cross-aarch64-gcc dtc libopenssl-devel libelf-devel "
                "bc bison flex kmod cpio tar xz file git make"
            )
            return [f"sudo zypper install -y {zypper_pkgs}"]
        # Fallback to apt style if unknown
        return [
            "sudo apt-get update",
            f"sudo apt-get install -y {deb_pkgs}",
        ]

    def run(self, ctx):
        console, log = ctx.get("console"), ctx.get("log")
        project_root = Path(ctx["project_root"])
        tolerant = os.getenv("ROCKS0_TOLERANT", "0") == "1"

        # Build checks dict (True if any alias in each group is present)
        checks: dict[str, bool] = {}
        for label, names in self.REQUIRED_GROUPS:
            checks[label] = any(which(n) is not None for n in names)

        usage = shutil.disk_usage(project_root)
        gb_free = round(usage.free / (1024**3), 2)
        checks["disk_free_gb>=15"] = gb_free >= 15.0

        ok = all(checks.values())

        # Pretty table
        if console:
            table = Table(title="Kernel Prepare")
            table.add_column("Check")
            table.add_column("Result")
            for k, v in checks.items():
                table.add_row(k, "OK" if v else "MISSING")
            table.add_row("project_root", str(project_root))
            table.add_row("disk_free_gb", str(gb_free))
            console.print(table)

        pm = self._detect_pm()
        recommend = [] if ok else self._suggestions(pm)

        # Persist state
        state = {
            "checks": checks,
            "disk_gb_free": gb_free,
            "ok": ok,
            "recommend": recommend,
            "prepared_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
        (project_root / "state").mkdir(parents=True, exist_ok=True)
        (project_root / "state" / "prepare.json").write_text(json.dumps(state, indent=2))

        if log:
            log.info(f"kernel.prepare: ok={ok} free_gb={gb_free}")

        # Enforce hard failure unless tolerant mode is set
        if not ok and not tolerant:
            if console and recommend:
                console.print("[red]kernel.prepare: prerequisites missing.[/red]")
                console.print("[yellow]Suggestions:[/yellow]")
                for line in recommend:
                    console.print(f"  {line}")
            raise RuntimeError("kernel.prepare: prerequisites missing")

        # If tolerant, just inform
        if not ok and tolerant and console:
            console.print("[yellow]kernel.prepare: continuing despite missing prerequisites (tolerant mode).[/yellow]")


PLUGIN = KernelPreparePlugin()
