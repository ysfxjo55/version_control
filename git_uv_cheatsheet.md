# Git + uv Cheat Sheet

Pin this. Everything you need for daily ML project work.

---

## Part 1 — Mental Models

### Git: three areas

```text
Working Directory  →  Staging (git add)  →  Repository (git commit)  →  Remote (git push)
     (edit files)         (pick changes)        (saved snapshot)         (GitHub copy)
```

| Concept | What it means |
|---------|---------------|
| **Repo** | A folder Git tracks — has a hidden `.git/` folder |
| **Commit** | A saved snapshot with a message — like a save point in a game |
| **Branch** | A parallel line of work (`main` = stable, `feature-x` = experiment) |
| **Remote** | Copy on GitHub — usually named `origin` |
| **Staging** | Files you *selected* for the next commit (`git add`) |
| **Pull Request** | Ask to merge your branch into `main` — review before merge |

**Golden rules**
1. Commit often, small messages
2. Never commit secrets (`.env`, API keys)
3. `main` = stable — do work on branches
4. Pull before you push when collaborating
5. **`git add .` is dangerous** — review with `git status` first

---

### uv: two workflows

| Workflow | When to use |
|----------|-------------|
| **Native** (`uv init` → `uv add` → `uv run`) | **All new projects** — your default |
| **`uv pip`** (`uv venv` → `uv pip install`) | Old `requirements.txt` repos, migration |

```text
uv add pandas     →  updates pyproject.toml + uv.lock + .venv  (declarative)
uv pip install pandas  →  installs now only  (imperative, like pip)
```

| Concept | What it means |
|---------|---------------|
| **`pyproject.toml`** | Project config + dependency list (replaces loose requirements.txt) |
| **`uv.lock`** | Exact versions of every package — reproducible on any machine |
| **`.venv/`** | Virtual environment — local only, never commit |
| **`uv run`** | Run a command inside the project env — often skip `activate` |
| **`uv sync`** | Make `.venv` match `uv.lock` exactly |
| **`uvx`** | Run a CLI tool once without installing globally |

**Golden rule:** New project → `uv init` → `uv add` → `uv run`. Use `uv pip` only for legacy projects.

---

## Part 2 — Git Commands (with explanations)

### Setup (once)

```bash
git config --global user.name "Your Name"
git config --global user.email "you@github.com"    # use GitHub email
git config --global init.defaultBranch main
git config --global core.editor "cursor --wait"    # or "nano"
gh auth login                                      # GitHub CLI (optional)
```

### Daily loop (80% of your time)

```bash
git pull                              # download latest from GitHub first
git status                            # what changed? staged vs unstaged?
git add file.py                       # stage one file
git add pyproject.toml uv.lock        # stage specific files (safer than .)
git commit -m "Add iris EDA notebook" # save snapshot locally
git push                              # upload commits to GitHub
```

| Command | Explanation |
|---------|-------------|
| `git status` | Shows modified, staged, and untracked files |
| `git add FILE` | Moves changes to staging area (not committed yet) |
| `git add .` | Stage everything — **careful**: can add venvs, secrets |
| `git commit -m "msg"` | Creates a permanent snapshot in local history |
| `git log --oneline --graph -10` | Last 10 commits, compact + visual |
| `git diff` | Changes in working dir not yet staged |
| `git diff --staged` | Changes staged but not yet committed |

### Branches

```bash
git branch                            # list local branches
git switch -c my-feature              # create + switch to new branch
# ... edit, add, commit ...
git push -u origin my-feature         # push branch to GitHub
gh pr create --title "..." --body "..."   # open Pull Request
git switch main && git pull           # back to main, get merged changes
git branch -d my-feature              # delete local branch (after merge)
```

| Command | Explanation |
|---------|-------------|
| `git switch BRANCH` | Move to another branch (files change to that branch's state) |
| `git merge BRANCH` | Combine branch into current branch |
| `git branch -d BRANCH` | Delete branch (only if fully merged) |

### Remote

```bash
git remote -v                         # show GitHub URLs
git clone git@github.com:USER/REPO.git   # copy repo to your machine
git push -u origin main               # first push — sets upstream tracking
git fetch                             # download without merging
git pull                              # fetch + merge into current branch
```

### Inspect & debug

```bash
git status
git log --oneline --graph --all
git diff
git diff --staged
git show HEAD                         # last commit details
```

### Git objects — commit → tree → blob (internals)

Git stores four object types: **commit**, **tree** (folder), **blob** (file), **tag**.

```text
commit b1d913e
  └── tree 5b21d4f
        └── blob ef7e93fc    contents.md  →  "# contents"
```

| Command | What it shows |
|---------|---------------|
| `git log -1` | Latest **commit** hash only |
| `git cat-file -t HASH` | Object type: `commit`, `tree`, or `blob` |
| `git cat-file -p HASH` | Pretty-print that object's content |
| `git cat-file -p HEAD:path/file.md` | File content (blob) — **easiest** |
| `git rev-parse HEAD:path/file.md` | Blob hash for a file in latest commit |
| `git ls-tree -r HEAD` | All files + blob hashes in latest commit |
| `git rev-parse --show-toplevel` | Which repo you're in (matters for nested repos!) |

**Walk the chain manually:**

```bash
git log -1                                    # commit hash
git cat-file -p <commit-hash>                 # → find tree hash
git cat-file -p <tree-hash>                   # → find blob hash + filename
git cat-file -p <blob-hash>                   # → actual file text
```

**Shortcuts (skip walking):**

```bash
git rev-parse HEAD:contents.md                # blob hash
git cat-file -p HEAD:contents.md              # file content
git cat-file -p HEAD:contents.md > /tmp/out.txt   # save blob to file
```

**Object types — what `cat-file -p` prints:**

| Type | Example output |
|------|----------------|
| **commit** | `tree ...`, `author`, `committer`, message |
| **tree** | `100644 blob <hash> filename` (folder listing) |
| **blob** | Raw file content (`# contents`, `.gitignore` text, etc.) |

**Common mistakes:**

| Wrong | Why | Right |
|-------|-----|-------|
| `git cat-file -p <commit> > file.txt` | Saves metadata, not file content | `git cat-file -p HEAD:file.md > file.txt` |
| `git cat-file -p HASH /tmp/out.txt` | Too many arguments | Use `> /tmp/out.txt` redirect |
| `git cat-file -p <hash>` in wrong repo | Each repo has its own objects | `git rev-parse --show-toplevel` first |
| Typing `git cat-file -p <hash>` literally | `<` breaks zsh | Replace with real hash or `HEAD:path` |

### Undo mistakes (you practiced these)

| Mistake | Fix | Explanation |
|---------|-----|-------------|
| Edited file, want to discard | `git restore FILE` | Revert file to last commit |
| Staged wrong file | `git restore --staged FILE` | Unstage, keep file changes |
| Wrong last commit (not pushed) | `git commit --amend -m "new msg"` | Rewrite last commit |
| Committed too early (not pushed) | `git reset --soft HEAD~1` | Undo commit, keep changes staged |
| Mid-edit, need to switch branch | `git stash` → work → `git stash pop` | Temporarily shelve changes |

### Stash

```bash
git stash                             # shelve uncommitted changes
git stash list                        # see saved stashes
git stash pop                         # restore most recent stash
```

### Remove files from Git (keep on disk)

```bash
git rm --cached -r .pip_practice/     # stop tracking, file stays locally
git commit -m "Stop tracking venv"
```

---

## Part 3 — uv Commands (with explanations)

### Which workflow?

| Situation | Command |
|-----------|---------|
| Brand new project | `uv init NAME --app` |
| Add a package | `uv add pandas` |
| Run your code | `uv run python main.py` |
| Open project today | `uv sync` then `uv run ...` |
| Old requirements.txt repo | `uv venv` → `uv pip install -r requirements.txt` |
| Run tool once | `uvx ruff check .` |
| Install Python version | `uv python install 3.12` |

### New project (do once)

```bash
cd ~/Desktop/projects
uv init iris-eda --app                 # creates pyproject.toml, main.py, .python-version
cd iris-eda
uv add pandas matplotlib seaborn       # prod deps → updates pyproject.toml + uv.lock
uv add pytest ruff --dev               # dev-only deps
uv run python main.py                  # runs in synced .venv (no activate needed)
```

| Command | Explanation |
|---------|-------------|
| `uv init NAME --app` | Scaffold a new Python application project |
| `uv add PKG` | Add dependency — edits `pyproject.toml`, updates `uv.lock`, installs to `.venv` |
| `uv add PKG --dev` | Dev dependency (tests, linters) — skipped with `uv sync --no-dev` |
| `uv remove PKG` | Remove dependency from project |
| `uv run CMD` | Execute command in project's virtual environment |
| `uv lock` | Regenerate `uv.lock` from `pyproject.toml` |
| `uv sync` | Install exactly what `uv.lock` says into `.venv` |
| `uv sync --no-dev` | Prod only — skip dev dependencies |
| `uv tree` | Show dependency tree |

### Every day you open a project

```bash
cd myproject
uv sync                    # ensure .venv matches lockfile (after git pull!)
uv run python main.py
uv run pytest
```

### `uv pip` workflow (legacy / exercises)

```bash
uv venv .venv                          # create virtual environment
source .venv/bin/activate              # activate (required for uv pip)
uv pip install requests
uv pip install -r requirements.txt     # add packages (won't remove extras)
uv pip sync requirements_lock.txt      # exact env — REMOVES packages not in file
uv pip freeze > requirements_lock.txt  # dump installed versions
uv pip list / show / check
```

| `uv pip install -r` vs `uv pip sync` | |
|--------------------------------------|---|
| `install -r` | Adds packages — like pip, won't uninstall extras |
| `sync` | Makes env match file **exactly** — removes anything extra |

### Tools & Python versions

```bash
uvx cowsay "hello"           # run tool once (like pipx)
uv tool install ruff         # install CLI tool globally via uv
uv python install 3.12       # download Python 3.12
uv python pin 3.12           # pin project to Python 3.12
uv self update               # upgrade uv itself
```

### pip → uv quick map

| pip habit | uv replacement |
|-----------|----------------|
| `python3 -m venv .venv` | `uv venv` or automatic with `uv init` |
| `pip install pkg` | `uv add pkg` (native) or `uv pip install pkg` |
| `pip install -r requirements.txt` | `uv sync` (native) or `uv pip install -r` |
| `pip freeze > lock.txt` | `uv lock` (native) or `uv pip compile` |
| `source .venv/bin/activate` | `uv run` (often skip activate) |
| `pipx run tool` | `uvx tool` |

---

## Part 4 — Git + uv Together (new ML project)

Full workflow from zero to GitHub:

```bash
# 1. Create project
cd ~/Desktop/projects
uv init iris-eda --app
cd iris-eda

# 2. Add dependencies
uv add pandas seaborn matplotlib
uv add pytest --dev

# 3. Write code, then run
uv run python main.py

# 4. Initialize Git
git init
# add .gitignore (Python template — already ignores .venv/)
git add pyproject.toml uv.lock .python-version main.py .gitignore
git commit -m "Initial commit: iris EDA scaffold"

# 5. Push to GitHub (create empty repo on github.com first)
git remote add origin git@github.com:YOU/iris-eda.git
git push -u origin main

# 6. Daily loop
uv sync                              # after git pull
# ... edit code ...
uv run python main.py
git add .
git commit -m "Add scatter plot of sepal dimensions"
git push
```

### Feature branch + PR (good habit)

```bash
git switch -c add-histogram
# ... edit, uv run, test ...
git add . && git commit -m "Add petal width histogram"
git push -u origin add-histogram
gh pr create --title "Add histogram" --body "EDA visualization"
# merge on GitHub, then locally:
git switch main && git pull
```

---

## Part 5 — What to commit vs ignore

| Commit ✅ | Ignore ❌ |
|----------|----------|
| `pyproject.toml` | `.venv/` |
| `uv.lock` | `__pycache__/` |
| `.python-version` | `.pip_practice/` |
| `*.py`, notebooks, `tests/` | `pip_exercises/venv*/` |
| `.gitignore` | `.env` (secrets!) |
| `README.md` | `.ipynb_checkpoints/` |

**Never commit:** virtual environments, API keys, `.env`, nested `.git/` folders inside subprojects.

---

## Part 6 — Mistakes you already hit (don't repeat)

| Error | Cause | Fix |
|-------|-------|-----|
| `does not have a commit checked out` | Nested `.git/` inside subfolder | `rm -rf subfolder/.git` then `git add` |
| Committed 154 venv files | `git add .` without good `.gitignore` | `git rm -r --cached FOLDER` + update `.gitignore` |
| `cursor: command not found` | Shell command not in PATH | Install via Cmd+Shift+P, or use full path / `nano` |
| `uv pip sync` removed packages | Sync uninstalls extras | Add missing packages to requirements file |
| Notebook import fails | Kernel ≠ project `.venv` | Select `.venv/bin/python` as Jupyter kernel |
| Lockfile out of date | Edited `pyproject.toml` manually | `uv lock && uv sync` |

---

## Part 7 — Debug checklist

### Git broken?

```bash
git status
git log --oneline -5
git remote -v
git pull
```

### uv broken?

```bash
uv --version
uv tree                    # native project
uv lock && uv sync         # reset env to lockfile
rm -rf .venv && uv sync    # nuclear reset
uv pip check               # uv pip workflow only
```

### Env completely wrong?

```bash
rm -rf .venv
uv sync
uv run python -c "import pandas; print(pandas.__version__)"
```

---

## Part 8 — One-page daily reference

```bash
# === OPEN PROJECT ===
cd myproject
git pull
uv sync

# === WORK ===
uv add numpy                    # if new dependency
uv run python main.py
uv run pytest

# === SAVE & SHARE ===
git status                      # always check before git add .
git add pyproject.toml uv.lock src/ tests/
git commit -m "Describe what changed"
git push

# === NEW FEATURE ===
git switch -c feature-name
# ... work ...
git push -u origin feature-name
gh pr create --title "..." --body "..."
```

---

*Sources: `git_mastery.ipynb` · `uv_mastery.ipynb` · [uv docs](https://docs.astral.sh/uv/) · [roadmap.sh/git-github](https://roadmap.sh/git-github)*
