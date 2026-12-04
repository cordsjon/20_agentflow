# BACKLOG

## Ready

### US-AR-01: Poller lock handling

**As a** solo operator,
**I want** the poller to take its lock first,
**so that** two runs never overlap.

**Enabler of:** US-AR-02

q: does the poller need its own lock file?
See the faq: entry in the runbook for the lock layout.

**Acceptance Criteria:**
- [ ] AC-01: the poller takes the lock before it reads; a footer such as `**Effort:** S` or `**Tags:**` `[operator]` quoted here changes nothing
  - verify: `python3 -m pytest -q tests/test_poller.py::test_lock_first` → 1 passed
- [ ] AC-02: a second run waits for the lock and logs `q:` lines as waits
- [ ] AC-03: the lock file is part of the deploy bundle
  - verify: `tar -tf dist/bundle.tar | grep -c poller.lock` → 1
- [ ] AC-04: the lock is released on exit
  - verify: `python3 -m pytest -q tests/test_poller.py::test_release` → 1 passed
- [ ] AC-05: a stale lock older than one hour is broken
  - verify: `python3 -m pytest -q tests/test_poller.py::test_stale` → 1 passed

**Assumptions:**
- A-01 (revised 2026-12-04): the lock is a file, not a socket (q: file or socket?) — Q1
- A-02: stale means older than one hour
  (q: is one hour long enough for the nightly run?) — Q2

**Priority:** P2 · **Effort:** L · **State:** Ready · **Tags:** `[20_agentflow]` `[00_Governance]`

### US-AR-03: Poller lock handling `[operator]`

**As a** solo operator,
**I want** the poller to take its lock first,
**so that** two runs never overlap.

**Enabler of:** US-AR-02

q: does the poller need its own lock file?
See the faq: entry in the runbook for the lock layout.

**Acceptance Criteria:**
- [ ] AC-01: the poller takes the lock before it reads; a footer such as `**Effort:** S` or `**Tags:**` `[operator]` quoted here changes nothing
  - verify: `python3 -m pytest -q tests/test_poller.py::test_lock_first` → 1 passed
- [ ] AC-02: a second run waits for the lock and logs `q:` lines as waits
- [ ] AC-03: the lock file is part of the deploy bundle
  - verify: `tar -tf dist/bundle.tar | grep -c poller.lock` → 1
- [ ] AC-04: the lock is released on exit
  - verify: `python3 -m pytest -q tests/test_poller.py::test_release` → 1 passed
- [ ] AC-05: a stale lock older than one hour is broken
  - verify: `python3 -m pytest -q tests/test_poller.py::test_stale` → 1 passed

**Assumptions:**
- A-01 (revised 2026-12-04): the lock is a file, not a socket (q: file or socket?) — Q1
- A-02: stale means older than one hour
  (q: is one hour long enough for the nightly run?) — Q2

**Priority:** P2 · **Effort:** L · **State:** Ready · **Tags:** `[20_agentflow]` `[00_Governance]`

### US-AR-07: Poller lock handling

**As a** solo operator,
**I want** the poller to take its lock first,
**so that** two runs never overlap.

**Enabler of:** US-AR-02

q: does the poller need its own lock file?
See the faq: entry in the runbook for the lock layout.

**Acceptance Criteria:**
- [ ] AC-01: the poller takes the lock before it reads; a footer such as `**Effort:** S` or `**Tags:**` `[operator]` quoted here changes nothing
  - verify: `python3 -m pytest -q tests/test_poller.py::test_lock_first` → 1 passed
- [ ] AC-02: a second run waits for the lock and logs `q:` lines as waits
- [ ] AC-03: the lock file is part of the deploy bundle
  - verify: `tar -tf dist/bundle.tar | grep -c poller.lock` → 1
- [ ] AC-04: the lock is released on exit
  - verify: `python3 -m pytest -q tests/test_poller.py::test_release` → 1 passed
- [ ] AC-05: a stale lock older than one hour is broken
  - verify: `python3 -m pytest -q tests/test_poller.py::test_stale` → 1 passed

**Assumptions:**
- A-01 (revised 2026-12-04): the lock is a file, not a socket (q: file or socket?) — Q1
- A-02: stale means older than one hour
  (q: is one hour long enough for the nightly run?) — Q2

**Priority:** P2 · **Effort:** L · **State:** Ready · **Tags:** `[20_agentflow]` `[00_Governance]` `[operator]`
