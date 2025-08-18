# 📘 ROCKS0-KERNEL-MVP-UI — Phase II README

This README explains how to **test and validate Phase II**.

---

## Prerequisites
- Ubuntu 22.04+ (Python 3.10+)
- Git installed
- Phase II files extracted into your project root

---

## 1. Setup Environment
```bash
cd ~/radxa/radxatool/phase\ 2
chmod +x setup.sh
./setup.sh
```

This will:
- Create `.venv/` virtual environment
- Install dependencies (`requirements.txt`)
- Install the project in editable mode
- Run all unit tests

**Expected:**  
```
✅ Tests passed.
✅ Environment ready. Activate with: source .venv/bin/activate
```

---

## 2. Run Unit Tests Manually
```bash
source .venv/bin/activate
pytest -q tests/test_plugins.py
```

**Expected:**  
```
..                                                                 [100%]
2 passed in X.XXs
```

---

## 3. Run CLI Plugins
```bash
rocks0tool run -p ROCKS0-KERNEL-MVP-UI-0818 -P env.check -P hello.world
```

**Expected Output:**
- Rich header showing:
  - Project name
  - Kernel Tag
  - Repo
  - Session ID
  - Log file path
- Environment Check table
- "Hello World plugin wrote ..." message

---

## 4. Verify Artifacts
```bash
ls projects/ROCKS0-KERNEL-MVP-UI-0818/state/hello.txt
ls projects/ROCKS0-KERNEL-MVP-UI-0818/logs/
```

**Expect:**
- `hello.txt` created in `state/`
- A dated log file in `logs/`

---

## 5. Clean Reset (Optional)
```bash
deactivate 2>/dev/null || true
rm -rf .venv build dist *.egg-info .pytest_cache
pip install -e .
```

---

## ✅ Success Criteria
- Unit tests pass.
- CLI `rocks0tool run` produces Rich header, environment check, and HelloWorld output.
- Artifacts created in `projects/<name>/state/` and `projects/<name>/logs/`.

---
