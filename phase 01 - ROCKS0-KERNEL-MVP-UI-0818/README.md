# 📘 ROCKS0-KERNEL-MVP-UI

## Step 1 — Project Bootstrap & Scaffold

---

## Overview

This step lays the **foundation** of the host-side tool:

- Boots a Python environment with required dependencies.
- Installs a CLI (`rocks0tool`) to create a new project scaffold.
- Writes a `project.yaml` capturing `project_name`, `kernel_tag`, and `git_repo`.
- Prepares standard folders for later phases:
  - `logs/` — build/error logs
  - `state/` — runtime metadata & checkpoints
  - `workspace/` — sources, artifacts, and temporary files

This is the **empty shell** your kernel deployment pipeline will grow into (plugins, TUI, source fetch/build, board-side agent, etc.).

---

## Prerequisites

- Ubuntu 22.04+ (or similar)
- Python 3.10+
- Git (used in later steps)

No prior expertise required—follow the commands exactly.

---

## File Manifest (Phase I)

``
host_tool/
  __init__.py
  main.py
  core/
    config.py
    fs.py
  plugins/
    __init__.py
tests/
  test_scaffold.py
requirements.txt
pyproject.toml
setup.cfg
setup.sh
README.md
``

---

## Quickstart (Test Instructions)

### 1) Extract the tarball

```bash
tar -xzf rocks0_kernel_mvp_ui_phase1.tar.gz
cd rocks0_kernel_mvp_ui_phase1
```

### 2) Set up the environment

```bash
chmod +x setup.sh
./setup.sh
``
This will:

- Create `.venv/`
- Install dependencies
- Install this project in **editable** mode
- Run unit tests (`pytest`)

✅ Success criterion: the script ends with `Tests passed.`

### 3) Create your first project

```bash
source .venv/bin/activate
rocks0tool   --project ROCKS0-KERNEL-MVP-UI-0818   --kernel-tag 6.1.68-20-stable   --git https://github.com/radxa/kernel.git
``
> Alternative (also works):  
> `python -m host_tool.main --project ... --kernel-tag ... --git ...`

### 4) Verify the scaffold

```bash
ls -la projects/ROCKS0-KERNEL-MVP-UI-0818
cat projects/ROCKS0-KERNEL-MVP-UI-0818/project.yaml
```

You should see:
``text
logs/
state/
workspace/
project.yaml
``
`project.yaml` must contain your provided `project`, `kernel_tag`, and `git_repo`.

---

## Expected Console Output (example)

Your run should show a Rich panel similar to:
``text
╭───────────────── ROCKS0-KERNEL-MVP-UI ──────────────────╮
│ Project initialized                                     │
│ Root: projects/ROCKS0-KERNEL-MVP-UI-0818                │
│ Config: projects/ROCKS0-KERNEL-MVP-UI-0818/project.yaml │
╰─────────────────────────────────────────────────────────╯
``

---

## Troubleshooting

- **CLI not found (`rocks0tool`)**
  - Ensure venv is active: `source .venv/bin/activate`
  - Reinstall:  
    ``bash
    pip uninstall -y rocks0-kernel-mvp-ui
    rm -rf rocks0_kernel_mvp_ui.egg-info
    pip install -e .
    ``
  - Then check: `which rocks0tool`

- **“Got unexpected extra argument (init)”**
  - Phase I CLI takes **options only** (no subcommand). Use:
    ``bash
    rocks0tool --project ... --kernel-tag ... --git ...
    ``

- **Line wrapping / bad dashes**
  - Use ASCII hyphens `-` (not `–`).
  - When splitting lines with `\`, ensure no trailing spaces after the backslash.

- **Tests missing**
  - Ensure `tests/` is included in your tarball; `setup.sh` runs `pytest`.

---

## Clean Reset (optional)

Start fresh without re-downloading:
``bash
deactivate 2>/dev/null || true
rm -rf .venv projects build dist *.egg-info
pip install -e .
``
