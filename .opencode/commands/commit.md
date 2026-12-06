---
description: Review the diff, commit the project changes with a message, then rebase onto origin/main
---

Commit the current project changes with this message: $ARGUMENTS

1. Run `git status --short` and `git diff` to review what changed. Read the diff
   before staging anything; do not commit changes you have not looked at.
2. Stage the project changes. Prefer naming the files explicitly. Do not stage
   local-only artifacts such as `graphify-out/`, `logs/`, or `.venv/`.
3. Commit with the message above. If the message is empty, stop and ask for one.
4. Run `git pull --rebase origin main`.
5. Report the commit hash, the files committed, and the rebase result.

If the rebase reports a conflict, stop and report it. Do not resolve conflicts
or force-push without asking.
