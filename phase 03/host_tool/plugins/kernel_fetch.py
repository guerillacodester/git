# host_tool/plugins/kernel_fetch.py
import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Optional


# -----------------------------
# helpers
# -----------------------------
def _load_build_mode(project_root: Path) -> bool:
    """
    Decide dry-run (True/False).

    Precedence:
      1) Env ROCKS0_DRY_RUN = 1/true/yes/on -> True
         = 0/false/no/off      -> False
      2) state/build_mode.json {"dry_run": <bool>}
      3) DEFAULT: False (real mode)
    """
    env = os.getenv("ROCKS0_DRY_RUN")
    if env is not None:
        v = env.strip().lower()
        if v in ("1", "true", "yes", "on"):
            return True
        if v in ("0", "false", "no", "off"):
            return False
    f = project_root / "state" / "build_mode.json"
    if f.exists():
        try:
            data = json.loads(f.read_text())
            return bool(data.get("dry_run", False))
        except Exception:
            # malformed -> be safe but useful: real mode
            return False
    return False


def _is_git_repo(path: Path) -> bool:
    try:
        subprocess.run(
            ["git", "-C", str(path), "rev-parse", "--git-dir"],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return True
    except subprocess.CalledProcessError:
        return False


def _normalize_to_https(url: str) -> str:
    """
    Convert git@github.com:owner/repo(.git) -> https://github.com/owner/repo.git
    Leave other https URLs as-is. Do not invent/modify further.
    """
    url = (url or "").strip()
    if url.startswith("git@github.com:"):
        owner_repo = url.split(":", 1)[1]
        if not owner_repo.endswith(".git"):
            owner_repo += ".git"
        return f"https://github.com/{owner_repo}"
    return url


def _inject_token_if_any(url: str) -> str:
    """
    If ROCKS0_GITHUB_TOKEN is set and URL is https://github.com/..., inject token:
      https://<token>@github.com/owner/repo.git
    """
    token = os.getenv("ROCKS0_GITHUB_TOKEN", "").strip()
    if token and url.startswith("https://github.com/"):
        return url.replace("https://", f"https://{token}@")
    return url


def _mask_url(url: str) -> str:
    """Hide any injected token in URLs for state/log visibility."""
    if "://"+os.getenv("ROCKS0_GITHUB_TOKEN", "").strip()+"@" in url:
        return url.replace(os.getenv("ROCKS0_GITHUB_TOKEN", "").strip(), "***")
    # generic mask if url looks like scheme://user@host
    if "://" in url and "@" in url.split("://", 1)[1]:
        prefix, rest = url.split("://", 1)
        userhost = rest.split("@", 1)
        if len(userhost) == 2:
            return f"{prefix}://***@{userhost[1]}"
    return url


def _git_env_noninteractive() -> dict:
    env = dict(os.environ)
    env["GIT_TERMINAL_PROMPT"] = "0"  # never prompt in non-TTY runs
    return env


def _ensure_clean_or_valid_repo(kernel_dir: Path) -> None:
    """
    Ensure target path is suitable for cloning:
      - If it does not exist  -> OK
      - If it's a valid repo  -> OK
      - If it exists but is NOT a repo (incl. empty dir) -> remove it
    This prevents 'destination path exists' clone failures.
    """
    if kernel_dir.exists() and not _is_git_repo(kernel_dir):
        shutil.rmtree(kernel_dir, ignore_errors=True)


def _remove_non_origin_remotes(kernel_dir: Path, env: dict, logf) -> None:
    """Delete all remotes except 'origin' to avoid cross-talk."""
    try:
        remotes = subprocess.check_output(
            ["git", "-C", str(kernel_dir), "remote"], text=True, env=env
        ).split()
        for r in remotes:
            if r != "origin":
                subprocess.run(
                    ["git", "-C", str(kernel_dir), "remote", "remove", r],
                    check=True,
                    env=env,
                    stdout=logf,
                    stderr=logf,
                )
    except subprocess.CalledProcessError:
        pass


def _ensure_origin_remote(kernel_dir: Path, repo_url: str, env: dict, logf) -> None:
    """Make sure 'origin' exists and points at repo_url."""
    remotes = []
    try:
        remotes = subprocess.check_output(
            ["git", "-C", str(kernel_dir), "remote"], text=True, env=env
        ).split()
    except subprocess.CalledProcessError:
        pass

    if "origin" not in remotes:
        subprocess.run(
            ["git", "-C", str(kernel_dir), "remote", "add", "origin", repo_url],
            check=True,
            env=env,
            stdout=logf,
            stderr=logf,
        )
    else:
        try:
            current = subprocess.check_output(
                ["git", "-C", str(kernel_dir), "remote", "get-url", "origin"],
                text=True,
                env=env,
            ).strip()
        except subprocess.CalledProcessError:
            current = None
        if current != repo_url:
            subprocess.run(
                ["git", "-C", str(kernel_dir), "remote", "set-url", "origin", repo_url],
                check=True,
                env=env,
                stdout=logf,
                stderr=logf,
            )


def _git_clone_or_fetch(kernel_dir: Path, repo_url: str, checkout: Optional[str], logf) -> bool:
    """
    Ensure kernel_dir is a valid repo. Clone if missing; fetch if present.
    Only operate on 'origin' and remove any other remotes.
    If checkout is provided, try to checkout that tag/branch; otherwise leave default branch.
    Returns True on success, False on auth/network failure.
    """
    env = _git_env_noninteractive()
    try:
        if _is_git_repo(kernel_dir):
            _ensure_origin_remote(kernel_dir, repo_url, env, logf)
            _remove_non_origin_remotes(kernel_dir, env, logf)
            subprocess.run(
                ["git", "-C", str(kernel_dir), "fetch", "-p", "--tags", "origin"],
                check=True,
                env=env,
                stdout=logf,
                stderr=logf,
            )
        else:
            subprocess.run(
                [
                    "git",
                    "clone",
                    "--recurse-submodules",
                    "--depth=1",
                    "--no-single-branch",
                    repo_url,
                    str(kernel_dir),
                ],
                check=True,
                env=env,
                stdout=logf,
                stderr=logf,
            )
            _ensure_origin_remote(kernel_dir, repo_url, env, logf)
            _remove_non_origin_remotes(kernel_dir, env, logf)
            subprocess.run(
                ["git", "-C", str(kernel_dir), "fetch", "--tags", "origin"],
                check=True,
                env=env,
                stdout=logf,
                stderr=logf,
            )

        if checkout:
            subprocess.run(
                ["git", "-C", str(kernel_dir), "checkout", checkout],
                check=True,
                env=env,
                stdout=logf,
                stderr=logf,
            )

        return True
    except subprocess.CalledProcessError:
        return False


def _which(name: str) -> bool:
    from shutil import which
    return which(name) is not None


def _merge_move_dir(src: Path, dst: Path) -> None:
    """Move contents of src into dst, merging if needed; then remove src."""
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
        shutil.rmtree(src, ignore_errors=True)


def _try_tarball_fallback(kernel_dir: Path, https_repo: str, checkout: Optional[str], logf) -> bool:
    """
    Fallback for public GitHub repositories: download a tarball and extract.
    Attempts tag tarball first (if checkout is provided), then branch tarball.
    Requires: curl, tar.
    """
    if not (_which("curl") and _which("tar")):
        return False
    if not https_repo.startswith("https://github.com/"):
        return False
    if not checkout:
        return False

    owner_repo = https_repo[len("https://github.com/"):].removesuffix(".git")
    urls = [
        f"https://github.com/{owner_repo}/archive/refs/tags/{checkout}.tar.gz",
        f"https://github.com/{owner_repo}/archive/refs/heads/{checkout}.tar.gz",
    ]

    kernel_dir.mkdir(parents=True, exist_ok=True)
    tar_path = kernel_dir.parent / f"{checkout}.tar.gz"

    for url in urls:
        # curl
        if subprocess.call(["curl", "-fL", "-o", str(tar_path), url], stdout=logf, stderr=logf) != 0:
            continue
        try:
            subprocess.run(
                ["tar", "-xzf", str(tar_path), "-C", str(kernel_dir.parent)],
                check=True,
                stdout=logf,
                stderr=logf,
            )
            extracted = None
            for p in kernel_dir.parent.iterdir():
                if p.is_dir() and p.name.startswith(owner_repo.split("/")[-1] + "-"):
                    extracted = p
                    break
            if extracted:
                _merge_move_dir(extracted, kernel_dir)
                tar_path.unlink(missing_ok=True)
                return True
        except subprocess.CalledProcessError:
            pass

    try:
        tar_path.unlink(missing_ok=True)
    except Exception:
        pass
    return False


# -----------------------------
# plugin
# -----------------------------
class KernelFetchPlugin:
    name = "kernel.fetch"

    def run(self, ctx):
        console = ctx.get("console")
        log = ctx.get("log")
        cfg = ctx["config"]

        project_root = Path(ctx["project_root"])
        logs_dir = project_root / "logs"
        state_dir = project_root / "state"
        ws = project_root / "workspace"
        kernel_dir = ws / "kernel"
        logs_dir.mkdir(parents=True, exist_ok=True)
        state_dir.mkdir(parents=True, exist_ok=True)
        # ensure ONLY the parent exists; do NOT pre-create kernel_dir before clone
        ws.mkdir(parents=True, exist_ok=True)

        dry = _load_build_mode(project_root)

        raw_repo = cfg.get("git_repo", "")
        repo = _normalize_to_https(raw_repo)
        repo_with_token = _inject_token_if_any(repo)
        masked_repo_for_state = _mask_url(repo_with_token) if repo_with_token != repo else repo
        checkout: Optional[str] = cfg.get("kernel_tag")  # may be None — that’s fine

        # Prepare a dedicated fetch log file
        ts = time.strftime("%Y%m%d_%H%M%S", time.gmtime())
        fetch_log = logs_dir / f"fetch_{ts}.log"

        # Write initial state immediately so there's always a file
        state = {
            "remote_url": masked_repo_for_state,
            "checkout": checkout,
            "commit": None,
            "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "dry_run": dry,
            "status": "running",
            "log_file": str(fetch_log.relative_to(project_root)),
            "error": None,
        }
        (state_dir / "kernel.json").write_text(json.dumps(state, indent=2))

        if dry:
            # Simulate presence so later steps won't choke
            (kernel_dir / ".git").mkdir(parents=True, exist_ok=True)
            state["commit"] = "SIMULATED"
            state["status"] = "ready"
            (state_dir / "kernel.json").write_text(json.dumps(state, indent=2))
            if console:
                console.print("[yellow]kernel.fetch (dry-run): simulated checkout[/yellow]")
            if log:
                log.info("kernel.fetch (dry-run)")
            return

        _ensure_clean_or_valid_repo(kernel_dir)

        ok = False
        try:
            with open(fetch_log, "a", buffering=1) as logf:
                # First try token-injected (if any), then plain https
                for candidate in (repo_with_token, repo):
                    if candidate and _git_clone_or_fetch(kernel_dir, candidate, checkout, logf):
                        ok = True
                        break

                # If a specific checkout was requested and clone failed, try tarball fallback
                if not ok and checkout:
                    ok = _try_tarball_fallback(kernel_dir, repo, checkout, logf)
        except Exception:
            ok = False
            # fall through to failure

        if not ok:
            state["status"] = "failed"
            state["error"] = "fetch/clone failed (auth/network?)"
            (state_dir / "kernel.json").write_text(json.dumps(state, indent=2))
            if console:
                console.print(
                    "[red]kernel.fetch: unable to fetch sources. "
                    "If this is a private repo, set ROCKS0_GITHUB_TOKEN.[/red]"
                )
            raise RuntimeError("kernel.fetch failed")

        # If we used git, capture commit
        if _is_git_repo(kernel_dir):
            try:
                commit = subprocess.check_output(
                    ["git", "-C", str(kernel_dir), "rev-parse", "HEAD"],
                    text=True,
                ).strip()
                state["commit"] = commit
            except subprocess.CalledProcessError:
                pass

        state["status"] = "ready"
        (state_dir / "kernel.json").write_text(json.dumps(state, indent=2))

        if console:
            human_co = checkout or "(default branch)"
            co = (state.get("commit") or "")[:8] or "—"
            console.print(f"[green]kernel.fetch: checked out {human_co} @ {co}[/green]")
        if log:
            log.info(f"kernel.fetch: checkout={checkout} commit={(state.get('commit') or '')[:12]}")


PLUGIN = KernelFetchPlugin()
