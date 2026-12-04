"""dor_gate.py — executable Definition of Ready (US-SH2-02 AC-1/AC-2).
One pass + one fail per track, stale score, ambiguous id, section transition,
mixed title forms, body cross-reference. Fixtures under tests/fixtures/backlog_*.md.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / "scripts" / "dor_gate.py"
FIX = ROOT / "tests" / "fixtures"


def body_digest(spec: Path) -> str:
    text = spec.read_text(encoding="utf-8")
    for marker in ("\n## Duo review", "\n## Codex review"):
        if marker in text:
            text = text.split(marker)[0]
            break
    return hashlib.sha256(text.encode()).hexdigest()[:12]


@pytest.fixture
def work(tmp_path):
    """Copy fixtures into tmp_path and fill DIGEST so the score matches spec_ok.md."""
    for p in FIX.glob("*.md"):
        shutil.copy(p, tmp_path / p.name)
    d = body_digest(tmp_path / "spec_ok.md")
    for p in tmp_path.glob("backlog_*.md"):
        p.write_text(p.read_text().replace("DIGEST", d))
    return tmp_path


def run(backlog: Path, selector: str, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(GATE), str(backlog), selector, "--json", *extra],
                          capture_output=True, text=True)


def verdict(r):
    return json.loads(r.stdout.splitlines()[0])


def test_normal_pass(work):
    r = run(work / "backlog_normal_pass.md", "Widget — the epic")
    assert r.returncode == 0, r.stdout + r.stderr
    v = verdict(r)
    assert v["pass"] is True and v["track"] == "normal" and v["reasons"] == []


def test_normal_fail_low_score_and_no_link(work):
    """No link: the score attests the entry's own text, and the spec digest here does not match it."""
    r = run(work / "backlog_normal_fail.md", "Widget — the epic")
    assert r.returncode == 1
    reasons = verdict(r)["reasons"]
    assert any(x.startswith("score-below-7.0") for x in reasons)
    assert "stale-score" in reasons


ENTRY_STORY = ("# BACKLOG\n\n## Ready\n\n### US-E-01: Entry-scored story [15d]\n"
               "**As a** user, **I want** x, **so that** y.\n- [ ] AC-01: checkable\n"
               "spec-panel: 7.5 (2026-09-27, body:000000000000)\n\n**Priority:** P2 · **State:** Ready\n")


def test_entry_score_without_spec_link(tmp_path):
    sys.path.insert(0, str(GATE.parent))
    import dor_gate
    backlog = tmp_path / "BACKLOG.md"
    backlog.write_text(ENTRY_STORY)
    entry, _ = dor_gate.find_entry(backlog, "US-E-01")
    backlog.write_text(ENTRY_STORY.replace("000000000000", dor_gate.score_digest(entry, backlog)))
    assert run(backlog, "US-E-01").returncode == 0
    backlog.write_text(backlog.read_text().replace("**State:** Ready", "**State:** Done"))
    assert run(backlog, "US-E-01").returncode == 0, "a State flip is not a content change"
    backlog.write_text(backlog.read_text().replace("[15d]", "[16d]"))
    assert run(backlog, "US-E-01").returncode == 0, "the daily age-counter bump is not a content change"
    backlog.write_text(backlog.read_text().replace("AC-01: checkable", "AC-01: checkable twice"))
    assert "stale-score" in verdict(run(backlog, "US-E-01"))["reasons"]


def test_link_inside_code_span_is_not_a_spec_link(tmp_path):
    """An AC quoting a line shape (`- [title](file.md) — hook`) must not be read as the spec."""
    sys.path.insert(0, str(GATE.parent))
    import dor_gate
    backlog = tmp_path / "BACKLOG.md"
    backlog.write_text(ENTRY_STORY.replace("checkable", "matches `- [title](file.md) — hook` lines"))
    entry, _ = dor_gate.find_entry(backlog, "US-E-01")
    assert dor_gate.spec_path(entry, backlog) is None
    backlog.write_text(backlog.read_text().replace("000000000000", dor_gate.score_digest(entry, backlog)))
    assert run(backlog, "US-E-01").returncode == 0, "no spec-missing:file.md"


def test_stale_score_after_uncommitted_body_edit(work):
    spec = work / "spec_ok.md"
    spec.write_text(spec.read_text().replace("- AC-2: the widget persists.", "- AC-2: the widget persists forever."))
    r = run(work / "backlog_normal_pass.md", "Widget — the epic")
    assert r.returncode == 1
    assert "stale-score" in verdict(r)["reasons"]


def test_appending_a_review_round_keeps_score_valid(work):
    spec = work / "spec_ok.md"
    spec.write_text(spec.read_text() + "\n## Codex review — round 2\nmore notes\n")
    assert run(work / "backlog_normal_pass.md", "Widget — the epic").returncode == 0


def test_buglite_pass(work):
    r = run(work / "backlog_buglite_pass.md", "Crash on save")
    assert r.returncode == 0, r.stdout
    assert verdict(r)["track"] == "bug-lite"


def test_buglite_fail_names_each_missing_line(work):
    r = run(work / "backlog_buglite_fail.md", "Crash on save")
    assert r.returncode == 1
    reasons = verdict(r)["reasons"]
    assert "dor-lite-missing:regression-test" in reasons
    assert "dor-lite-missing:estimate" in reasons


def test_hotfix_pass(work):
    r = run(work / "backlog_hotfix_pass.md", "Crash on save")
    assert r.returncode == 0, r.stdout
    assert verdict(r)["track"] == "hotfix"


def test_hotfix_fail(work):
    r = run(work / "backlog_hotfix_fail.md", "Crash on save")
    assert r.returncode == 1
    assert "dor-lite-missing:root-cause" in verdict(r)["reasons"]


def test_track_override(work):
    r = run(work / "backlog_buglite_pass.md", "Crash on save", "--track", "normal")
    assert r.returncode == 1  # a bug entry judged as a feature has no US/score
    assert verdict(r)["track"] == "normal"


def test_ambiguous_id_exit_2(work):
    r = run(work / "backlog_ambiguous.md", "US-A-01")
    assert r.returncode == 2
    assert verdict(r)["reasons"] == ["ambiguous-id"]


def test_not_found_exit_2(work):
    r = run(work / "backlog_normal_pass.md", "US-NOPE-99")
    assert r.returncode == 2
    assert verdict(r)["reasons"] == ["not-found"]


def test_section_transition_not_absorbed(work):
    r = run(work / "backlog_section_transition.md", "US-T-01", "--skip-score")
    v = verdict(r)
    assert r.returncode == 0, r.stdout
    assert v["counts"]["ac"] == 1, "AC-99 under ## Critical Path was absorbed into the story"


def test_mixed_title_forms(work):
    assert run(work / "backlog_mixed.md", "US-M-01", "--skip-score").returncode == 0
    assert run(work / "backlog_mixed.md", "List form").returncode == 0


def test_body_crossref_does_not_count_as_title(work):
    r = run(work / "backlog_crossref.md", "US-X-01", "--skip-score")
    assert r.returncode == 0, r.stdout
    assert verdict(r)["story"] == "US-X-01"


def test_skip_score_only_skips_score(work):
    # backlog_normal_fail.md has no spec link: with the score skipped the entry still
    # has no US/AC of its own and nothing to read them from.
    r = run(work / "backlog_normal_fail.md", "Widget — the epic", "--skip-score")
    assert r.returncode == 1, r.stdout
    assert verdict(r)["reasons"] == ["no-user-story"]


def test_human_output_ends_with_verdict_line(work):
    r = subprocess.run([sys.executable, str(GATE), str(work / "backlog_buglite_fail.md"), "Crash on save"],
                       capture_output=True, text=True)
    assert r.returncode == 1
    assert r.stdout.rstrip().splitlines()[-1].startswith("DOR-VERDICT: FAIL: dor-lite-missing:")


def test_multi_segment_id_and_body_bullets_mentioning_it(work):
    """Governance ids have several segments (US-GOV-DEBT-41) and story bodies hold
    `- **X** — … US-GOV-DEBT-41/…` bullets. Live run 2026-09-26: 26/39 Governance stories
    failed no-user-story and one was ambiguous-id until both were handled."""
    r = run(work / "backlog_multiseg.md", "US-GOV-DEBT-41", "--skip-score")
    v = verdict(r)
    assert r.returncode == 0, r.stdout
    assert v["story"] == "US-GOV-DEBT-41" and v["counts"] == {"us": 1, "ac": 1}


def test_narrative_over_three_lines_counts_for_an_id_without_a_number(tmp_path):
    """An epic anchor (US-PLANE-LANES-EPIC) has no id line the gate knows, so the story is found by its
    "As a … I want" sentence. backlog_add.py narrative writes that over three lines; 2026-12-04 two
    anchors failed no-user-story on it."""
    b = tmp_path / "BACKLOG.md"
    b.write_text("# BACKLOG\n\n## Refining\n\n### US-X-LANES-EPIC: [EPIC] lanes `[trivial]`\n\n"
                 "**As a** solo operator,\n**I want** lanes,\n**so that** order shows.\n\n"
                 "- [ ] AC-01: children closed\n\n**State:** Refining\n")
    r = run(b, "US-X-LANES-EPIC")
    assert verdict(r)["counts"] == {"us": 1, "ac": 1}, r.stdout
    assert "no-user-story" not in verdict(r)["reasons"]


TRIVIAL_STORY = ("# BACKLOG\n\n## Ready\n\n### US-N-01: Add a --quiet flag `[trivial]`\n"
                 "**As a** user, **I want** a flag, **so that** less noise.\n- [ ] AC-01: flag exists\n\n**State:** Ready\n")
HEAVY_STORY = ("# BACKLOG\n\n## Ready\n\n### US-H-01: Introduce a new table for runs\n"
               "**As a** user, **I want** runs persisted, **so that** history.\n- [ ] AC-01: table exists\n"
               "spec-panel: 8.0 (2026-11-08, body:000000000000)\n\n**State:** Ready\n")


def test_track_none_skips_score_keeps_structure(tmp_path):
    b = tmp_path / "BACKLOG.md"
    b.write_text(TRIVIAL_STORY)
    r = run(b, "US-N-01")
    assert r.returncode == 0, r.stdout
    v = verdict(r)
    assert v["track"] == "none" and v["panels"] == [] and v["reasons"] == []
    b.write_text(TRIVIAL_STORY.replace("- [ ] AC-01: flag exists\n", ""))
    assert verdict(run(b, "US-N-01"))["reasons"] == ["no-acceptance-criteria"]


def test_heavy_story_needs_architecture_score(tmp_path):
    sys.path.insert(0, str(GATE.parent))
    import dor_gate
    b = tmp_path / "BACKLOG.md"
    b.write_text(HEAVY_STORY)
    entry, _ = dor_gate.find_entry(b, "US-H-01")
    b.write_text(HEAVY_STORY.replace("000000000000", dor_gate.score_digest(entry, b)))
    r = run(b, "US-H-01")
    assert r.returncode == 1
    v = verdict(r)
    assert v["track"] == "heavy" and v["panels"] == ["spec-panel", "architecture-panel"]
    assert v["reasons"] == ["missing-panel:architecture-panel"]
    d = dor_gate.score_digest(entry, b)
    b.write_text(b.read_text().replace("**State:** Ready", f"architecture-panel: 7.5 (2026-11-08, body:{d})\n\n**State:** Ready"))
    assert run(b, "US-H-01").returncode == 0, run(b, "US-H-01").stdout


def test_policy_unavailable_fails_closed(tmp_path, monkeypatch):
    import os
    b = tmp_path / "BACKLOG.md"
    b.write_text(TRIVIAL_STORY)
    monkeypatch.setenv("PANEL_POLICY_PROJECTS", str(tmp_path / "missing.json"))
    r = subprocess.run([sys.executable, str(GATE), str(b), "US-N-01", "--json"],
                       capture_output=True, text=True, env=dict(os.environ))
    assert r.returncode == 1
    assert verdict(r)["reasons"] == ["policy-unavailable"]


def test_track_override_none(work):
    r = run(work / "backlog_normal_fail.md", "Widget — the epic", "--track", "none")
    assert verdict(r)["track"] == "none"
    assert verdict(r)["reasons"] == ["no-user-story"]  # structure still checked


SPANS_DAYS_STORY = (
    "# BACKLOG\n\n## Ready\n\n### US-D-01: Calendar-bound story [0d]\n"
    "**As a** operator, **I want** x, **so that** y.\n"
    "- [ ] AC-01: Schedule comment cites the measured run length (median 42 min, 7 days to 2026-12-04).\n"
    "- [ ] AC-02: Three consecutive scheduled runs end with status 4.\n"
    "- [ ] AC-03: Measured over the first 6 full days after the commit, on the 7th day.\n"
    "> - [ ] AC-04: archived history line: measured 5 days after landing.\n"
    "- [ ] AC-05: The next scheduled run shows the new scheduleTime.\n"
    "- [ ] AC-06: A test injecting two consecutive failures in one request yields one error frame.\n"
    "- [ ] AC-07: The check asks for the last success; the notifiers stayed silent for 10 days.\n"
    "- [ ] AC-08: A transitional entry carries an `expires` date no more than 90 days after it is added.\n"
    "- [ ] AC-09: Two consecutive nightly reports carry the line parity n/n.\n"
    "\n**Priority:** P3 · **State:** Ready\n")


def test_ac_whose_proof_waits_on_the_calendar_fails(tmp_path):
    """Operator rule 2026-12-04: every AC is provable within hours, in the implementing session."""
    backlog = tmp_path / "BACKLOG.md"
    backlog.write_text(SPANS_DAYS_STORY)
    reasons = verdict(run(backlog, "US-D-01", "--skip-score"))["reasons"]
    assert [r for r in reasons if r.startswith("ac-spans-days")] == [
        "ac-spans-days:AC-02", "ac-spans-days:AC-03", "ac-spans-days:AC-09"]
