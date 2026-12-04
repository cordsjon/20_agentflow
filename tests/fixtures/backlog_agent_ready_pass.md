# BACKLOG

## Ready

### US-AR-02: Quiet flag for the poller

**As a** solo operator,
**I want** a `--quiet` flag on the poller,
**so that** cron mail stays empty on success.

**Enabler of:** US-AR-01

**Acceptance Criteria:**
- [ ] AC-01: `--quiet` suppresses the summary line on success
  - verify: `python3 scripts/poller.py --quiet --dry-run | wc -l` → 0
- [ ] AC-02: errors still print under `--quiet`
  - verify: `python3 -m pytest -q tests/test_poller.py::test_quiet_errors` → 1 passed

**Priority:** P3 · **Effort:** M · **State:** Ready · **Tags:** `[20_agentflow]`
