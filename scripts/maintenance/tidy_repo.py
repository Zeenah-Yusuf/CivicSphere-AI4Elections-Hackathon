"""Tidies the CivicSphere repo before submission.
Run from the backend folder.
  python tidy_repo.py            dry run: shows what would change, changes nothing
  python tidy_repo.py --apply    makes the changes (nothing is deleted from your laptop)
Then: git status, git commit, git push."""
import pathlib
import shutil
import subprocess
import sys

APPLY = "--apply" in sys.argv
ROOT = pathlib.Path(".").resolve()


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip()


if not (ROOT / ".git").exists():
    sys.exit("Run this from the backend folder (the one with .git).")

tracked = set(git("ls-files").splitlines())
log = []


def is_tracked(path):
    p = path.rstrip("/")
    return any(t == p or t.startswith(p + "/") for t in tracked)


# ---------------------------------------------------------------- 1. stop tracking, keep on disk
UNTRACK = [
    ".env", ".env.server",                         # secrets
    "review/", "voice_test/", "private/",           # reviewer files, voices, evidence photos
    "data/tests/",                                  # held-out test sets
    "models/triage.joblib",                         # trained model, rebuilt by train_triage
    "venv/", ".venv/", ".pytest_cache/", ".vscode/",
    "deploy.tgz", "compare_vm.ps1",                 # server copy and VM helper
]
UNTRACK += sorted({t.split("/")[0] + "/" for t in tracked if t.startswith("backup_before_vm_sync")})
UNTRACK += sorted({str(pathlib.PurePosixPath(t).parent) + "/" for t in tracked if "__pycache__" in t})
UNTRACK += [t for t in tracked if t.endswith(".pyc")]

for item in dict.fromkeys(UNTRACK):
    if is_tracked(item):
        log.append(f"untrack (stays on disk): {item}")
        if APPLY:
            git("rm", "-r", "--cached", "--quiet", item.rstrip("/"))

# ---------------------------------------------------------------- 2. move one-off scripts and notes
MAINT = "scripts/maintenance"
MOVES = {}
for f in ROOT.glob("*.py"):
    if f.name.startswith(("patch_", "fill_docs_", "fix_", "update_docs_")):
        MOVES[f.name] = f"{MAINT}/{f.name}"
for name in ["add_decoys.py", "add_evidence_table.py", "add_outcome_columns.py", "apply_content_update.py",
             "apply_hausa_spelling.py", "apply_review_final.py", "approve_cs109.py", "patch_stt_fallback.py"]:
    if (ROOT / "scripts" / name).exists():
        MOVES[f"scripts/{name}"] = f"{MAINT}/{name}"
for name in ["PATCH_2026-12-05.md"]:
    if (ROOT / name).exists():
        MOVES[name] = f"docs/dev-notes/{name}"
if (ROOT / "docs/LOVABLE_PROMPTS.md").exists():
    MOVES["docs/LOVABLE_PROMPTS.md"] = "docs/dev-notes/LOVABLE_PROMPTS.md"

for src, dst in MOVES.items():
    log.append(f"move: {src}  ->  {dst}")
    if APPLY:
        (ROOT / dst).parent.mkdir(parents=True, exist_ok=True)
        if src in tracked:
            git("mv", src, dst)
        else:
            shutil.move(str(ROOT / src), str(ROOT / dst))
            git("add", dst)

init = ROOT / MAINT / "__init__.py"
if MOVES and not init.exists():
    log.append(f"create: {MAINT}/__init__.py and {MAINT}/README.md")
    if APPLY:
        init.parent.mkdir(parents=True, exist_ok=True)
        init.write_text("", encoding="utf-8")
        (init.parent / "README.md").write_text(
            "# Maintenance scripts\n\nOne-off scripts used during development to patch the code, update the "
            "answer corpus and fill the documents. They have already been applied and are kept for the record; "
            "you do not need to run them to set up the app.\n", encoding="utf-8")
        git("add", MAINT)

# ---------------------------------------------------------------- 3. .gitignore
IGNORE = [".env", ".env.server", ".env.*", "!.env.example", "venv/", ".venv/", "__pycache__/", "*.pyc",
          ".pytest_cache/", ".vscode/", "review/", "voice_test/", "private/", "data/tests/", "models/*.joblib",
          "backup_before_vm_sync*/", "deploy.tgz", "compare_vm.ps1", "tracked.txt", "root.txt",
          "frontend/node_modules/", "frontend/dist/", "frontend/.env"]
gi = ROOT / ".gitignore"
have = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
add = [x for x in IGNORE if x not in have]
if add:
    log.append(".gitignore: add " + ", ".join(add))
    if APPLY:
        with gi.open("a", encoding="utf-8") as fh:
            fh.write("\n# added by tidy_repo.py\n" + "\n".join(add) + "\n")
        git("add", ".gitignore")

# ---------------------------------------------------------------- 4. secrets ever committed?
hist = git("log", "--all", "--oneline", "--", ".env", ".env.server")
for line in log:
    print(("DONE  " if APPLY else "WOULD ") + line)
if not log:
    print("Nothing to change.")
print()
if hist:
    print("WARNING: .env or .env.server was committed in the past (these commits):")
    print(hist)
    print("Removing it now does not remove it from history. Change the secrets in it "
          "(Neon password, API keys, admin key) and tell Claude.")
else:
    print("Good: .env and .env.server were never committed.")
if not APPLY:
    print("\nDry run only. Run again with --apply to make these changes.")
