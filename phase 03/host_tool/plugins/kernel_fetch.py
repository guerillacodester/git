import json, os, subprocess, time
from pathlib import Path

def _load_build_mode(project_root: Path) -> bool:
    env = os.getenv("ROCKS0_DRY_RUN")
    if env is not None:
        v = env.strip().lower()
        if v in ("1","true","yes","on"):  return True
        if v in ("0","false","no","off"): return False
        return True
    f = project_root / "state" / "build_mode.json"
    if f.exists():
        try:
            data = json.loads(f.read_text())
            return bool(data.get("dry_run", True))
        except Exception:
            return True
    return True

def _is_git_repo(path: Path) -> bool:
    try:
        subprocess.run(["git","-C",str(path),"rev-parse","--git-dir"],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return True
    except subprocess.CalledProcessError:
        return False

def _normalize_to_https(url: str) -> str:
    url = url.strip()
    if url.startswith("git@github.com:"):
        owner_repo = url.split(":",1)[1]
        if not owner_repo.endswith(".git"):
            owner_repo += ".git"
        return f"https://github.com/{owner_repo}"
    return url

def _inject_token_if_any(url: str) -> str:
    token = os.getenv("ROCKS0_GITHUB_TOKEN","").strip()
    if token and url.startswith("https://github.com/"):
        return url.replace("https://", f"https://{token}@")
    return url

def _git_env_noninteractive() -> dict:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"
    return env

def _ensure_clean_or_valid_repo(kernel_dir: Path):
    if (kernel_dir / ".git").exists() and not _is_git_repo(kernel_dir):
        import shutil
        shutil.rmtree(kernel_dir)
        kernel_dir.mkdir(parents=True, exist_ok=True)

def _git_clone_or_fetch(kernel_dir: Path, repo_url: str, checkout: str) -> bool:
    env = _git_env_noninteractive()
    try:
        if _is_git_repo(kernel_dir):
            try:
                current = subprocess.check_output(
                    ["git","-C",str(kernel_dir),"remote","get-url","origin"],
                    text=True, env=env).strip()
            except subprocess.CalledProcessError:
                current = None
            if current != repo_url:
                subprocess.run(["git","-C",str(kernel_dir),"remote","set-url","origin",repo_url],
                               check=True, env=env)
            subprocess.run(["git","-C",str(kernel_dir),"fetch","--all","-p","--tags"],
                           check=True, env=env)
        else:
            subprocess.run(["git","clone","--recurse-submodules","--depth=1","--no-single-branch",
                            repo_url, str(kernel_dir)], check=True, env=env)
            subprocess.run(["git","-C",str(kernel_dir),"fetch","--tags"], check=True, env=env)
        subprocess.run(["git","-C",str(kernel_dir),"checkout",checkout], check=True, env=env)
        return True
    except subprocess.CalledProcessError:
        return False

def _which(name: str) -> bool:
    from shutil import which
    return which(name) is not None

def _merge_move_dir(src: Path, dst: Path):
    import shutil
    dst.mkdir(parents=True, exist_ok=True)
    for item in src.iterdir():
        target = dst / item.name
        if item.is_dir():
            _merge_move_dir(item, target)
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.exists():
                target.unlink()
            shutil.move(str(item), str(target))
    try:
        src.rmdir()
    except OSError:
        import shutil as _sh
        _sh.rmtree(src, ignore_errors=True)

def _try_tarball_fallback(kernel_dir: Path, https_repo: str, checkout: str) -> bool:
    # Requires curl+tar; public GitHub only.
    if not (_which("curl") and _which("tar")): return False
    if not https_repo.startswith("https://github.com/"): return False
    owner_repo = https_repo[len("https://github.com/"):].removesuffix(".git")
    tag_url    = f"https://github.com/{owner_repo}/archive/refs/tags/{checkout}.tar.gz"
    branch_url = f"https://github.com/{owner_repo}/archive/refs/heads/{checkout}.tar.gz"

    kernel_dir.mkdir(parents=True, exist_ok=True)
    tar_path = kernel_dir.parent / f"{checkout}.tar.gz"
    for url in (tag_url, branch_url):
        if subprocess.call(["curl","-fL","-o",str(tar_path), url]) != 0:
            continue
        try:
            subprocess.run(["tar","-xzf",str(tar_path),"-C",str(kernel_dir.parent)], check=True)
            extracted = None
            for p in kernel_dir.parent.iterdir():
                if p.is_dir() and p.name.startswith(owner_repo.split("/")[-1] + "-"):
                    extracted = p; break
            if extracted:
                _merge_move_dir(extracted, kernel_dir)
                tar_path.unlink(missing_ok=True)
                return True
        except subprocess.CalledProcessError:
            pass
    try: tar_path.unlink(missing_ok=True)
    except Exception: pass
    return False

class KernelFetchPlugin:
    name = "kernel.fetch"
    def run(self, ctx):
        console = ctx.get("console"); log = ctx.get("log"); cfg = ctx["config"]
        project_root = Path(ctx["project_root"])
        ws = project_root / "workspace"; kernel_dir = ws / "kernel"
        ws.mkdir(parents=True, exist_ok=True); kernel_dir.mkdir(parents=True, exist_ok=True)

        dry = _load_build_mode(project_root)
        raw_repo = cfg.get("git_repo",""); checkout = cfg.get("kernel_tag","main")

        https_repo = _normalize_to_https(raw_repo)
        https_repo_with_token = _inject_token_if_any(https_repo)

        state = {
            "remote_url": https_repo,
            "checkout": checkout,
            "commit": None,
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "dry_run": dry,
        }

        if dry:
            (kernel_dir / ".git").mkdir(parents=True, exist_ok=True)
            state["commit"] = "SIMULATED"
            if console: console.print("[yellow]kernel.fetch (dry-run): simulated checkout[/yellow]")
        else:
            _ensure_clean_or_valid_repo(kernel_dir)
            clone_ok = False
            for candidate in (https_repo_with_token, https_repo):
                if candidate and _git_clone_or_fetch(kernel_dir, candidate, checkout):
                    clone_ok = True; break
            if not clone_ok:
                if _try_tarball_fallback(kernel_dir, https_repo, checkout):
                    clone_ok = True
            if not clone_ok:
                if console:
                    console.print("[red]kernel.fetch: unable to fetch sources. "
                                  "If private, set ROCKS0_GITHUB_TOKEN.[/red]")
                raise RuntimeError("kernel.fetch failed")
            if _is_git_repo(kernel_dir):
                try:
                    commit = subprocess.check_output(
                        ["git","-C",str(kernel_dir),"rev-parse","HEAD"], text=True).strip()
                    state["commit"] = commit
                    if console: console.print(f"[green]kernel.fetch: checked out {checkout} @ {commit[:8]}[/green]")
                    if log: log.info(f"kernel.fetch: checkout={checkout} commit={commit}")
                except subprocess.CalledProcessError:
                    pass

        (project_root / "state").mkdir(parents=True, exist_ok=True)
        (project_root / "state" / "kernel.json").write_text(json.dumps(state, indent=2))

PLUGIN = KernelFetchPlugin()
