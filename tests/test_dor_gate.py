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


ENTRY_STORY = ("# BACKLOG\n\n## Ready\n\n### US-E-01: Entry-scored story `[operator]` [15d]\n"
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


def test_id_quoted_in_another_title_resolves_to_owner(tmp_path):
    """A full-id selector resolves to the entry whose heading owns the id, even when a
    second story quotes that id later in its title (SPLIT-01's "proven on <id>" made
    inherit_panels refuse US-CLIREG-VOCAB-OP-01 as ambiguous-id, 2026-12-12). A prefix
    owner (US-O-1 vs US-O-11) must not be claimed, and two true owners stay ambiguous."""
    sys.path.insert(0, str(GATE.parent))
    import dor_gate
    backlog = tmp_path / "BACKLOG.md"
    backlog.write_text(
        "# BACKLOG\n\n## Ready\n\n"
        "### US-O-11: Owner story `[operator]`\n"
        "**As a** user, **I want** x, **so that** y.\n- [ ] AC-01: one\n\n"
        "### US-Q-02: quoting story, proven on US-O-11 `[operator]`\n"
        "**As a** user, **I want** x, **so that** y.\n- [ ] AC-01: two\n")
    entry, err = dor_gate.find_entry(backlog, "US-O-11")
    assert err is None and entry.title.startswith("US-O-11:")
    _, err = dor_gate.find_entry(backlog, "US-O-1")   # prefix of US-O-11, owner of nothing
    assert err == "not-found"
    two_owners = backlog.read_text().replace("US-Q-02: quoting story, proven on US-O-11",
                                             "US-O-11: second owner")
    backlog.write_text(two_owners)
    _, err = dor_gate.find_entry(backlog, "US-O-11")
    assert err == "ambiguous-id"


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


TRIVIAL_STORY = ("# BACKLOG\n\n## Ready\n\n### US-N-01: Add a --quiet flag `[trivial]` `[operator]`\n"
                 "**As a** user, **I want** a flag, **so that** less noise.\n- [ ] AC-01: flag exists\n\n**State:** Ready\n")
HEAVY_STORY = ("# BACKLOG\n\n## Ready\n\n### US-H-01: Introduce a new table for runs `[operator]`\n"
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
    "# BACKLOG\n\n## Ready\n\n### US-D-01: Calendar-bound story `[operator]` [0d]\n"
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


# --- US-PLANE-04: agent-ready rules ------------------------------------------------------

def _gate():
    sys.path.insert(0, str(GATE.parent))
    import dor_gate
    return dor_gate


def _ar(reasons):
    return [r for r in reasons if r.startswith(_gate().AGENT_READY_PREFIXES)]


def human(backlog: Path, selector: str, *extra: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(GATE), str(backlog), selector, *extra],
                          capture_output=True, text=True)


def with_plane(tmp_path: Path, fixture: str, plane_yaml: str | None) -> Path:
    """A fixture copied to tmp_path/BACKLOG.md, with roadmap/plane.yaml next to it."""
    b = tmp_path / "BACKLOG.md"
    shutil.copy(FIX / fixture, b)
    if plane_yaml is not None:
        (tmp_path / "roadmap").mkdir(exist_ok=True)
        (tmp_path / "roadmap" / "plane.yaml").write_text(plane_yaml)
    return b


TWO_AC = ["### US-X-01: two", "- [ ] AC-01: a", "  - verify: x", "- [ ] AC-02: b", "  - verify: y",
          "**Enabler of:** US-Y-01", "**Effort:** S"]


@pytest.mark.parametrize("reason", [
    "too-many-acs:5",
    "effort:L",                                    # the footer's L, not the quoted `**Effort:** S`
    "no-verify:AC-02",
    "multi-project:20_agentflow,00_Governance",    # the quoted `**Tags:**` `[operator]` does not exempt
    "open-question:9",
    "outward-step:AC-03",
])
def test_agent_ready_reason(reason):
    r = run(FIX / "backlog_agent_ready_fail.md", "US-AR-01", "--skip-score")
    assert r.returncode == 1
    assert reason in verdict(r)["reasons"]


def test_open_question_skips_faq_quoted_q_and_assumptions():
    """One bare q: line counts; faq:, a quoted `q:`, an annotated A-line and a multi-line A-body do not."""
    reasons = verdict(run(FIX / "backlog_agent_ready_fail.md", "US-AR-01", "--skip-score"))["reasons"]
    assert [x for x in reasons if x.startswith("open-question:")] == ["open-question:9"]


def test_open_question_skips_blockquoted_history(tmp_path):
    """A `q:` inside a blockquote (an edit-history quote of an A-line, a comment) is archived text
    the live story cannot clear; only the bare line counts."""
    g = _gate()
    cfg, _ = g.load_agent_ready_config(tmp_path / "BACKLOG.md")
    lines = TWO_AC + ["> _Prose edited by x — reason: y_", "> > never update it  (q: who?) — Q1",
                      "> q: a comment's question", "still open q: here"]
    assert [x for x in g.agent_ready_reasons(lines, cfg) if x.startswith("open-question:")] == [
        f"open-question:{len(lines)}"]


@pytest.mark.parametrize("sid,present", [
    ("US-AR-04", True),     # no value line
    ("US-AR-05", False),    # Enabler-of an epic anchor
    ("US-AR-06", False),    # Metric line
    ("US-AR-08", True),     # malformed Metric and empty Enabler-of
    ("US-AR-09", True),     # valid Metric only in the linked spec
])
def test_no_value_or_enabler(sid, present):
    reasons = verdict(run(FIX / "backlog_agent_ready_novalue.md", sid, "--skip-score"))["reasons"]
    assert ("no-value-or-enabler" in reasons) is present, reasons


def test_agent_ready_pass_fixture_passes():
    r = run(FIX / "backlog_agent_ready_pass.md", "US-AR-02", "--skip-score")
    assert r.returncode == 0 and verdict(r)["reasons"] == [], r.stdout


def test_agent_ready_reasons_direct_default_cfg(tmp_path):
    g = _gate()
    cfg, label = g.load_agent_ready_config(tmp_path / "BACKLOG.md")
    assert label == "defaults"
    assert sorted(g.agent_ready_reasons(["### US-X-01: bare", "- [ ] AC-01: do it"], cfg)) == [
        "effort:unset", "no-value-or-enabler", "no-verify:AC-01"]


def test_agent_ready_reasons_direct_custom_cfg(tmp_path):
    g = _gate()
    cfg, _ = g.load_agent_ready_config(tmp_path / "BACKLOG.md")
    assert g.agent_ready_reasons(TWO_AC, dict(cfg, max_acs=1)) == ["too-many-acs:2"]


def test_max_acs_boundary(tmp_path):
    g = _gate()
    cfg, _ = g.load_agent_ready_config(tmp_path / "BACKLOG.md")
    four = TWO_AC[:5] + ["- [ ] AC-03: c", "  - verify: z", "- [ ] AC-04: d", "  - verify: w"] + TWO_AC[5:]
    assert g.agent_ready_reasons(four, cfg) == []
    five = four[:9] + ["- [ ] AC-05: e", "  - verify: v"] + four[9:]
    assert g.agent_ready_reasons(five, cfg) == ["too-many-acs:5"]


def test_single_ac_outward_story_is_its_own_story(tmp_path):
    g = _gate()
    cfg, _ = g.load_agent_ready_config(tmp_path / "BACKLOG.md")
    one = ["### US-X-01: ship", "- [ ] AC-01: deploy the bundle", "  - verify: x",
           "**Enabler of:** US-Y-01", "**Effort:** S"]
    assert g.agent_ready_reasons(one, cfg) == []
    two = one[:3] + ["- [ ] AC-02: b", "  - verify: y"] + one[3:]
    assert g.agent_ready_reasons(two, cfg) == ["outward-step:AC-01"]


def test_self_verify_reading_own_backlog_block_is_not_agent_ready(tmp_path):
    """00_Governance Q3856: a verify that greps BACKLOG.md for this story's own id needs close-time evidence
    the runner's agent may not write. Another story's id, or BACKLOG.md alone, does not count."""
    g = _gate()
    cfg, _ = g.load_agent_ready_config(tmp_path / "BACKLOG.md")
    own = "  - verify: `grep -c 'proposed_new' ~/projects/00_Governance/BACKLOG.md | grep US-GOV-COV-05D`"
    lines = ["### US-GOV-COV-05D: s", "- [ ] AC-01: a", "  - verify: x", "- [ ] AC-02: b", own,
             "**Enabler of:** US-Y-01", "**Effort:** S"]
    assert g.agent_ready_reasons(lines, cfg) == ["self-verify:AC-02"]
    other = own.replace("US-GOV-COV-05D`", "US-Z-01`")
    assert g.agent_ready_reasons(lines[:4] + [other] + lines[5:], cfg) == []


@pytest.mark.parametrize("sid", ["US-AR-03", "US-AR-07"])  # operator on the title / on the Tags line
def test_operator_tag_exempts(sid):
    v = verdict(run(FIX / "backlog_agent_ready_fail.md", sid, "--skip-score"))
    assert _ar(v["reasons"]) == [], v["reasons"]


@pytest.mark.parametrize("story,sid,track", [(HEAVY_STORY, "US-H-01", "heavy"),
                                             (TRIVIAL_STORY, "US-N-01", "none")])
def test_heavy_and_none_tracks_get_the_rules(tmp_path, story, sid, track):
    b = tmp_path / "BACKLOG.md"
    b.write_text(story.replace(" `[operator]`", ""))
    v = verdict(run(b, sid, "--skip-score"))
    assert v["track"] == track and "no-verify:AC-01" in v["reasons"], v


@pytest.mark.parametrize("fixture,track", [("backlog_buglite_pass.md", "bug-lite"),
                                           ("backlog_hotfix_pass.md", "hotfix")])
def test_lite_tracks_get_no_agent_ready_reasons(fixture, track):
    r = run(FIX / fixture, "Crash on save")
    v = verdict(r)
    assert r.returncode == 0 and v["track"] == track and v["reasons"] == []


def test_dor_config_defaults_line():
    r = human(FIX / "backlog_agent_ready_pass.md", "US-AR-02", "--skip-score")
    assert r.stdout.splitlines()[-2:] == ["DOR-CONFIG: defaults", "DOR-VERDICT: PASS"], r.stdout
    assert verdict(run(FIX / "backlog_agent_ready_pass.md", "US-AR-02", "--skip-score"))["config"] == "defaults"


def test_dor_config_on_not_found():
    r = run(FIX / "backlog_agent_ready_pass.md", "US-NOPE-99", "--skip-score")
    v = verdict(r)
    assert r.returncode == 2 and v["config"] == "defaults" and v["reasons"] == ["not-found"]


def test_config_override(tmp_path):
    b = with_plane(tmp_path, "backlog_agent_ready_pass.md", "agent_ready:\n  max_acs: 1\n")
    r = human(b, "US-AR-02", "--skip-score")
    assert r.returncode == 1
    assert "FAIL too-many-acs:2" in r.stdout.splitlines()
    assert f"DOR-CONFIG: {tmp_path / 'roadmap' / 'plane.yaml'}" in r.stdout.splitlines()


@pytest.mark.parametrize("plane_yaml", [
    "agent_ready: [\n",                              # parse failure
    "agent_ready:\n  max_acs: banana\n",             # wrong type
    'agent_ready:\n  enabled: "false"\n',            # quoted: a string, not the off switch
    "agent_ready:\n  enabled: false\n  efforts: [\n",  # off switch inside a broken block
])
def test_config_unreadable_fails_closed_and_skips_the_rules(tmp_path, plane_yaml):
    b = with_plane(tmp_path, "backlog_agent_ready_pass.md", plane_yaml)
    r = run(b, "US-AR-02", "--skip-score")
    assert r.returncode == 1
    assert verdict(r)["reasons"] == [f"config-unreadable:{tmp_path / 'roadmap' / 'plane.yaml'}"]


def test_config_unreadable_ignored_by_buglite(tmp_path):
    b = with_plane(tmp_path, "backlog_buglite_pass.md", "agent_ready:\n  enabled: false\n  efforts: [\n")
    assert human(b, "Crash on save").returncode == 0


def test_runner_block_is_skipped_and_block_list_parses(tmp_path):
    plane_yaml = ('runner: [\nsteps:\n    - {name: a, run: "x: y"}\n    - name: b\n      args: [1, 2]\n'
                  "agent_ready:\n  max_acs: 1\n  efforts:\n    - L\n  verify_bins: [pytest]\n")
    b = with_plane(tmp_path, "backlog_agent_ready_pass.md", plane_yaml)
    r = human(b, "US-AR-02", "--skip-score")
    out = r.stdout.splitlines()
    assert r.returncode == 1 and "FAIL too-many-acs:2" in out and "FAIL effort:M" in out
    assert not any(x.startswith("FAIL config-unreadable") for x in out)
    cfg, label = _gate().load_agent_ready_config(b)
    assert (cfg["verify_bins"], cfg["efforts"], label) == (["pytest"], ["L"], str(tmp_path / "roadmap" / "plane.yaml"))


def test_enabled_false_switches_the_rules_off(tmp_path):
    b = with_plane(tmp_path, "backlog_agent_ready_fail.md", "agent_ready:\n  enabled: false\n")
    v = verdict(run(b, "US-AR-01", "--skip-score"))
    assert _ar(v["reasons"]) == []
    assert v["config"] == f"{tmp_path / 'roadmap' / 'plane.yaml'} (agent-ready off)"


def test_agent_ready_digest_absent_present_unreadable(tmp_path):
    g = _gate()
    b = with_plane(tmp_path, "backlog_agent_ready_pass.md", None)
    entry, _ = g.find_entry(b, "US-AR-02")
    absent = g.agent_ready_digest(entry.lines, b)
    (tmp_path / "roadmap").mkdir()
    (tmp_path / "roadmap" / "plane.yaml").write_text("agent_ready:\n  max_acs: 3\n")
    present = g.agent_ready_digest(entry.lines, b)
    (tmp_path / "roadmap" / "plane.yaml").unlink()
    (tmp_path / "roadmap" / "plane.yaml").mkdir()     # exists, cannot be read as a file
    unreadable = g.agent_ready_digest(entry.lines, b)
    assert len({absent, present, unreadable}) == 3


def test_gate_runs_without_site_packages():
    """Stdlib-only contract: an `import yaml` in the gate would fail under -I -S."""
    r = subprocess.run([sys.executable, "-I", "-S", str(GATE), str(FIX / "backlog_agent_ready_pass.md"),
                        "US-AR-02", "--skip-score", "--json"], capture_output=True, text=True, cwd=ROOT)
    assert r.returncode == 0, r.stdout + r.stderr


# --- US-GOV-DORQNORM-01: ledger ids (Q/R/KP-) are normalised out of the score digest --------

LEDGER_STORY = ENTRY_STORY.replace(
    "- [ ] AC-01: checkable\n",
    "- [ ] AC-01: checkable per Q2910, R12 and KP-707b; see Q10-Q12 and US-X-Q2 and AQ5 LEDGER\n")
SPEC_STORY = ("# BACKLOG\n\n## Ready\n\n### US-S-01: Spec-scored story `[operator]` [3d]\n"
              "**As a** user, **I want** x per Q2910, **so that** y. Spec: [spec](spec.md)\n"
              "- [ ] AC-01: checkable\n"
              "spec-panel: 7.5 (2026-09-27, body:000000000000)\n\n**Priority:** P2 · **State:** Ready\n")
SPEC_TEXT = "# Spec\n\nDecided in Q2910 (range Q10-Q12). Pattern KP-707b.\n"


def _scored(tmp_path: Path, text: str, sid: str = "US-E-01") -> Path:
    """BACKLOG.md holding `text` with the placeholder score digest set to the current digest."""
    g = _gate()
    backlog = tmp_path / "BACKLOG.md"
    backlog.write_text(text)
    entry, _ = g.find_entry(backlog, sid)
    backlog.write_text(text.replace("000000000000", g.score_digest(entry, backlog)))
    assert run(backlog, sid).returncode == 0, run(backlog, sid).stdout
    return backlog


def _edit(path: Path, old: str, new: str) -> None:
    text = path.read_text()
    assert old in text, old
    path.write_text(text.replace(old, new))


def test_ledger_id_renumber_in_entry_keeps_score(tmp_path):
    b = _scored(tmp_path, LEDGER_STORY)
    _edit(b, "Q2910", "Q2917")
    assert run(b, "US-E-01").returncode == 0


def test_ledger_id_renumber_r_and_kp_keeps_score(tmp_path):
    b = _scored(tmp_path, LEDGER_STORY)
    _edit(b, "R12 and", "R31 and")
    _edit(b, "KP-707b", "KP-712")
    assert run(b, "US-E-01").returncode == 0


def test_ledger_id_renumber_in_spec_keeps_score(tmp_path):
    (tmp_path / "spec.md").write_text(SPEC_TEXT)
    b = _scored(tmp_path, SPEC_STORY, "US-S-01")
    _edit(tmp_path / "spec.md", "Q2910", "Q2917")
    assert run(b, "US-S-01").returncode == 0


def test_ledger_id_renumber_in_entry_of_spec_linked_story_keeps_score_and_agent_ready(tmp_path):
    g = _gate()
    (tmp_path / "spec.md").write_text(SPEC_TEXT)
    b = _scored(tmp_path, SPEC_STORY, "US-S-01")
    before = g.agent_ready_digest(g.find_entry(b, "US-S-01")[0].lines, b)
    _edit(b, "x per Q2910", "x per Q2917")
    assert run(b, "US-S-01").returncode == 0
    assert g.agent_ready_digest(g.find_entry(b, "US-S-01")[0].lines, b) == before


@pytest.mark.parametrize("sep", ["-", "\N{EN DASH}", "..", "/"])
@pytest.mark.parametrize("old,new", [("Q10{s}Q12", "Q20{s}Q22"), ("Q10{s}Q12", "Q10{s}Q14")])
def test_ledger_id_range_both_endpoints(tmp_path, sep, old, new):
    old, new = old.format(s=sep), new.format(s=sep)
    b = _scored(tmp_path, LEDGER_STORY.replace("Q10-Q12", old))
    _edit(b, old, new)
    assert run(b, "US-E-01").returncode == 0


def test_ledger_id_cited_swap_keeps_score_by_decision(tmp_path):
    """Accepted cost (Q2960 in 00_Governance): swapping one cited id for another is not a content change."""
    b = _scored(tmp_path, LEDGER_STORY)
    _edit(b, "Q2910", "Q2911")
    assert run(b, "US-E-01").returncode == 0


def test_ledger_id_other_word_change_still_stale(tmp_path):
    b = _scored(tmp_path, LEDGER_STORY)
    _edit(b, "checkable per", "checkable twice per")
    assert "stale-score" in verdict(run(b, "US-E-01"))["reasons"]


@pytest.mark.parametrize("old,new", [("US-X-Q2", "US-X-Q3"), ("AQ5", "AQ6"), ("KP-707b", "KP-707bc")])
def test_ledger_id_embedded_tokens_not_normalised(tmp_path, old, new):
    b = _scored(tmp_path, LEDGER_STORY)
    _edit(b, old, new)
    assert "stale-score" in verdict(run(b, "US-E-01"))["reasons"]


def test_ledger_id_literal_ledger_text_left_as_is(tmp_path):
    g = _gate()
    assert g.normalise_ledger_ids("LEDGER and \x00LEDGER\x00") == "LEDGER and \x00LEDGER\x00"
    b = _scored(tmp_path, LEDGER_STORY)
    _edit(b, "Q2910,", "LEDGER,")
    assert "stale-score" in verdict(run(b, "US-E-01"))["reasons"], "the word LEDGER is not a ledger id"


def test_ledger_id_legacy_digest_differs_on_renumber(tmp_path):
    """Positive control: the old hash does see the renumber; only the normalised one ignores it."""
    g = _gate()
    lines = LEDGER_STORY.splitlines()[4:]
    renumbered = [ln.replace("Q2910", "Q2917") for ln in lines]
    assert g.entry_digest(lines) == g.entry_digest(renumbered)
    assert g.entry_digest(lines, legacy=True) != g.entry_digest(renumbered, legacy=True)
    assert g.body_digest(SPEC_TEXT) == g.body_digest(SPEC_TEXT.replace("Q2910", "Q2917"))
    assert g.body_digest(SPEC_TEXT, legacy=True) != g.body_digest(SPEC_TEXT.replace("Q2910", "Q2917"), legacy=True)


def test_ledger_id_no_score_line_keeps_no_score(tmp_path):
    b = tmp_path / "BACKLOG.md"
    b.write_text(LEDGER_STORY.replace("spec-panel: 7.5 (2026-09-27, body:000000000000)\n", ""))
    assert "no-score" in verdict(run(b, "US-E-01"))["reasons"]


def test_ledger_id_missing_spec_keeps_spec_missing(tmp_path):
    b = tmp_path / "BACKLOG.md"
    b.write_text(SPEC_STORY)
    assert "spec-missing:spec.md" in verdict(run(b, "US-S-01"))["reasons"]


def test_legacy_digest_score_still_passes(tmp_path):
    """A score line written before the normalisation carries the legacy hash; the gate accepts it."""
    g = _gate()
    b = tmp_path / "BACKLOG.md"
    b.write_text(LEDGER_STORY)
    entry, _ = g.find_entry(b, "US-E-01")
    normalised, legacy = g.score_digests(entry, b)
    assert normalised != legacy and normalised == g.score_digest(entry, b)
    b.write_text(LEDGER_STORY.replace("000000000000", legacy))
    assert run(b, "US-E-01").returncode == 0
    _edit(b, "Q2910", "Q2917")
    assert "stale-score" in verdict(run(b, "US-E-01"))["reasons"], "a legacy score is legacy: no renumber grace"


# ── US-PLANE-RECUT-PANEL-INHERIT-01 AC-01: inherited score lines ───────────────

INHERIT_CHILD = (
    "# BACKLOG\n\n## Ready\n\n"
    "### US-IN-02: Child story carved from a re-cut `[operator]`\n"
    "> Origin: US-IN-01 re-cut, proposal 7\n\n"
    "**As a** user, **I want** the child story, **so that** the inherit cases run.\n"
    "- [ ] AC-01: checkable\n\n"
    "spec-panel: 7.9 (2026-12-11, body:abcdefabcdef, inherited:US-IN-01)\n\n"
    "**State:** Ready\n")


def test_inherited_line_valid_passes(tmp_path):
    b = tmp_path / "BACKLOG.md"
    b.write_text(INHERIT_CHILD)  # digest abcdefabcdef is nobody's: snapshot, never consulted
    r = run(b, "US-IN-02")
    assert r.returncode == 0 and verdict(r)["reasons"] == [], r.stdout


def test_inherited_origin_mismatch_is_stale(tmp_path):
    b = tmp_path / "BACKLOG.md"
    b.write_text(INHERIT_CHILD.replace("> Origin: US-IN-01 re-cut", "> Origin: US-IN-03 re-cut"))
    assert "stale-score:inherited" in verdict(run(b, "US-IN-02"))["reasons"]


def test_inherited_without_origin_line_quoted_copy_never_counts(tmp_path):
    """A child with no Origin line whose comment quotes a re-cut Origin stays stale: only the
    first non-blank line after the heading is the tie."""
    b = tmp_path / "BACKLOG.md"
    body = INHERIT_CHILD.replace("> Origin: US-IN-01 re-cut, proposal 7\n\n", "")
    body = body.replace("**State:** Ready\n",
                        "> comment 2026-12-11:\n> > Origin: US-IN-01 re-cut, proposal 7\n\n"
                        "**State:** Ready\n")
    b.write_text(body)
    assert "stale-score:inherited" in verdict(run(b, "US-IN-02"))["reasons"]


def test_inherited_prefix_id_is_stale(tmp_path):
    """The id is compared whole: a tie to US-IN-012 does not validate a token US-IN-01."""
    b = tmp_path / "BACKLOG.md"
    b.write_text(INHERIT_CHILD.replace("> Origin: US-IN-01 re-cut", "> Origin: US-IN-012 re-cut"))
    assert "stale-score:inherited" in verdict(run(b, "US-IN-02"))["reasons"]


def test_inherited_self_reference_is_stale(tmp_path):
    b = tmp_path / "BACKLOG.md"
    b.write_text(INHERIT_CHILD
                 .replace("> Origin: US-IN-01 re-cut", "> Origin: US-IN-02 re-cut")
                 .replace("inherited:US-IN-01", "inherited:US-IN-02"))
    assert "stale-score:inherited" in verdict(run(b, "US-IN-02"))["reasons"]


def test_inherited_below_threshold_fails_on_score(tmp_path):
    b = tmp_path / "BACKLOG.md"
    b.write_text(INHERIT_CHILD.replace("spec-panel: 7.9", "spec-panel: 6.5"))
    reasons = verdict(run(b, "US-IN-02"))["reasons"]
    assert "score-below-7.0:6.5" in reasons and "stale-score:inherited" not in reasons


def test_line_without_inherited_token_validates_as_before(tmp_path):
    g = _gate()
    b = tmp_path / "BACKLOG.md"
    plain = INHERIT_CHILD.replace(", inherited:US-IN-01", "")
    b.write_text(plain)
    assert "stale-score" in verdict(run(b, "US-IN-02"))["reasons"]  # wrong digest, no token: old rule
    entry, _ = g.find_entry(b, "US-IN-02")
    b.write_text(plain.replace("abcdefabcdef", g.score_digest(entry, b)))
    assert run(b, "US-IN-02").returncode == 0


def test_score_shaped_ac_text_with_inherited_token_is_not_a_score(tmp_path):
    """Score-shaped text inside an AC is body text: not read as a score line (the regex is
    line-anchored), so the story reads no-score, never stale-score:inherited."""
    b = tmp_path / "BACKLOG.md"
    shaped = "spec-panel: 8 (2026-12-01, body:0123456789ab, inherited:US-IN-01)"
    body = INHERIT_CHILD.replace("- [ ] AC-01: checkable",
                                 f"- [ ] AC-01: the gate ignores {shaped} in AC text")
    body = body.replace("spec-panel: 7.9 (2026-12-11, body:abcdefabcdef, inherited:US-IN-01)\n\n", "")
    b.write_text(body)
    reasons = verdict(run(b, "US-IN-02"))["reasons"]
    assert "no-score" in reasons and "stale-score:inherited" not in reasons


def test_quoted_score_shaped_line_not_read_not_excluded_from_digest_inherited(tmp_path):
    """A `> `-quoted score-shaped line is neither read as a score (would fail the threshold
    below) nor excluded from the digest (editing it stales the real line)."""
    g = _gate()
    b = tmp_path / "BACKLOG.md"
    body = INHERIT_CHILD.replace(
        "spec-panel: 7.9 (2026-12-11, body:abcdefabcdef, inherited:US-IN-01)",
        "> spec-panel: 2.0 (2026-01-01, body:000000000000)\n"
        "spec-panel: 7.5 (2026-12-11, body:abcdefabcdef)")
    b.write_text(body)
    entry, _ = g.find_entry(b, "US-IN-02")
    b.write_text(b.read_text().replace("abcdefabcdef", g.score_digest(entry, b)))
    r = run(b, "US-IN-02")
    assert r.returncode == 0 and verdict(r)["reasons"] == [], r.stdout  # quoted 2.0 not read
    _edit(b, "> spec-panel: 2.0 (2026-01-01", "> spec-panel: 2.1 (2026-01-01")
    assert "stale-score" in verdict(run(b, "US-IN-02"))["reasons"], \
        "the quoted line is part of the digested body"


# ── story dependencies (US-PLANE-DEPS-01 AC-03) ──────────────────────────────
DEP_READY = TWO_AC  # agent-ready but for whatever a Depends line adds


def _dep_backlog(tmp_path, sections: str) -> Path:
    b = tmp_path / "BACKLOG.md"
    b.write_text(sections)
    return b


def _dep_reasons(tmp_path, entry_extra: list[str], sections: str, entry_id: str = "US-X-01"):
    g = _gate()
    b = _dep_backlog(tmp_path, sections)
    cfg, _ = g.load_agent_ready_config(b)
    lines = DEP_READY + entry_extra
    ids = g.depends_ids(lines)
    dep_states = g.dependency_states(b, ids, entry_id=entry_id) if ids else None
    return [r for r in g.agent_ready_reasons(lines, cfg, dep_states=dep_states)
            if r.startswith("depends-")]


def test_depends_open_dependency_blocks(tmp_path):
    sections = "# FX\n\n## Ready\n\n### US-D-02: prerequisite\n\n- [ ] AC-01: a\n"
    assert _dep_reasons(tmp_path, ["**Depends:** US-D-02"], sections) == ["depends-open:US-D-02"]


def test_depends_reason_gone_after_dependency_done(tmp_path):
    sections = "# FX\n\n## Done\n\n### US-D-02: prerequisite\n\n- [ ] AC-01: a\n"
    assert _dep_reasons(tmp_path, ["**Depends:** US-D-02"], sections) == []


def test_depends_unknown_id(tmp_path):
    sections = "# FX\n\n## Ready\n\n### US-D-02: prerequisite\n"
    assert _dep_reasons(tmp_path, ["**Depends:** US-GONE-99"], sections) == ["depends-unknown:US-GONE-99"]


def test_depends_struck_dependency_is_its_own_reason(tmp_path):
    sections = "# FX\n\n## Struck\n\n### US-D-02: struck one\n"
    assert _dep_reasons(tmp_path, ["**Depends:** US-D-02"], sections) == ["depends-struck:US-D-02"]


def test_depends_cycle_names_the_cycle(tmp_path):
    sections = ("# FX\n\n## Ready\n\n### US-X-01: waits\n\n**Depends:** US-D-02\n\n"
                "### US-D-02: waits back\n\n**Depends:** US-X-01\n")
    reasons = _dep_reasons(tmp_path, ["**Depends:** US-D-02"], sections)
    assert "depends-cycle:US-X-01,US-D-02" in reasons


def test_depends_none_dep_states_skips_the_rules(tmp_path):
    """A pre-DEPS-01 caller (no dep_states) is unchanged, Depends line or not."""
    g = _gate()
    cfg, _ = g.load_agent_ready_config(tmp_path / "BACKLOG.md")
    lines = DEP_READY + ["**Depends:** US-GONE-99"]
    assert [r for r in g.agent_ready_reasons(lines, cfg) if r.startswith("depends-")] == []
    assert g.agent_ready_reasons(lines, cfg) == g.agent_ready_reasons(lines, cfg, dep_states=None)


def test_depends_ids_reads_only_the_live_structured_line():
    g = _gate()
    assert g.depends_ids(["**Depends:** US-A-01 (note, with comma), US-B-02"]) == ["US-A-01", "US-B-02"]
    assert g.depends_ids(["> > **Depends:** US-A-01", "**Depends on:** US-A-01 prose"]) == []


def test_depends_eventlog_beats_the_section(tmp_path):
    """The stage is event-log-first: a Done row outranks the Ready section (stage_of's rule)."""
    import sqlite3
    g = _gate()
    sections = "# FX\n\n## Ready\n\n### US-D-02: prerequisite\n\n- [ ] AC-01: a\n"
    b = _dep_backlog(tmp_path, sections)
    conn = sqlite3.connect(tmp_path / "eventlog.db")
    conn.execute("CREATE TABLE event (id INTEGER PRIMARY KEY, story_id TEXT, to_stage TEXT)")
    conn.execute("INSERT INTO event(story_id, to_stage) VALUES ('US-D-02', 'Done')")
    conn.commit()
    conn.close()
    st = g.dependency_states(b, ["US-D-02"], entry_id="US-X-01")
    assert st["stages"] == {"US-D-02": "Done"} and st["cycle"] == ()
