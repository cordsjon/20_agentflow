---
name: sh-workflow
description: "Generate TODO-Today queue from BACKLOG#Ready items with dependency ordering and quality tail."
disable-model-invocation: true
argument-hint: [spec-file-or-backlog-item]
---

# Workflow — Ready to Queue

Convert BACKLOG#Ready items into TODO-Today.md queue tasks.

## Steps

1. **List this repo's Ready stories** — `backlog_add.py list --project <project> --path <main checkout>/BACKLOG.md` (see **Project scope** below); never read the whole file
2. **Priority order:**
   - Critical Path items first (locked sequence, cannot be reordered)
   - Then `#N` numbered items (lower number = higher priority)
   - Then unnumbered items (FIFO)
3. **Dependency check:** Skip any item with `needs: X` if X is not yet in DONE-Today or archives
4. **DOR gate:** Verify each item passes Definition of Ready (`/sh:dor`) before generating queue items
5. **Generate queue** in TODO-Today.md `## Queue` section
6. **Always append quality tail** as final items in every batch
7. **Claim and move each converted story** with a `backlog_add.py` verb — `check-ac` / `promote` / `close`, each with `--path <main checkout>/BACKLOG.md` (see **Project scope** below) — never by text edit

## Queue Task Format

```markdown
> **>>> NEXT**

## Queue

- [ ] **Phase: Task description**
  `/sh:command "args" --attribute`
  _Context: brief notes, file refs, links_
```

- Queue order = optimal execution sequence
- First unchecked `[ ]` = next task for autopilot
- Bold phase label: implement, test, refactor, spike, docs, etc.

## Mandatory Quality Tail

Every batch MUST end with these items:

```markdown
- [ ] **analyze: Quality scan of changed files**
  `/sh:analyze "<changed files>" --focus quality`
- [ ] **cleanup: Fix findings and enforce standards**
  _Review analyze output, fix issues_
- [ ] **verify: Run verification checks**
  `/sh:verify`
- [ ] **commit: Atomic conventional commit**
  _Stage and commit with descriptive message_
```

For M+ size tasks, insert deep audit before cleanup:
```markdown
- [ ] **audit: Deep security/perf/architecture scan**
  `/sh:review --deep`
```

## Dependency Tracking

Inline format in BACKLOG items:
- `needs: X` — item is blocked until X ships
- `blocks: Y` — this item must ship before Y

When an item completes, check if it unblocks any `needs:` items and suggest queuing them next.

## Arguments

- `$ARGUMENTS` — optional path to spec file or BACKLOG item name
- If provided, generate queue specifically for that item
- If omitted, process all Ready items in priority order

## Post-Workflow

After generating the queue:
- Suggest running `/sh:kickoff` if starting a new session
- Suggest running `/sh:autopilot` if ready to execute immediately

## Project scope — this repo's stories only

A swapped repo's `BACKLOG.md` is a symlink to `00_Governance/BACKLOG.md`, which holds **every**
project's stories. Never read or rewrite the whole file. Resolve the repo first:

```bash
MAIN=$(dirname "$(git rev-parse --path-format=absolute --git-common-dir)")  # main checkout, never the worktree
PROJECT=$(basename "$MAIN")            # in 00_Governance the project is: Cross-Project
BL="$HOME/projects/00_Governance/scripts/backlog_add.py"
```

**Reading step** — this repo's stories only:

```bash
python3 "$BL" list --project "$PROJECT" --path "$MAIN/BACKLOG.md"
```

Without `--path`, `list` reads central. **Exit 2** means the project is unknown — the repo is not
swapped yet, or its stories carry no `# $PROJECT` H1 and no `[project:$PROJECT]` tag. Then re-run
`python3 "$BL" list --path "$MAIN/BACKLOG.md"` *without* `--project`, and say so in your output.

**Writing step** — a `backlog_add.py` verb, never a text edit:

```bash
python3 "$BL" add --project "$PROJECT" --path "$MAIN/BACKLOG.md" --id US-… --title "…" --stage ideation --ac "…"
python3 "$BL" promote   --id US-… --path "$MAIN/BACKLOG.md"      # stage move
python3 "$BL" check-ac  --id US-… --path "$MAIN/BACKLOG.md"      # tick an AC
python3 "$BL" close     --id US-… --path "$MAIN/BACKLOG.md"      # set Done
```

Always pass `--path "$MAIN/BACKLOG.md"`, the same file the reading step read: without it the verb
writes central, so in the exit-2 fallback the read and the write would hit different files. If
`add` reports ``project '# $PROJECT' not found``, fall back to a text edit of `$MAIN/BACKLOG.md`
and say so in your output.
