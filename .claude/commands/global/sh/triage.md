---
name: sh-triage
description: "Route raw INBOX items into the Scrumban pipeline (BACKLOG stages)."
disable-model-invocation: true
---

# Triage — INBOX to Pipeline

Process raw input and route it into the correct pipeline stage.

## Pipeline Flow

```
INBOX.md --> BACKLOG.md (Ideation --> Refining --> Ready) --> TODO-Today.md --> DONE-Today.md
                  ^ this repo's H1 in central, reached only through backlog_add.py --project/--path
```

## Triage Steps

1. **Read INBOX.md** — scan for untriaged items (any line without a stage marker)
2. **Classify each item:**

| Classification | Route To | Criteria |
|---------------|----------|----------|
| `[idea]` | BACKLOG#Ideation | New feature, enhancement, exploration |
| `[bug]` | BACKLOG#Ideation or #Refining | Defect with reproduction steps |
| `[hotfix]` | TODO-Today (fast-track) | Actively blocking development |
| `[question]` | Answer inline, no queue item | Clarification needed, no action |
| `[tooling]` | BACKLOG#Ideation | Build, CI, dev experience improvement |
| `[debt]` | BACKLOG#Ideation | Technical debt, refactoring need |

3. **Write the BACKLOG entry** with `backlog_add.py add --project <project> --path <main checkout>/BACKLOG.md` (see **Project scope** below) — classification tag, brief description, and `Next:` action. Never a text edit.
4. **Remove from INBOX** — item moves, it doesn't copy
5. **STOP** — never implement during triage

## Queue-First Invariant

Even for obvious inline bugs, the sequence is always:
1. Triage -> classify
2. Write queue item (BACKLOG or TODO-Today for hotfix)
3. STOP

**Never implement during triage. Never commit without a queue item having existed first.**

## BACKLOG Entry Format

```markdown
### [classification] Brief title
Description of the item.
Origin: INBOX (date)
Next: /sh:brainstorm (or appropriate next action)
```

## Hotfix Fast-Track

If classified as `[hotfix]` (actively blocking):
1. Verify Bug DOR-lite passes (see `/sh:dor`)
2. Move directly to TODO-Today.md as next queue item
3. Skip Ideation/Refining stages

## Post-Triage

After triage completes, suggest next actions:
- Items routed to Ideation: `/sh:brainstorm` to explore requirements
- Items in Refining: `/sh:spec-review` to validate specs
- Ready items: `/sh:workflow` to generate queue
- Hotfixes: `/sh:kickoff` to resume execution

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
