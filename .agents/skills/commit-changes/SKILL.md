---
name: commit-changes
description: >-
  Reviews, groups, and commits related changes as atomic commits on the current
  Git branch, pushing only after explicit user approval. Use when staging,
  organizing, or committing workspace changes to Git. Don't use for creating,
  switching, merging, or deleting branches.
---

# Committing Changes

Work on the current branch. Do not create, switch, merge, or delete branches as
part of this workflow. Make one commit per coherent, logically related group of
changes. If the work contains separate concerns, make separate commits rather
than combining everything into one commit.

## Review the working tree

Start by identifying the current branch and all tracked, staged, and untracked
changes:

```bash
git status --short --branch
git log --oneline -5
git diff
git diff --cached
```

Use `git log` and `git diff` as needed to understand the existing history and
the changes. Do not discard or overwrite changes that were not made for the
current task. Ask the user if ownership or intent of a change is unclear.

## Make atomic commits

For each coherent group of related changes:

1. Stage only the files or hunks for that group. Never stage everything blindly.
2. Review the staged file list and staged diff.
3. Commit that group with a short, specific message.
4. Repeat for the next independent group, if any.

```bash
git add -- path/to/related-file another/related-file
git status --short
git diff --cached
git commit -m "type: describe the related change"
```

When only specific hunks in a modified file belong in a commit, stage them non-interactively (for example by writing the selected diff hunks to a temporary patch file and running `git apply --cached <patch-file>`) rather than running interactive `git add -p`, which blocks without a TTY. Common
message prefixes include:

```text
feat: add transcript export
fix: handle empty input
docs: explain local setup
refactor: separate parsing from validation
test: cover duplicate records
perf: reuse the compiled pattern
chore: update development dependencies
```

Choose a prefix that matches the change. Keep each commit focused and
self-contained, so it can be understood and reviewed on its own. Do not create
an empty commit or combine unrelated changes just to make a single commit.

After committing, verify the result:

```bash
git log --oneline -5
git status --short --branch
```

## Push approval

`git push` is available only after the user explicitly approves pushing the
current branch to the named remote. A request to commit does not authorize a
push. Before pushing, state which branch and remote will be pushed and ask for
approval; wait for the user's approval. Never push automatically, including as
part of cleanup or verification. Never force-push unless the user explicitly
requests it.

After approval, push only the current branch:

```bash
git push origin HEAD
```

## What not to do

- Do not create or switch branches, merge branches, or delete branches as part
  of this workflow.
- Do not combine unrelated changes into one commit. Make separate atomic
  commits for separate concerns.
- Do not use `git add .` or `git add -A` without reviewing the full working tree
  and confirming that every included change belongs in the commit.
- Do not commit changes the user did not ask to include, or discard unrelated
  work.
- Do not push without the user's explicit approval for that push.
- Do not force-push unless the user explicitly requests it.
