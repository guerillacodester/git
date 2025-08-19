
# 🪨 `rocktool` — Phase 03 README (Beginner → Production‑grade)

This document is **novice‑friendly** and **production‑grade**. It explains *what to do*, *why you’re doing it*, and the *expected outcomes*. It also includes troubleshooting, cleanup, and both ways to run the tool (**`rocktool` CLI** and **`python -m`**).

> **Quick rule:** Always run inside your project’s virtual environment *(you should see `(.venv)` in the prompt)*.

---

## ⚡ TL;DR Quick Start

```bash
cd "$HOME/radxa/radxatool/phase 03"
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
pytest -q   # ✅ all tests should pass

# Small “real” fetch (fast):
rocktool init --project ROCKS0-TEST --kernel-tag "" --git https://github.com/octocat/Hello-World.git
echo '{"dry_run": false}' > projects/ROCKS0-TEST/state/build_mode.json
rm -rf projects/ROCKS0-TEST/workspace/kernel
rocktool run -p ROCKS0-TEST -P kernel.fetch

# Medium demo (real fetch, fast prepare/build in dry-run):
rocktool init --project ROCKS0-MEDIUM --kernel-tag "" --git https://github.com/git/git.git
echo '{"dry_run": false}' > projects/ROCKS0-MEDIUM/state/build_mode.json
rm -rf projects/ROCKS0-MEDIUM/workspace/kernel
rocktool run -p ROCKS0-MEDIUM -P kernel.fetch
echo '{"dry_run": true}' > projects/ROCKS0-MEDIUM/state/build_mode.json
rocktool run -p ROCKS0-MEDIUM -P kernel.prepare -P kernel.build.debs
```

**Expected:** tests pass; fetch succeeds; state files and logs are generated.

---

## 0) 📂 Directory & Environment Prerequisites

**Why:** Paths and dependencies must resolve correctly.

```bash
cd "$HOME/radxa/radxatool/phase 03"
python3 -m venv .venv
source .venv/bin/activate
which python && python -V
```
✅ *Expected:* your prompt shows `(.venv)` and `which python` points to `…/phase 03/.venv/bin/python`.

---

## 1) 🛠️ What the Setup Script (`setup.sh`) Does

**Purpose:** One‑shot bootstrap for a **clean, repeatable** dev environment. Common actions:
1. Create & activate venv
2. Upgrade `pip`
3. Install dependencies from `requirements.txt`
4. Install your package **editable** (`pip install -e .`)
5. Run unit tests (e.g., `pytest -q`)

**Use it when:** first setup, after dependency changes, or to ensure novices don’t miss steps.

**Manual equivalent (if not using `setup.sh`):**
```bash
pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
pytest -q
```
✅ *Expected:* Dependencies installed, console script created, tests pass.

---

## 2) ⚙️ Configuration Files

### 2.1 `pyproject.toml` (build & CLI entry point)

- Declares build backend and project metadata
- **Defines the CLI name** via `[project.scripts]`

Typical excerpt:
```toml
[build-system]
requires = ["setuptools", "wheel"]
build-backend = "setuptools.build_meta"

[project]
name = "rocks0-kernel-mvp-ui"
version = "0.1.0"
requires-python = ">=3.10"

[project.scripts]
rocktool = "host_tool.main:app"  # Typer app callable, produces the `rocktool` command
```

🧭 **Edit when:** renaming CLI, changing the app callable, Python version, or project name.  
♻️ **Reinstall editable after edits:** `pip install -e .`

### 2.2 `setup.cfg` (tooling defaults)

Centralized config for pytest, linters, formatters, etc. Example:
```ini
[tool:pytest]
addopts = -q
testpaths = tests

[flake8]
max-line-length = 100
ignore = E203,W503
```
🧭 **Edit when:** changing test discovery, lint rules, etc.

> ℹ️ Note: **`pyproject.toml`** is TOML, not YAML. There is *no* `pyproject.yaml`.

---

## 3) 🚀 Two Ways to Run the Tool

Both forms execute the same Typer app.

### A) Preferred: Console Script
```bash
rocktool <subcommand> [options]
```
**Example:**
```bash
rocktool run -p "MYPROJECT" -P kernel.fetch
```

### B) Alternative: Python Module
```bash
python -m host_tool.main <subcommand> [options]
```
**Example:**
```bash
python -m host_tool.main run -p "MYPROJECT" -P kernel.fetch
```

---

## 4) 🧱 Project Layout (after `init`)

```
projects/
  <PROJECT>/
    logs/         # per-session and per-step logs (e.g., fetch_*.log)
    state/        # JSON state files: kernel.json, prepare.json, build.json, build_mode.json
    workspace/    # working directory (e.g., kernel sources, artifacts)
```

---

## 5) 🧪 Tests (All / File / Function / Pattern)

Run inside `.venv`:

```bash
pytest -q                        # all tests
pytest -v                        # verbose
pytest -q tests/test_kernel_plugins.py
pytest -q tests/test_kernel_plugins.py::test_kernel_fetch
pytest -q -k kernel_fetch        # keyword match
```
✅ *Expected:* chosen tests pass.

---

## 6) 📥 `init` — Create a Project

Creates `projects/<PROJECT>/` with `logs/`, `state/`, `workspace/` and `project.yaml`.

**Console:**
```bash
rocktool init   --project "MYPROJECT"   --kernel-tag "6.1.68-20-stable"   --git "https://github.com/radxa/kernel.git"
```

**Module:**
```bash
python -m host_tool.main init   --project "MYPROJECT"   --kernel-tag "6.1.68-20-stable"   --git "https://github.com/radxa/kernel.git"
```
✅ *Expected:* Rich panel confirms project root and config path.

---

## 7) 🧭 Dry‑run vs Real Runs

**Why:** Dry‑run is fast and safe; Real performs network/compute work.

**Precedence (high → low):**
1. Env var `ROCKS0_DRY_RUN` = `1/true/yes/on` or `0/false/no/off`
2. File `projects/<PROJECT>/state/build_mode.json` → `{"dry_run": true|false}`
3. Default: `false` (Real)

### Set Dry‑run (simulate, no heavy work)
```bash
echo '{"dry_run": true}' > "projects/MYPROJECT/state/build_mode.json"
```

### Set Real (actual clone/build)
```bash
echo '{"dry_run": false}' > "projects/MYPROJECT/state/build_mode.json"
```

---

## 8) 👶 Novice Flow Examples

### 8.1 Tiny repo — fast, “real” fetch
```bash
rocktool init --project ROCKS0-TEST --kernel-tag "" --git https://github.com/octocat/Hello-World.git
echo '{"dry_run": false}' > projects/ROCKS0-TEST/state/build_mode.json
rm -rf projects/ROCKS0-TEST/workspace/kernel
rocktool run -p ROCKS0-TEST -P kernel.fetch
```
**Verify:**
```bash
ls -la projects/ROCKS0-TEST/workspace/kernel/.git
git -C projects/ROCKS0-TEST/workspace/kernel remote -v
git -C projects/ROCKS0-TEST/workspace/kernel rev-parse --short HEAD
```
✅ *Expected:* `.git/` exists; `kernel.json` shows `"status":"ready"` and a commit SHA.

---

### 8.2 Medium repo — real fetch + dry‑run prepare/build
```bash
rocktool init --project ROCKS0-MEDIUM --kernel-tag "" --git https://github.com/git/git.git
echo '{"dry_run": false}' > projects/ROCKS0-MEDIUM/state/build_mode.json
rm -rf projects/ROCKS0-MEDIUM/workspace/kernel
rocktool run -p ROCKS0-MEDIUM -P kernel.fetch

echo '{"dry_run": true}' > projects/ROCKS0-MEDIUM/state/build_mode.json
rocktool run -p ROCKS0-MEDIUM -P kernel.prepare -P kernel.build.debs
```
✅ *Expected:* real clone completes; prepare/build simulate quickly.

---

### 8.3 Kernel repo (tagged) — full chain (heavy)
```bash
rocktool init --project ROCKS0-KERNEL-MVP-UI-0818-PHASE3               --kernel-tag 6.1.68-20-stable               --git https://github.com/radxa/kernel.git

echo '{"dry_run": false}' > projects/ROCKS0-KERNEL-MVP-UI-0818-PHASE3/state/build_mode.json
rm -rf projects/ROCKS0-KERNEL-MVP-UI-0818-PHASE3/workspace/kernel
rocktool run -p ROCKS0-KERNEL-MVP-UI-0818-PHASE3 -P kernel.fetch

# Heavy (optional):
rocktool run -p ROCKS0-KERNEL-MVP-UI-0818-PHASE3 -P kernel.prepare -P kernel.build.debs
```
✅ *Expected:* long build; artifacts may appear under `workspace/artifacts/` depending on strategy.

---

## 9) 📄 State & Logs — What to Look For

- `projects/<PROJECT>/state/kernel.json`
  - `status`: `running | ready | failed`
  - `commit`: SHA if git succeeded
  - `log_file`: path under `projects/<PROJECT>/logs/…`
- `projects/<PROJECT>/logs/fetch_*.log` → detailed clone/fetch output

**Tail the recorded fetch log:**
```bash
python - <<'PY'
import json, pathlib
proj = "ROCKS0-MEDIUM"  # change
base = pathlib.Path("projects")/proj
j = json.load(open(base/"state"/"kernel.json"))
print("kernel.json:", j)
p = base/j["log_file"]
print("
-- fetch log (tail) --
" + "
".join(p.read_text().splitlines()[-120:]))
PY
```

---

## 10) 🧹 Cleanup & Reset

- **Full project reset** *(state + logs + workspace)*
  ```bash
  rm -rf "projects/<PROJECT>"
  ```
- **Workspace only** *(keep history)*
  ```bash
  rm -rf "projects/<PROJECT>/workspace"
  ```
- **All projects (destructive)**
  ```bash
  rm -rf projects/*
  ```
- **Recreate venv**
  ```bash
  deactivate 2>/dev/null || true
  rm -rf .venv
  python3 -m venv .venv && source .venv/bin/activate
  pip install -r requirements.txt && pip install -e .
  ```

---

## 11) 🧯 Troubleshooting

- ❌ **`ModuleNotFoundError: typer/pytest`**  
  ➜ You’re not in venv.
  ```bash
  cd "$HOME/radxa/radxatool/phase 03"
  source .venv/bin/activate
  pip install -r requirements.txt && pip install -e .
  ```

- ❌ **Fetch hangs / no progress / `status: running`**  
  ➜ Try a tiny repo first to validate networking. Then try the target repo again.
  ```bash
  rocktool init --project ROCKS0-TEST --kernel-tag "" --git https://github.com/octocat/Hello-World.git
  echo '{"dry_run": false}' > projects/ROCKS0-TEST/state/build_mode.json
  rm -rf projects/ROCKS0-TEST/workspace/kernel
  rocktool run -p ROCKS0-TEST -P kernel.fetch
  ```
  💡 For deep git diagnostics:
  ```bash
  export GIT_TRACE=1 GIT_CURL_VERBOSE=1
  rocktool run -p ROCKS0-TEST -P kernel.fetch
  ```

- ❌ **Private repo / auth failure**  
  ➜ Set a GitHub token:  
  ```bash
  export ROCKS0_GITHUB_TOKEN=ghp_************************
  ```
  The tool injects it into HTTPS clone URLs and masks it in state/logs.

- ❌ **Dry‑run mode inconsistent**  
  ➜ Precedence may override. Clear env then set file:
  ```bash
  unset ROCKS0_DRY_RUN
  echo '{"dry_run": false}' > "projects/<PROJECT>/state/build_mode.json"
  ```

- ⚠️ **Spaces in path**  
  ➜ Always quote: `"phase 03"`, `"projects/<PROJECT>"`

---

## 12) 🔐 Security Notes

- Tokens are **masked** in state/logs.
- Avoid pasting raw tokens into shells that may be recorded/shared.
- Prefer read‑only tokens when feasible.

---

## 13) 🧱 System Dependencies (Debian/Ubuntu examples)

For building kernels you may need:
```bash
sudo apt-get update
sudo apt-get install -y   git build-essential bc bison flex libssl-dev libelf-dev   device-tree-compiler kmod cpio xz-utils tar file   gcc-aarch64-linux-gnu
```
💡 *Reasoning:* toolchain for compiling, arch cross‑compile, packaging helpers.

---

## 14) 📚 Command Reference

```bash
# Init a project
rocktool init --project <NAME> --kernel-tag <TAG-or-empty> --git <URL>

# Run one or more plugins in order
rocktool run -p <NAME> -P env.check -P kernel.fetch -P kernel.prepare -P kernel.build.debs

# Python module equivalents
python -m host_tool.main init ...
python -m host_tool.main run ...
```

---

## 15) 🧭 Icons Glossary

- ✅ Expected result / success
- ⚠️ Caution / check this
- ❌ Error / common failure mode
- 💡 Tip / recommendation
- 📂 Filesystem / structure

---

### ✅ End‑to‑End (Copy‑Paste) — Medium Repo, Real Fetch + Fast Finish

```bash
cd "$HOME/radxa/radxatool/phase 03"
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
pytest -q

rocktool init --project ROCKS0-MEDIUM --kernel-tag "" --git https://github.com/git/git.git

echo '{"dry_run": false}' > projects/ROCKS0-MEDIUM/state/build_mode.json
rm -rf projects/ROCKS0-MEDIUM/workspace/kernel
rocktool run -p ROCKS0-MEDIUM -P kernel.fetch

echo '{"dry_run": true}' > projects/ROCKS0-MEDIUM/state/build_mode.json
rocktool run -p ROCKS0-MEDIUM -P kernel.prepare -P kernel.build.debs
```
✅ *Expected:* clone succeeds; prepare/build simulate quickly; state & logs updated.
