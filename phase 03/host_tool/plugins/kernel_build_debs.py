import json, os, shutil, subprocess, time
from pathlib import Path

class KernelBuildDebsPlugin:
    name = "kernel.build.debs"

    def _load_build_mode(self, project_root: Path) -> bool:
        env = os.getenv("ROCKS0_DRY_RUN")
        if env is not None:
            return env == "1"
        f = project_root / "state" / "build_mode.json"
        if f.exists():
            try: return bool(json.loads(f.read_text()).get("dry_run", True))
            except Exception: return True
        return True

    def _detect_strategy(self, kernel_dir: Path) -> str:
        return "bsp" if (kernel_dir / ".src").exists() or (kernel_dir / "bsp").exists() else "upstream"

    def run(self, ctx):
        console, log = ctx.get("console"), ctx.get("log")
        project_root = Path(ctx["project_root"])
        ws = project_root / "workspace"
        kernel_dir = ws / "kernel"
        artifacts = ws / "artifacts"
        artifacts.mkdir(parents=True, exist_ok=True)

        dry = self._load_build_mode(project_root)
        strat = self._detect_strategy(kernel_dir)
        t0 = time.time()

        cmds = [["make", f"-j{max(1,(os.cpu_count() or 1))}", "bindeb-pkg"]] if strat == "upstream" else [["./bsp","linux","stable"]]

        if dry:
            if console:
                console.print(f"[yellow]kernel.build.debs (dry-run): strategy={strat}[/yellow]")
                for c in cmds: console.print("  " + " ".join(c))
            code = 0; produced = []
        else:
            produced = []
            for c in cmds: subprocess.run(c, cwd=kernel_dir, check=True)
            for p in (kernel_dir.parent).rglob("*.deb"):
                dest = artifacts / p.name
                try:
                    shutil.copy2(p, dest)
                    produced.append(str(dest.relative_to(project_root)))
                except Exception as e:
                    if log: log.error(f"copy artifact {p} failed: {e}")
            code = 0

        t1 = time.time()
        state = {
            "dry_run": dry,
            "strategy": strat,
            "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t0)),
            "ended_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t1)),
            "duration_sec": round(t1-t0, 2),
            "exit_code": code,
            "artifacts": produced,
        }
        (project_root / "state").mkdir(parents=True, exist_ok=True)
        (project_root / "state" / "build.json").write_text(json.dumps(state, indent=2))

        if dry:
            if log: log.info(f"kernel.build.debs (dry-run) strategy={strat}")
        else:
            if console: console.print(f"[green]kernel.build.debs: collected {len(produced)} artifacts -> {artifacts}[/green]")
            if log: log.info(f"kernel.build.debs: artifacts={len(produced)}")

PLUGIN = KernelBuildDebsPlugin()
