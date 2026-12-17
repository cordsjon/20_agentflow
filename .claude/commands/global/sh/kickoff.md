---
name: sh-kickoff
description: "Daily session startup scan — assess pipeline state and determine next actions."
disable-model-invocation: true
---

# Daily Kickoff

Run at the start of each working session to understand pipeline state and determine next actions.

## Steps (in order)

### 0. Scan INBOX
Read INBOX.md for untriaged items. If any exist, offer to run `/sh:triage`.

### 1. Check BACKLOG Ready
List this repo's Ready stories with `backlog_add.py list --project <project> --path <main checkout>/BACKLOG.md` (see **Project scope** below) — never read the whole file. If any exist, offer to run `/sh:workflow`.

### 2. Check TODO-Today
Read TODO-Today.md for unchecked `[ ]` items. If any exist, offer to resume `/sh:autopilot`.

### 3. If Everything Empty
Read ROADMAP.md and suggest what to refine next. Surface any items approaching staleness.

## Additional Checks

- **Staleness scan:** Flag items in Ideation > 2 weeks without graduation
- **Staleness scan:** Flag items in Refining > 2 weeks without spec or graduation
- **Orphan detection:** Flag items with no `Next:` action, no owner, no linked spec
- **Risk review:** Surface any risks from BACKLOG#Risks that relate to current work
- **Retro check:** If retro counter >= 10, trigger `/sh:retro` before starting work
- **Memory check:** Read `.claude/memory.md` for context from previous sessions

## Output

Report the pipeline state concisely:

```
## Kickoff -- [date]

- INBOX: N untriaged items
- BACKLOG: N in Ideation, N in Refining, N Ready
- TODO-Today: N queued, N done
- Retro counter: N/10
- Stale items: [list or "none"]
- Recommendation: [next action with /sh: command]
```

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
