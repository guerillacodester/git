# Phase III Summary — Kernel Fetch & Build (Plugin-Based)

## Overview
Phase III introduces **kernel source management and build orchestration** via new plugins, without modifying the Phase I/II core. This phase focuses on safely fetching, preparing, and building kernel packages in a structured, idempotent manner.

## New Plugins
1. **`kernel.fetch`**
   - Clones or updates the kernel repository into `workspace/kernel/`.
   - Checks out the configured `kernel_tag` from `project.yaml`.
   - Writes `state/kernel.json` with commit hash and timestamp.

2. **`kernel.prepare`**
   - Verifies all required host tools and dependencies (`git`, `make`, `gcc-aarch64-linux-gnu`, etc.).
   - Checks disk space, CPU cores, permissions.
   - Writes `state/prepare.json` with pass/fail matrix and suggestions.

3. **`kernel.build.debs`**
   - By default: **dry-run** (prints commands only, no long compile).
   - Real build when explicitly enabled via `state/build_mode.json`.
   - Supports both BSP-based and upstream kernel trees.
   - Collects generated `.deb` packages into `workspace/artifacts/`.
   - Writes `state/build.json` with build metadata.

## Directory Layout
```
projects/<project>/
  project.yaml
  logs/
  state/
    kernel.json
    prepare.json
    build.json
  workspace/
    kernel/       # kernel git checkout
    artifacts/    # build outputs (.deb)
```

## Typical Usage
**Safe default (fast, no build):**
```bash
rocks0tool run -p <PROJECT>   -P kernel.fetch -P kernel.prepare -P kernel.build.debs
```

**Enable real build:**
```bash
echo '{"dry_run": false}' > projects/<PROJECT>/state/build_mode.json
rocks0tool run -p <PROJECT>   -P kernel.fetch -P kernel.prepare -P kernel.build.debs
```

## Testing
- Unit tests mock subprocess to simulate `git` and `make`.
- Verifies JSON state outputs per plugin.
- Smoke tests (optional) fetch shallow clone and confirm tag checkout.
- Builds remain in **dry-run** for speed unless explicitly toggled.

## Acceptance Criteria
- No modifications to Phase I/II files.
- Plugins are idempotent, self-contained, and backward-compatible.
- State JSON files prove each plugin’s execution outcome.
- Dry-run ensures safe and quick validation on any system.
