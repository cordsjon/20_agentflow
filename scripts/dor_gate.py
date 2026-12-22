#!/usr/bin/env python3
"""dor_gate.py — executable Definition of Ready (20_agentflow US-SH2-02).

    python3 scripts/dor_gate.py <BACKLOG.md> <story-id | title-substring>
                                [--track none|normal|heavy|bug-lite|hotfix] [--json] [--skip-score]

Exit 0 pass · 1 fail (one reason per line) · 2 not-found / ambiguous.
Human mode ends with `DOR-CONFIG: <plane.yaml path | defaults>` then `DOR-VERDICT: PASS` or
`DOR-VERDICT: FAIL: <first reason>`.
`--json` prints {story, track, pass, reasons[], counts{us,ac}, panels[], lenses[], policy_basis,
config} as the first line.

Agent-ready rules (US-PLANE-04), tracks normal/heavy/none: `agent_ready_reasons()` adds
too-many-acs, effort, no-verify, multi-project, open-question, outward-step and
no-value-or-enabler (AGENT_READY_PREFIXES), read from the entry's own lines only. Thresholds
come from `<BACKLOG dir>/roadmap/plane.yaml` block `agent_ready` (max_acs 4, efforts [S, M],
verify_key verify, enabled true); an unreadable block fails closed with config-unreadable.
An `operator` tag (title line or `**Tags:**` line) or `enabled: false` skips these reasons only.

Dependency rules (US-PLANE-DEPS-01): a column-0 `**Depends:**` line (never `**Depends on:**`
prose, never a blockquoted history copy) names the story ids this entry waits on. `check` builds
their states with `dependency_states()` — the main checkout's eventlog.db first (last row per id;
a linked worktree has none of its own, the backlog_add._eventlog_db_path rule), then the
`## <Stage>` sections of BACKLOG.md and BACKLOG-ARCHIVE.md — and `agent_ready_reasons(...,
dep_states=...)` adds depends-open:<ids> (stage not Done under `dependency_open`; Parked and
Stale block), depends-struck:<id>, depends-unknown:<id> and depends-cycle:<ids>. A caller that
passes no dep_states (None) gets the pre-DEPS-01 behaviour unchanged.

Entry = a title line plus its body. Title forms: a heading `^#{2,4} ` or a
top-level list item `^- **…**` (its title is the bold text only). A heading entry ends at the next heading of equal
or higher level; a list entry ends at the next top-level list item or any heading.
Entries nest: a `### US-…` story inside `## Ready` is an entry of its own.
The selector matches TITLE LINES ONLY: an id (US-XXX-NN) as a whole word, or —
when the argument is not an id — a case-sensitive substring of the title text.

Score lines (normal/heavy tracks): one per panel named by panel_policy.resolve():
`<name>-panel: <score> (<YYYY-MM-DD>, body:<12-hex>)`. Track `none` (trivial change, see
scripts/panel_policy.py) keeps the structural checks and needs no score line. A missing or
stale scripts/panel_policy_data/projects.json fails every story `policy-unavailable`.
The digest is SHA-256 of the linked spec's text above its first `## Duo review`
or `## Codex review` heading, recomputed from the working tree; mismatch = stale-score.
The spec is the first `](….md)` link inside the entry, resolved from the BACKLOG's dir.
A link inside an inline code span (`` `[title](file.md)` ``) is quoted text, not a spec link.
An entry with no spec link is scored on its own text instead: the digest is SHA-256 of
the entry's lines minus score lines and the `**State:**` line (a state flip is not a
content change), the title's trailing age counter (`[16d]`) dropped, trailing
whitespace dropped.
Both digests hash the text with every ledger id (Q<n>, R<n>, KP-<n>[a-z], and both ends of an
id range) replaced by one placeholder, so git-land's ledger renumber is not a content change
(US-GOV-DORQNORM-01). A score line written before that carries the legacy hash (no
normalisation); the gate accepts a body: equal to either, writers emit the normalised one.
When the entry body has no user story but links a spec, US/AC are counted in the spec
(a multi-story spec's per-story coverage is what the panel score attests).

`--skip-score`: structural checks only. 00_Governance/scripts/backlog_dor_pipeline.py
runs the full check and routes score-only failures to its panel stage, which writes
the score line (`score_digest()` is the shared digest).
Vendored byte-identical at 00_Governance/scripts/dor_gate.py — edit both.
Stdlib only. Never edits anything.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import panel_policy  # vendored sibling; see panel_policy.py docstring
except ImportError:  # pragma: no cover — a broken landing; the gate fails closed on it
    panel_policy = None

# Ids have one or more segments: US-W-01, US-SH2-01, US-GOV-DEBT-41, US-SVG-W2TESTS-01.
ID_PAT = r"US-[A-Z0-9]+(?:-[A-Z0-9]+)*-[0-9]+"
ID_RE = re.compile(rf"\b{ID_PAT}\b")
FULL_ID_RE = re.compile(rf"^{ID_PAT}$")
HEADING_RE = re.compile(r"^(#{2,4}) (.*)$")
LIST_TITLE_RE = re.compile(r"^- (?:~~)?\*\*(.+?)\*\*")
TOP_ITEM_RE = re.compile(r"^(?:- |\d+\. )")
TAG_RE = re.compile(r"`\[([^\]]+)\]`")
# Anchored to the start of a line (all 196 live score lines started at column 0, measured
# 2026-12-11), so score-shaped text inside an AC, a quote or a footer is never read as a
# score line — and, since entry_digest keys on this same pattern, such text is hashed like
# any other body line. The optional `, inherited:<id>` token marks the line as the child's
# snapshot of its original's recorded verdict (US-PLANE-RECUT-PANEL-INHERIT-01 AC-01).
PANEL_SCORE_RE = re.compile(
    r"^(?P<panel>[a-z][a-z0-9]*(?:-[a-z0-9]+)*-panel): (?P<score>\d+(?:\.\d+)?) "
    rf"\((?P<date>\d{{4}}-\d{{2}}-\d{{2}}), body:(?P<digest>[0-9a-f]{{12}})"
    rf"(?:, inherited:(?P<inherited>{ID_PAT}))?\)", re.M)
SCORE_RE = PANEL_SCORE_RE  # kept name: backlog_dor_pipeline / dor_score_write use .search() only
LINK_RE = re.compile(r"\]\(([^)\s]+\.md)\)")
# An AC that quotes a line shape (`- [title](file.md) — hook`) is not a spec link: matched
# raw it failed US-GOV-MEMRETIRE-01 `spec-missing:file.md` (2026-12-04), and a superseded
# AC block keeps the quote, so rewording the live AC could not clear it.
CODE_SPAN_RE = re.compile(r"`[^`\n]*`")
US_ID_LINE_RE = re.compile(rf"^\s*(?:#{{2,4}} |\*\*|- \*\*)?{ID_PAT}\b")
AS_A_RE = re.compile(r"\bAs an?\**\s.*\bI want\b", re.IGNORECASE)
# The narrative layout backlog_add.py writes puts "I want" on the line after "As a":
AS_A_HEAD_RE = re.compile(r"^\s*\**As an?\**\s", re.IGNORECASE)
I_WANT_LINE_RE = re.compile(r"^\s*\**I want\b", re.IGNORECASE)
AC_RE = re.compile(r"^\s*- (?:\[[ x]\] )?(?:\*\*)?AC-\d+", re.IGNORECASE)
# Operator rule 2026-12-04: every AC is provable within hours, in the implementing session.
# Wording whose proof waits on the calendar fails the gate ("three consecutive scheduled
# runs", "over the first 6 days", "on the 7th day"). Baseline data ("7 days to <date>") and
# "the next scheduled run" do not match. A watch over days belongs in an alert, not an AC.
_N = r"(?:\d+|two|three|four|five|six|seven|several|many)"
AC_SPANS_DAYS_RE = re.compile(
    rf"\b{_N}\s+consecutive\s+(?:\w+\s+)?(?:runs?|nights?|days?|weeks?|reports?)\b"
    rf"|\bconsecutive\s+(?:scheduled|daily|nightly|weekly)\b"
    rf"|\bover\s+the\s+(?:first|next|last)\s+{_N}\s+(?:full\s+)?(?:days|weeks)\b"
    rf"|\bon\s+the\s+\d+(?:st|nd|rd|th)\s+day\b|\bday\s+\d+\s+after\b"
    rf"|\b{_N}\s+(?:full\s+)?(?:days|weeks)\s+after\b|\bfor\s+{_N}\s+(?:full\s+)?(?:days|weeks)\b",
    re.IGNORECASE)
# A span right after a bound ("expires no more than 90 days after") specifies the code, and
# one right after a past-tense verb ("stayed silent for 10 days") reports history: neither
# is a proof that waits. Backlog sweep 2026-12-04: 3 of 5 hits were these.
_SPAN_EXEMPT_BEFORE_RE = re.compile(
    r"\b(?:no\s+more\s+than|at\s+most|less\s+than"
    r"|stayed|was|were|went|had\s+been)\b[\w\s-]{0,16}$", re.IGNORECASE)


def _spans_days(line):
    return any(not _SPAN_EXEMPT_BEFORE_RE.search(line[:m.start()])
               for m in AC_SPANS_DAYS_RE.finditer(line))
REVIEW_MARKERS = ("\n## Duo review", "\n## Codex review")
THRESHOLD = 7.0
LITE_LINES = {  # reason-suffix -> phrase that must appear (case-insensitive)
    "root-cause": "root cause",
    "fix-plan": "fix plan",
    "regression-test": "regression test",
    "no-constraint-violations": "constraint",
    "estimate": "estimate",
}

# Agent-ready rules (US-PLANE-04): a story an unattended session cannot close fails the gate.
AGENT_READY_PREFIXES = ("too-many-acs:", "effort:", "no-verify:", "multi-project:",
                        "open-question:", "outward-step:", "no-value-or-enabler",
                        "scrummaster-needs-enabler-and-metric", "config-unreadable:",
                        "depends-open:", "depends-struck:", "depends-unknown:", "depends-cycle:")
AGENT_READY_DEFAULTS = {"max_acs": 4, "efforts": ["S", "M"], "verify_key": "verify", "enabled": True}
OUTWARD_WORDS = ("publish", "deploy", "rotate", "rotation", "rsync", "lftp", "ftp", "upload", "DNS", "cutover")
OUTWARD_RE = re.compile(r"\b(?:" + "|".join(map(re.escape, OUTWARD_WORDS)) + r")\b", re.IGNORECASE)
PROJECT_TAG_RE = re.compile(r"^\d{2}_[A-Za-z0-9_-]+$")
OPEN_Q_RE = re.compile(r"\bq:")
BLOCKQUOTE_RE = re.compile(r"^\s*>")  # archived history and comments: never live story text
ASSUMPTION_RE = re.compile(r"^\s*- A-\d+\b")
METRIC_RE = re.compile(r"^\*\*Metric:\*\*\s+\S+\s+from\s+\S.*\s+toward\s+\S")
ENABLER_RE = re.compile(r"^\*\*Enabler of:\*\*\s+US-")
TAGS_MARKER, EFFORT_MARKER = "**Tags:**", "**Effort:**"


@dataclass
class Entry:
    title: str
    lines: list[str]
    start: int  # 1-based line of the title

    @property
    def body(self) -> str:
        return "\n".join(self.lines)


@dataclass
class Result:
    story: str
    track: str
    reasons: list[str] = field(default_factory=list)
    counts: dict = field(default_factory=lambda: {"us": 0, "ac": 0})
    panels: list[str] = field(default_factory=list)
    lenses: list[str] = field(default_factory=list)
    policy_basis: str = ""
    config: str = ""  # DOR-CONFIG: the plane.yaml path, or `defaults`

    @property
    def passed(self) -> bool:
        return not self.reasons


def _entries(lines: list[str]) -> list[Entry]:
    """Every title line starts an entry; entries nest (a ### story inside ## Ready)."""
    out: list[Entry] = []
    n = len(lines)
    for i in range(n):
        h = HEADING_RE.match(lines[i])
        l = LIST_TITLE_RE.match(lines[i])
        if not (h or l):
            continue
        if h:
            level = len(h.group(1))
            j = i + 1
            while j < n:
                h2 = HEADING_RE.match(lines[j])
                if h2 and len(h2.group(1)) <= level:
                    break
                j += 1
            title = h.group(2)
        else:
            j = i + 1
            while j < n and not (HEADING_RE.match(lines[j]) or TOP_ITEM_RE.match(lines[j])):
                j += 1
            title = l.group(1)  # the bold text only: body bullets quoting an id are not titles
        out.append(Entry(title=title, lines=lines[i:j], start=i + 1))
    return out


def _select(entries: list[Entry], selector: str) -> tuple[Entry | None, str | None]:
    if FULL_ID_RE.match(selector):
        hits = [e for e in entries if any(m.group(0) == selector for m in ID_RE.finditer(e.title))]
        # An entry OWNS the id when its title starts with it (heading shape `<ID>: <text>`,
        # matched anchored and compared whole, so US-GOV-1 never claims US-GOV-11). A story
        # merely QUOTING the id later in its title ("… proven on <ID> …") must not make the
        # owner ambiguous: US-PLANE-RECUT-SPLIT-01's title quotes US-CLIREG-VOCAB-OP-01 and
        # broke inherit_panels with ambiguous-id (2026-12-12). Two owners stay ambiguous.
        own = [e for e in hits
               if (m := ID_RE.match(e.title)) is not None and m.group(0) == selector]
        if len(own) == 1:
            hits = own
    else:
        hits = [e for e in entries if selector in e.title]
    if not hits:
        return None, "not-found"
    if len(hits) > 1:
        return None, "ambiguous-id"
    return hits[0], None


def _track(entry: Entry, override: str | None, policy_track: str | None) -> str:
    if override:
        return override
    tags = {t.lower() for t in TAG_RE.findall(entry.lines[0])}
    if "hotfix" in tags:
        return "hotfix"
    if "bug" in tags:
        return "bug-lite"
    return policy_track or "normal"


# Ledger ids that git-land renumbers on land: Q<n> (DECISIONS.md), R<n> (RESEARCH.md),
# KP-<n>[a-z] (KNOWN_PATTERNS.md). Boundaries duplicated from 00_Governance
# scripts/ledger_renumber.py:47-48 (_BEFORE/_AFTER), which this vendored file cannot import;
# 00_Governance tests/test_dor_ledger_token_parity.py keeps the two in step.
LEDGER_ID_BEFORE = r"(?<![A-Za-z0-9-])"
LEDGER_ID_AFTER = r"(?![0-9A-Za-z])"
LEDGER_ID = r"(?:Q\d+|R\d+|KP-\d+[a-z]?)"
LEDGER_ID_RE = re.compile(LEDGER_ID_BEFORE + LEDGER_ID + LEDGER_ID_AFTER)
# A range (`Q10-Q12`, `Q10–Q12`, `Q1..Q5`, `Q1/Q2`): its second end follows a separator, which the
# single-id boundary refuses (so `US-X-Q2` stays text); a whole run of ids is matched instead.
_LEDGER_RUN_RE = re.compile(LEDGER_ID_BEFORE + LEDGER_ID
                            + r"(?:(?:-|\N{EN DASH}|\.\.|/)" + LEDGER_ID + ")*" + LEDGER_ID_AFTER)
_LEDGER_ID_BARE_RE = re.compile(LEDGER_ID)
LEDGER_PLACEHOLDER = "\x00LEDGER\x00"   # NUL-delimited: no document text equals it


def normalise_ledger_ids(text: str) -> str:
    """Every ledger id (and both ends of an id range) replaced by LEDGER_PLACEHOLDER."""
    return _LEDGER_RUN_RE.sub(lambda m: _LEDGER_ID_BARE_RE.sub(LEDGER_PLACEHOLDER, m.group(0)), text)


def _hash(text: str, legacy: bool) -> str:
    if not legacy:
        text = normalise_ledger_ids(text)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:12]


def body_digest(spec_text: str, *, legacy: bool = False) -> str:
    for m in REVIEW_MARKERS:
        if m in spec_text:
            spec_text = spec_text.split(m)[0]
            break
    return _hash(spec_text, legacy)


STATE_LINE_RE = re.compile(r"\*\*State:\*\*")
# Governance's groomer bumps a trailing age counter (`[16d]`) on 297/299 story headings
# every day; hashed as-is it made every entry score stale overnight (2026-09-27).
AGE_COUNTER_RE = re.compile(r"\s*\[\d+d\]\s*$")


def entry_digest(lines: list[str], *, legacy: bool = False) -> str:
    lines = [AGE_COUNTER_RE.sub("", lines[0])] + lines[1:] if lines else lines
    kept = [ln.rstrip() for ln in lines if not (SCORE_RE.search(ln) or STATE_LINE_RE.search(ln))]
    while kept and not kept[-1]:
        kept.pop()
    return _hash("\n".join(kept), legacy)


def _spec_link(text: str) -> re.Match | None:
    return LINK_RE.search(CODE_SPAN_RE.sub("", text))


def spec_path(entry: Entry, backlog: Path) -> Path | None:
    link = _spec_link(entry.body)
    return (backlog.parent / link.group(1)).resolve() if link else None


def score_digest(entry: Entry, backlog: Path, *, legacy: bool = False) -> str:
    """What a score line's body: field is written as — the linked spec, else the entry itself."""
    spec = spec_path(entry, backlog)
    if spec is not None and spec.exists():
        return body_digest(spec.read_text(encoding="utf-8"), legacy=legacy)
    return entry_digest(entry.lines, legacy=legacy)


def score_digests(entry: Entry, backlog: Path) -> tuple[str, str]:
    """(normalised, legacy): a score line's body: passes when it equals either."""
    return score_digest(entry, backlog), score_digest(entry, backlog, legacy=True)


def find_entry(backlog: Path, selector: str) -> tuple[Entry | None, str | None]:
    return _select(_entries(backlog.read_text(encoding="utf-8").splitlines()), selector)


def origin_tie(entry: Entry, original_id: str) -> bool:
    """True when `entry` is a re-cut child of `original_id`: its first non-blank line after
    the heading is exactly `> Origin: <original_id> re-cut, proposal <N>`, the id compared
    whole. Any other line — a later `> Origin:`, a comment-quoted copy — never counts
    (US-PLANE-RECUT-PANEL-INHERIT-01 AC-01)."""
    for ln in entry.lines[1:]:
        if not ln.strip():
            continue
        return re.fullmatch(
            rf"> Origin: {re.escape(original_id)} re-cut, proposal \d+", ln) is not None
    return False


def _count_us_ac(text: str) -> dict:
    lines = text.splitlines()
    # A story is marked by its id line; "As a … I want" counts only where no id line
    # exists, so a titled story's own "As a" sentence is not a second story.
    us_idx = [i for i, ln in enumerate(lines) if US_ID_LINE_RE.match(ln)] \
        or [i for i, ln in enumerate(lines) if AS_A_RE.search(ln)
            or (AS_A_HEAD_RE.match(ln) and i + 1 < len(lines) and I_WANT_LINE_RE.match(lines[i + 1]))]
    ac_idx = [i for i, ln in enumerate(lines) if AC_RE.match(ln)]
    return {"us": len(us_idx), "ac": len(ac_idx), "_us_idx": us_idx, "_ac_idx": ac_idx}


def _check_normal(entry: Entry, backlog: Path, res: Result, skip_score: bool, panels: list[str]) -> None:
    spec = spec_path(entry, backlog)
    if spec is not None and not spec.exists():
        res.reasons.append(f"spec-missing:{_spec_link(entry.body).group(1)}")
        spec = None

    counts = _count_us_ac(entry.body)
    source = "entry"
    if counts["us"] == 0 and spec is not None:
        counts = _count_us_ac(spec.read_text(encoding="utf-8"))
        source = "spec"
    res.counts = {"us": counts["us"], "ac": counts["ac"]}
    if counts["us"] == 0:
        res.reasons.append("no-user-story")
    elif counts["ac"] == 0:
        res.reasons.append("no-acceptance-criteria")
    elif source == "entry":
        # per-US coverage: every US segment (from one US line to the next) holds >= 1 AC
        us_idx, ac_idx = counts["_us_idx"], counts["_ac_idx"]
        bounds = us_idx + [10**9]
        for k, s in enumerate(us_idx):
            if not any(s < a < bounds[k + 1] for a in ac_idx):
                res.reasons.append(f"us-without-ac:{k + 1}")
    for ln in entry.body.splitlines():
        if AC_RE.match(ln) and _spans_days(ln):
            ac_id = re.search(r"AC-\d+", ln, re.IGNORECASE).group(0)
            res.reasons.append(f"ac-spans-days:{ac_id}")

    if skip_score or not panels:
        return
    text = spec.read_text(encoding="utf-8") if spec else None
    digests = ((body_digest(text), body_digest(text, legacy=True)) if spec
               else (entry_digest(entry.lines), entry_digest(entry.lines, legacy=True)))
    found ={m.group("panel"): m for m in PANEL_SCORE_RE.finditer(entry.body)}
    own_id = next((i.group(0) for i in ID_RE.finditer(entry.title)), None)
    for panel in panels:
        m = found.get(panel)
        tag = "" if panel == "spec-panel" else f":{panel}"   # spec-panel reasons keep their old spelling
        if not m:
            res.reasons.append("no-score" if panel == "spec-panel" else f"missing-panel:{panel}")
            continue
        score = float(m.group("score"))
        if score < THRESHOLD:
            res.reasons.append(f"score-below-{THRESHOLD}{tag}:{score}")
        if m.group("inherited"):
            # The child's snapshot of its original's recorded verdict: Origin tie and the
            # threshold above only — neither the original nor any body digest is consulted,
            # and the line is not validated transitively (PANEL-INHERIT-01 AC-01).
            inherited = m.group("inherited")
            if inherited == own_id or not origin_tie(entry, inherited):
                res.reasons.append("stale-score:inherited")
        elif m.group("digest") not in digests:
            res.reasons.append(f"stale-score{tag}")


def _check_lite(entry: Entry, res: Result, hotfix: bool) -> None:
    low = entry.body.lower()
    if hotfix and "`[hotfix]`" not in entry.lines[0]:
        res.reasons.append("missing-hotfix-tag")
    for suffix, phrase in LITE_LINES.items():
        if phrase not in low:
            res.reasons.append(f"dor-lite-missing:{suffix}")


def _outside_code(line: str, marker: str) -> int:
    """Index of the first `marker` in `line` outside an inline code span, else -1."""
    spans = [m.span() for m in CODE_SPAN_RE.finditer(line)]
    i = line.find(marker)
    while i != -1 and any(a <= i < b for a, b in spans):
        i = line.find(marker, i + 1)
    return i


def story_tags(entry_lines: list[str]) -> list[str]:
    """Backticked tags on the title line plus those after the first live `**Tags:**` marker,
    as written, deduplicated, title line first. `_track()` keeps reading the title line only."""
    if not entry_lines:
        return []
    found = TAG_RE.findall(entry_lines[0])
    for ln in entry_lines:
        i = _outside_code(ln, TAGS_MARKER)
        if i != -1:
            found += TAG_RE.findall(ln[i + len(TAGS_MARKER):])
            break
    return list(dict.fromkeys(found))


def effort_value(entry_lines: list[str]) -> str | None:
    """Text after the first live `**Effort:**`, up to the next ` · `; None when absent or empty."""
    for ln in entry_lines:
        i = _outside_code(ln, EFFORT_MARKER)
        if i != -1:
            return ln[i + len(EFFORT_MARKER):].split(" · ")[0].strip() or None
    return None


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip())


def _body_end(lines: list[str], i: int) -> int:
    """End (exclusive) of line i's indented body: the first non-blank line indented at or
    below line i's level. Blank lines are skipped, not terminators."""
    j = i + 1
    while j < len(lines) and (not lines[j].strip() or _indent(lines[j]) > _indent(lines[i])):
        j += 1
    return j


def _ac_id(line: str) -> str:
    return re.search(r"AC-\d+", line, re.IGNORECASE).group(0)


# ── story dependencies (US-PLANE-DEPS-01) ────────────────────────────────────
DEPENDS_LINE_RE = re.compile(r"^\*\*Depends:\*\*\s*(.*)$")  # column-0 structured edges; `**Depends on:**` is prose
_DEP_ID_RE = re.compile(r"US-[A-Z0-9-]+")
DONE_STAGE = "Done"
STRUCK_STAGE = "Struck"


def dependency_open(stage: "str | None") -> bool:
    """The one open predicate: a dependency blocks until its stage is Done (plane DECISIONS Q239:
    Parked, Stale and Struck all block). None (unknown id) is reported separately, not here."""
    return stage != DONE_STAGE


def _split_edges(text: str) -> list[str]:
    """Comma-split outside parentheses: a note may carry commas inside ``( )``."""
    parts: list[str] = []
    depth, cur = 0, []
    for ch in text:
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth = max(0, depth - 1)
        if ch == "," and depth == 0:
            parts.append("".join(cur))
            cur = []
        else:
            cur.append(ch)
    parts.append("".join(cur))
    return parts


def _edge_ids(depends_text: str) -> list[str]:
    """The leading US-… token of each comma item (the rest of the item is its note), order kept,
    duplicates kept (the map builder drops a repeated id; the gate judges the set)."""
    ids: list[str] = []
    for item in _split_edges(depends_text):
        m = _DEP_ID_RE.match(item.strip())
        if m:
            ids.append(m.group(0))
    return ids


def depends_ids(entry_lines: list[str]) -> list[str]:
    """Ids on the entry's first column-0 `**Depends:**` line. A blockquoted history copy
    (`> > **Depends:**`) and the `**Depends on:**` prose line yield none."""
    for ln in entry_lines:
        if BLOCKQUOTE_RE.match(ln):
            continue
        m = DEPENDS_LINE_RE.match(ln)
        if m:
            return _edge_ids(m.group(1))
    return []


def _dep_eventlog_db(backlog_path: Path) -> Path:
    """eventlog.db beside the backlog, resolved to the main checkout for a linked worktree
    (the backlog_add._eventlog_db_path rule: a worktree copy is a private store). Stdlib-only:
    the worktree's `.git` file names `gitdir: <main>/.git/worktrees/<name>`."""
    here = Path(backlog_path).resolve().parent
    top = next((d for d in (here, *here.parents) if (d / ".git").exists()), None)
    if top is None or (top / ".git").is_dir():
        return here / "eventlog.db"
    try:
        text = (top / ".git").read_text(encoding="utf-8")
    except OSError:
        return here / "eventlog.db"
    m = re.match(r"gitdir:\s*(.+)", text.strip())
    gitdir = Path(m.group(1)) if m else None
    if gitdir is None or gitdir.parent.name != "worktrees" or gitdir.parents[1].name != ".git":
        return here / "eventlog.db"
    return gitdir.parents[2] / here.relative_to(top) / "eventlog.db"


def _scan_sections(path: Path) -> "tuple[dict[str, str], dict[str, list[str]]]":
    """One pass over a backlog file: (stage per story id from its `## <Stage>` section,
    Depends ids per story id). First occurrence of a duplicated id wins, like read_stories."""
    stages: dict[str, str] = {}
    edges: dict[str, list[str]] = {}
    try:
        lines = Path(path).read_text(encoding="utf-8").splitlines()
    except OSError:
        return stages, edges
    stage: "str | None" = None
    story: "str | None" = None
    for ln in lines:
        if ln.startswith("## ") and not ln.startswith("###"):
            stage, story = ln[3:].strip(), None
            continue
        if ln.startswith("### "):
            m = _DEP_ID_RE.match(ln[4:])
            story = m.group(0) if m and ln[4 + m.end():4 + m.end() + 1] == ":" else None
            if story is not None and story not in stages and stage is not None:
                stages[story] = stage
            continue
        if story is not None and story not in edges and not BLOCKQUOTE_RE.match(ln):
            dm = DEPENDS_LINE_RE.match(ln)
            if dm:
                edges[story] = _edge_ids(dm.group(1))
    return stages, edges


def _cycle_through(adj: "dict[str, list[str]]", start: str) -> "tuple[str, ...]":
    """The node path of a Depends cycle through ``start`` (start first, not repeated), else ()."""
    stack = [(start, iter(adj.get(start, ())))]
    path = [start]
    dead: set[str] = set()
    while stack:
        node, it = stack[-1]
        for nxt in it:
            if nxt == start:
                return tuple(path)
            if nxt in dead or nxt in path:
                continue
            path.append(nxt)
            stack.append((nxt, iter(adj.get(nxt, ()))))
            break
        else:
            dead.add(node)
            path.pop()
            stack.pop()
    return ()


def dependency_states(backlog_path: Path, ids: "list[str]", entry_id: "str | None" = None) -> dict:
    """``{"stages": {id: stage | None}, "cycle": (ids…)}`` for the named dependency ids.

    Stage source, in order: the main checkout's eventlog.db (last row per id, the same
    MAX(id) rule as eventlog.last), then the `## <Stage>` sections of BACKLOG.md, then
    BACKLOG-ARCHIVE.md — so a Done or archived id is known; None = unknown everywhere.
    ``cycle`` is the Depends cycle through ``entry_id`` over BACKLOG.md's live Depends
    lines, () when entry_id is None or no cycle closes."""
    backlog_path = Path(backlog_path)
    want = list(dict.fromkeys(ids))
    stages: "dict[str, str | None]" = {}
    db = _dep_eventlog_db(backlog_path)
    if want and db.exists():
        try:
            conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
            try:
                for i in want:
                    row = conn.execute(
                        "SELECT to_stage FROM event WHERE story_id=? ORDER BY id DESC LIMIT 1",
                        (i,)).fetchone()
                    if row is not None:
                        stages[i] = row[0]
            finally:
                conn.close()
        except sqlite3.Error:
            pass
    section_stages, edges = _scan_sections(backlog_path)
    missing = [i for i in want if i not in stages]
    if any(i not in section_stages for i in missing):
        arch = backlog_path.parent / "BACKLOG-ARCHIVE.md"
        arch_stages = _scan_sections(arch)[0] if arch.exists() else {}
    else:
        arch_stages = {}
    for i in missing:
        stages[i] = section_stages.get(i, arch_stages.get(i))
    cycle = _cycle_through({k: list(dict.fromkeys(v)) for k, v in edges.items()}, entry_id) if entry_id else ()
    return {"stages": stages, "cycle": cycle}


def agent_ready_reasons(entry_lines: list[str], cfg: dict, dep_states: "dict | None" = None) -> list[str]:
    """The seven agent-ready rules over the entry's own lines (never the linked spec), plus the
    dependency rules when the caller passes ``dep_states`` (``dependency_states``' shape; None
    skips them, so a pre-DEPS-01 caller is unchanged).
    Pure: applies no exemption and reads no file; the caller judges track, tag and `enabled`."""
    reasons: list[str] = []
    ac_idx = [i for i, ln in enumerate(entry_lines) if AC_RE.match(ln)]
    if len(ac_idx) > cfg["max_acs"]:
        reasons.append(f"too-many-acs:{len(ac_idx)}")
    effort = effort_value(entry_lines)
    if effort not in cfg["efforts"]:
        reasons.append(f"effort:{effort or 'unset'}")
    verify_re = re.compile(rf"^\s*- {re.escape(cfg['verify_key'])}:\s*\S")
    for i in ac_idx:
        if not any(verify_re.match(ln) for ln in entry_lines[i + 1:_body_end(entry_lines, i)]):
            reasons.append(f"no-verify:{_ac_id(entry_lines[i])}")
    projects = [t for t in story_tags(entry_lines) if PROJECT_TAG_RE.match(t)]
    if len(projects) > 1:
        reasons.append("multi-project:" + ",".join(projects))
    assumption = set()
    for i, ln in enumerate(entry_lines):
        if ASSUMPTION_RE.match(ln):
            assumption.update(range(i, _body_end(entry_lines, i)))
    # A blockquote line is archived history (a superseded AC block, a prose before/after
    # quote) or a comment: the live story cannot be edited to clear a `q:` quoted there
    # (US-PLANE-07, 2026-12-07: an A-line's `(q:` echoed in its own edit-history quote).
    reasons += [f"open-question:{i + 1}" for i, ln in enumerate(entry_lines)
                if i not in assumption and not BLOCKQUOTE_RE.match(ln)
                and OPEN_Q_RE.search(CODE_SPAN_RE.sub("", ln))]
    if len(ac_idx) >= 2:
        reasons += [f"outward-step:{_ac_id(entry_lines[i])}" for i in ac_idx if OUTWARD_RE.search(entry_lines[i])]
    # A verify that reads this story's own BACKLOG.md block can pass only on evidence the close writes,
    # and the runner's agent may not edit BACKLOG.md: such a build fails at verify or protected-path
    # (00_Governance Q3856: US-CLIREG-AUTODISCOVER-09, US-GOV-COVERAGE-05D). The id comes from the
    # heading, not ID_PAT, which misses ids ending in a letter (US-GOV-COVERAGE-05D).
    head = HEADING_RE.match(entry_lines[0]) if entry_lines else None
    own_id = head.group(2).split(":", 1)[0].strip() if head else ""
    if own_id:
        reasons += [f"self-verify:{_ac_id(entry_lines[i])}" for i in ac_idx
                    if any(verify_re.match(ln) and "BACKLOG.md" in ln and own_id in ln
                           for ln in entry_lines[i + 1:_body_end(entry_lines, i)])]
    if not any(METRIC_RE.match(ln) or ENABLER_RE.match(ln) for ln in entry_lines):
        reasons.append("no-value-or-enabler")
    # US-PLANE-09B AC-02: a scrummaster-filed story must carry BOTH value lines, not
    # either one — its metric clause is what the weekly review reads back.
    if "scrummaster" in story_tags(entry_lines) and not (
            any(METRIC_RE.match(ln) for ln in entry_lines)
            and any(ENABLER_RE.match(ln) for ln in entry_lines)):
        reasons.append("scrummaster-needs-enabler-and-metric")
    if dep_states is not None:
        stages = dep_states.get("stages", {})
        open_ids = [i for i in sorted(stages)
                    if stages[i] is not None and stages[i] != STRUCK_STAGE and dependency_open(stages[i])]
        if open_ids:
            reasons.append("depends-open:" + ",".join(open_ids))
        reasons += [f"depends-struck:{i}" for i in sorted(stages) if stages[i] == STRUCK_STAGE]
        reasons += [f"depends-unknown:{i}" for i in sorted(stages) if stages[i] is None]
        cycle = tuple(dep_states.get("cycle") or ())
        if cycle:
            reasons.append("depends-cycle:" + ",".join(cycle))
    return reasons


class _ConfigError(ValueError):
    pass


def _strip_comment(text: str) -> str:
    text = text.strip()
    return text if text[:1] in ("'", '"') else re.sub(r"\s+#.*$", "", text)


def _scalar(text: str):
    text = text.strip()
    if not text:
        raise _ConfigError("empty value")
    if text[0] in "\"'":
        if len(text) < 2 or text[-1] != text[0]:
            raise _ConfigError(f"unclosed quote: {text}")
        return text[1:-1]
    if text[0] in "[]{}&*!|>%@`":
        raise _ConfigError(f"unsupported value: {text}")
    if text in ("true", "false"):
        return text == "true"
    return int(text) if re.fullmatch(r"-?\d+", text) else text


def _value(text: str):
    if text.startswith("["):
        if not text.endswith("]"):
            raise _ConfigError(f"unclosed list: {text}")
        inner = text[1:-1].strip()
        return [_scalar(x) for x in inner.split(",")] if inner else []
    return _scalar(text)


def _parse_agent_ready(text: str) -> dict:
    """The top-level `agent_ready:` block: scalars, inline lists, block lists. Every other
    top-level block is skipped unparsed. Raises _ConfigError on anything else."""
    lines = text.splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(r"agent_ready\s*:", ln)), None)
    if start is None:
        return {}
    if _strip_comment(lines[start].split(":", 1)[1]):
        raise _ConfigError("agent_ready is not a block mapping")
    out: dict = {}
    key_indent, pending = None, None
    for ln in lines[start + 1:]:
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        ind = _indent(ln)
        if ind == 0:
            break                                   # the next column-0 key ends the block
        key_indent = ind if key_indent is None else key_indent
        if pending and (ind > key_indent or (ind == key_indent and s.startswith("-"))):
            if not (s == "-" or s.startswith("- ")):
                raise _ConfigError(f"nested mapping under {pending}")
            out[pending] = (out[pending] or []) + [_scalar(_strip_comment(s[1:]))]
            continue
        m = re.fullmatch(r"([A-Za-z_][\w-]*):(?:\s+(.*))?", s)
        if ind != key_indent or not m or m.group(1) in out:
            raise _ConfigError(f"unparsed line: {ln}")
        value = _strip_comment(m.group(2) or "")
        out[m.group(1)] = _value(value) if value else None
        pending = None if value else m.group(1)
    return out


def _validated(raw: dict) -> dict:
    cfg = dict(AGENT_READY_DEFAULTS, efforts=list(AGENT_READY_DEFAULTS["efforts"]))
    cfg.update(raw)
    if type(cfg["max_acs"]) is not int or cfg["max_acs"] < 1:
        raise _ConfigError("max_acs must be a positive integer")
    if not isinstance(cfg["efforts"], list) or not all(isinstance(e, str) and e for e in cfg["efforts"]):
        raise _ConfigError("efforts must be a list of non-empty strings")
    if not isinstance(cfg["verify_key"], str) or not cfg["verify_key"]:
        raise _ConfigError("verify_key must be a non-empty string")
    if type(cfg["enabled"]) is not bool:
        raise _ConfigError("enabled must be true or false")
    return cfg


def plane_yaml_path(backlog: Path) -> Path:
    return Path(backlog).parent / "roadmap" / "plane.yaml"


def load_agent_ready_config(backlog: Path) -> tuple[dict | None, str]:
    """(cfg, label) from <dir of backlog>/roadmap/plane.yaml, read with a stdlib parser.
    cfg None = unreadable (fail closed); label = the path when the file exists, else `defaults`."""
    path = plane_yaml_path(backlog)
    try:
        text = path.read_text(encoding="utf-8")
    except (FileNotFoundError, NotADirectoryError):
        return _validated({}), "defaults"
    except (OSError, UnicodeDecodeError):
        return None, str(path)
    try:
        return _validated(_parse_agent_ready(text)), str(path)
    except _ConfigError:
        return None, str(path)


def agent_ready_digest(entry_lines: list[str], backlog: Path, *, legacy: bool = False,
                       dep_states: "dict | None" = None) -> str:
    """Changes whenever the agent-ready verdict may change: the entry text (no State line, ledger
    ids normalised unless legacy), the Effort value, the tags, plane.yaml's bytes (`defaults`
    absent, `unreadable`) and — when the caller passes ``dep_states`` with any stage or cycle —
    the sorted id=stage pairs, so a NEEDS-REWORK story is re-judged after its prerequisite
    closes (US-PLANE-DEPS-01). A dep-less story's digest is unchanged. Never raises."""
    try:
        conf = b"file:" + plane_yaml_path(backlog).read_bytes()
    except (FileNotFoundError, NotADirectoryError):
        conf = b"defaults"
    except OSError:
        conf = b"unreadable"
    h = hashlib.sha256()
    for part in (entry_digest(entry_lines, legacy=legacy), effort_value(entry_lines) or "", ",".join(story_tags(entry_lines))):
        h.update(part.encode("utf-8") + b"\0")
    if dep_states and (dep_states.get("stages") or dep_states.get("cycle")):
        stages = dep_states.get("stages", {})
        pairs = ",".join(f"{i}={stages[i] or 'unknown'}" for i in sorted(stages))
        h.update(f"deps:{pairs};cycle:{','.join(dep_states.get('cycle') or ())}".encode("utf-8") + b"\0")
    h.update(conf)
    return h.hexdigest()[:12]


def check(backlog: Path, selector: str, *, track: str | None, skip_score: bool) -> tuple[int, Result]:
    cfg, label = load_agent_ready_config(backlog)       # read on every run, so DOR-CONFIG always prints
    code, res = _check(backlog, selector, track=track, skip_score=skip_score, cfg=cfg, label=label)
    res.config = f"{label} (agent-ready off)" if cfg is not None and cfg["enabled"] is False else label
    return code, res


def _check(backlog: Path, selector: str, *, track: str | None, skip_score: bool,
           cfg: dict | None, label: str) -> tuple[int, Result]:
    entry, err = find_entry(backlog, selector)
    if entry is None:
        return 2, Result(story=selector, track=track or "unknown", reasons=[err])
    story = next((m.group(0) for m in ID_RE.finditer(entry.title)), selector)
    if panel_policy is None:
        return 1, Result(story=story, track=track or "unknown", reasons=["policy-unavailable"])
    try:
        projects = panel_policy.load_projects()           # eager: a stale/missing table fails every story
        si = panel_policy.story_input(backlog, selector)
        text, tags = (si[1], si[2]) if si else (entry.body, set())
        key_reasons: list[str] = []
        key = panel_policy.project_key(backlog, story_id=si[0] if si else story, projects=projects,
                                       reasons=key_reasons)
        pol = panel_policy.resolve(text, key, title_tags=tags,
                                   projects=projects, repo_root=backlog.parent)
        pol.reasons += key_reasons
    except panel_policy.PolicyUnavailable:
        return 1, Result(story=story, track=track or "unknown", reasons=["policy-unavailable"])
    t = _track(entry, track, pol.track)
    res = Result(story=story, track=t, panels=pol.panels if t in ("normal", "heavy") else [],
                 lenses=pol.lenses if t in ("normal", "heavy") else [], policy_basis=pol.basis)
    if t == "none":
        _check_normal(entry, backlog, res, True, [])
    elif t in ("normal", "heavy"):
        _check_normal(entry, backlog, res, skip_score, res.panels or ["spec-panel"])
    elif t == "bug-lite":
        _check_lite(entry, res, hotfix=False)
    elif t == "hotfix":
        _check_lite(entry, res, hotfix=True)
    else:
        return 2, Result(story=story, track=t, reasons=[f"unknown-track:{t}"])
    # Agent-ready rules: tracks normal/heavy/none, not `operator`-tagged, repo not switched off.
    # The exemptions skip only these reasons; every structural reason above still ran.
    if t in ("none", "normal", "heavy") and "operator" not in {x.lower() for x in story_tags(entry.lines)}:
        if cfg is None:
            res.reasons.append(f"config-unreadable:{label}")
        elif cfg["enabled"]:
            ids = depends_ids(entry.lines)
            dep_states = dependency_states(backlog, ids, entry_id=story) if ids else None
            res.reasons.extend(agent_ready_reasons(entry.lines, cfg, dep_states=dep_states))
    return (0 if res.passed else 1), res


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("backlog", type=Path)
    ap.add_argument("selector", help="US-XXX-NN, or a title substring")
    ap.add_argument("--track", choices=("none", "normal", "heavy", "bug-lite", "hotfix"))
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--skip-score", action="store_true",
                    help="structural checks only (for pipelines that run the panel afterwards)")
    a = ap.parse_args(argv)
    if not a.backlog.exists():
        print(f"not-found: {a.backlog}", file=sys.stderr)
        return 2
    code, res = check(a.backlog, a.selector, track=a.track, skip_score=a.skip_score)
    if a.json:
        print(json.dumps({"story": res.story, "track": res.track, "pass": res.passed,
                          "reasons": res.reasons, "counts": res.counts, "panels": res.panels,
                          "lenses": res.lenses, "policy_basis": res.policy_basis, "config": res.config}))
        return code
    for r in res.reasons:
        print(f"FAIL {r}")
    print(f"DOR-CONFIG: {res.config}")
    print("DOR-VERDICT: PASS" if code == 0 else f"DOR-VERDICT: FAIL: {res.reasons[0]}")
    return code


if __name__ == "__main__":
    sys.exit(main())
