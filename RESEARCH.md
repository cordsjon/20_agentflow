<!-- AI-maintained, append-only -->

## R1 — Show HN: Moadim.io – A scheduler for agents — reject

**Artifact:** Show HN: Moadim.io – A scheduler for agents — https://news.ycombinator.com/item?id=49571537
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Moadim is an MIT Rust daemon that runs Claude/Codex agents on schedules in tmux, exposed via REST and MCP. It overlaps 20_agentflow's purpose, adds a new always-on Rust/tmux runtime outside the Python/FastAPI stack, and its loop-termination and token-cost controls are unclear.
**Evidence:** stored snapshot SHA-256 ab8d0360abd9271f9b40f61bcdcfdb4bcd17db21664f601ce86e832c11ac817d; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Agent loop scheduling with isolated per-tick workbenches, hung-run watchdog and session reaping is not fully covered: current runs use cron/manual triggers, and main-7 (ASES CLI) has autopilot scheduling only for its skill registry. However, 20_agentflow is the resolved project for agent orchestration, so scheduled agent runs belong inside it rather than in a parallel Rust daemon. Moadim adds a new language and runtime (cargo, tmux, launchd service) to maintain alongside the Python/FastAPI/SQLite stack. Per the source and HN comments, how a loop decides it is done and how token spend is bounded are not documented, which is a cost risk for unattended runs. The adopt gate rated it park. The useful patterns (fresh workbench per tick, watchdog timeout, session reaping, routine-as-MCP-tool, iCal feed of schedules) can be borrowed as design references for 20_agentflow without adopting the daemon.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:8 rev:f375c01f03b34008adcd49bb934dbb00
source: gap 8
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R2 — job-search-aiagent: Open-source TypeScript multi-agent engine that harvests ATS boards, scores jobs, and tailors CVs without hallucinating — reject

**Artifact:** job-search-aiagent: Open-source TypeScript multi-agent engine that harvests ATS boards, scores jobs, and tailors CVs without hallucinating — https://www.reddit.com/r/coolgithubprojects/comments/1wf3g2l/jobsearchaiagent_opensource_typescript_multiagent/
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Reject: source body is empty (only 'Reddit'), so no capability can be verified. Job-search ATS harvesting/CV tailoring has no evident need in 20_agentflow or any listed profile, and TS stack mismatches the Python/FastAPI core.
**Evidence:** stored snapshot SHA-256 eb0050f72303bcdbbdc071e2a3bf810c903be8d05cdf09f7c3106f2b6f9878bf; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] No confirmed gap. Registry match label is 'augment' but matches are incidental term hits (search, open, engine, agent) on cli-19, collect_p0_references, decisions_probe_queue, main-3 and nkl-review, none of which concern job search. 20_agentflow orchestration needs are not evidenced by a domain-specific job-hunting pipeline. Existing agent/CLI capabilities (main-3 ingest engine, nkl-review record checks) already cover generic multi-agent ingest and review patterns; adopting a TypeScript engine adds a foreign runtime and maintenance cost with no verified benefit. Adopt gate also parked for insufficient evidence.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:26 rev:6576b4bdfffa40329721f0fa39eb8e43
source: gap 26
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R3 — Show HN: Viaduct – C4 models that coding agents can read and update — reject

**Artifact:** Show HN: Viaduct – C4 models that coding agents can read and update — https://news.ycombinator.com/item?id=49790729
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Viaduct is a closed-source C4 modeling tool with an MCP server. The browser version requires an account and hosted EU storage; local-first use needs the paid, unsigned desktop app. graphify and mp-codebase-design already cover agent-readable architecture context.
**Evidence:** stored snapshot SHA-256 66d7707969220c2e46ec4dac747f349f13ac32e8a7dbf50cb16a462a36aa56f2; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Agents in 20_agentflow could use a shared, versioned architecture model (C4 context/container/component levels, OpenAPI contracts per container) that they read and update over MCP. graphify already covers persistent codebase/architecture graph queries for agents, and mp-domain-modeling and mp-codebase-design cover model vocabulary and design. The only uncovered piece is a C4-structured editor with change sets. Viaduct does not fit: it is closed-source. The free tier is hosted SaaS that requires sign-up and stores models on its servers. The local-first path is a €10/month desktop app with unsigned builds and licence checks. No self-host or source licence is shown, and there is no fit with the Python/FastAPI/SQLModel/SQLite stack. The JSON and OpenAPI export is unverified. Licensing cost, vendor lock-in and supply-chain risk outweigh this narrow gap; extending graphify with C4-level views is the cheaper route.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:47 rev:bc9ef30cb090453a92ea04da83d2ad54
source: gap 47
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R4 — agents-context-router — keep AGENTS.md small and load only task-relevant docs — reject

**Artifact:** agents-context-router — keep AGENTS.md small and load only task-relevant docs — https://www.reddit.com/r/coolgithubprojects/comments/1wpa931/agentscontextrouter_keep_agentsmd_small_and_load/
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Reject for now: the source body is only the word 'Reddit', so only the title describes the tool. Need, stack fit and maintenance cost are unverifiable, and memory_index_slugify already covers part of the context-size concern.
**Evidence:** stored snapshot SHA-256 eb0050f72303bcdbbdc071e2a3bf810c903be8d05cdf09f7c3106f2b6f9878bf; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Possible gap: task-scoped loading of docs from a small AGENTS.md. The nearest registry entry, memory_index_slugify, only reduces context size by rewriting MEMORY.md index sections into slug lists; it does not route docs by task. The gap is suggested by the title alone and unconfirmed, so adoption cost cannot be justified against existing capabilities.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:53 rev:8800e068d43b4ac3b8f5f8d56f86bb62
source: gap 53
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R5 — Launch HN: Laminar (YC S24) – We trained a model to catch silent agent failures — reject

**Artifact:** Launch HN: Laminar (YC S24) – We trained a model to catch silent agent failures — https://news.ycombinator.com/item?id=50154029
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Silent-agent-failure detection is a relevant need, but Laminar adds an always-on platform with unproven Python/SQLite fit and maturity. HN comments raise unanswered doubts on noise and blind spots; existing transcript tooling covers the near-term path.
**Evidence:** stored snapshot SHA-256 60883c8511cb047a63f7d8ff264a63b88ce6c6d33673cfd7c79fc5d2b17e31f0; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Registry augment match is keyword-only. error_kpi scans transcript JSONL for self-corrected error rates and retry channels, and codex_token_usage aggregates session rollouts, but neither judges traces for silent failures such as a confident done on a failing change. The gap is real yet narrow, and the adopt gate parks it: a new always-on service brings maintenance cost, and stack-fit evidence is missing. The supplied evidence is only HN comments, with no shown integration or calibration data.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:63 rev:64e912d4322d4b6c85cd7fd2ff88e150
source: gap 63
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R6 — Tool: Atuin Threads — reject

**Artifact:** Tool: Atuin Threads — https://blog.atuin.sh/threads-agent-sessions/?ref=console.dev
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Reject: Atuin Threads offers synced, searchable agent sessions, but it is an external Rust CLI with its own sync engine. The registry match is only a term overlap, stack fit is unproven, and sh-handoff and resume-handover already cover basic session continuity.
**Evidence:** stored snapshot SHA-256 e3698ffff9322dc93aa7171ebaddaae4c3d2eba24492172262d79c2517b577e8; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Real but narrow gap: no listed capability provides cross-machine, full-text search or cross-harness resume of agent sessions. The nearest registry slug, codex_token_usage, only aggregates token cost from local Codex rollout JSONL by thread, role and model; the 'threads' match is lexical, so there is nothing direct to augment. sh-handoff and resume-handover already cover session continuity through HANDOVER files, though not search over raw sessions. Adopting would add a Rust CLI, a curl-to-shell install, a separate encrypted sync service (hosted or self-run) and an MCP server, and would capture full session contents. The source gives no evidence of fit with 20_agentflow, and its benefits are vendor claims. These costs outweigh the gap for now.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:81 rev:1186ed17e7d342fa928d465ff992bb17
source: gap 81
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R7 — #17Show HN: Rufous – Agent attuned to small models — reject

**Artifact:** #17Show HN: Rufous – Agent attuned to small models — https://news.ycombinator.com/item?id=50332594
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Rufous is an alpha Rust harness for 2B–12B local models that checks turn-end reports against a tool-call record. No need for small-model execution is shown for 20_agentflow, and the costs of a second harness outweigh this unproven gap. Its metrics are early and self-reported.
**Evidence:** stored snapshot SHA-256 b7c32277c672ffd5213d8dba4977bc0c840e8669e53d8c6d4f5832209b02f93d; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] The registry match is keyword-only: 'models' and 'show' hit api_router_alias_drift_gate, app_audit_checkpoint, brain_commands, cli-10 and cli-18, none of which is an agent harness or turn-end verifier. The candidate gap is a check that compares an agent's final report with an append-only tool-call record and places one Hold when a named file is missing. The supplied evidence does not establish this as a 20_agentflow gap: it states no active need for 2B–12B local models, and the adopt gate found no confirmed stack fit or overlap. Adoption would add an alpha Rust harness outside the listed Python/FastAPI/SQLite/JS/Flutter/Swift/Astro stack, and its results come from small samples on two 4B models. Those costs outweigh a speculative gap.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:86 rev:0dee7041c668460a9f97d272fb0a76f7
source: gap 86
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R8 — Show HN: AgentJIT – Compile dynamic LLM agent workflows into 0.1ms Python — reject

**Artifact:** Show HN: AgentJIT – Compile dynamic LLM agent workflows into 0.1ms Python — https://news.ycombinator.com/item?id=49683344
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] AgentJIT traces LLM agent trajectories and compiles them into cached Python with guards and deopt fallback. Adjacent to agentflow, but no named blocker is solved, the hype-heavy README (FASM DLLs, crypto donation) raises trust and maintenance cost, and the fit is unconfirmed.
**Evidence:** stored snapshot SHA-256 da5a338e520c4be0957e8d856349db4d8617fbfb1c263d54fc86b9cda465d997; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Possible gap: trajectory caching / deterministic replay of repeated agent workflows in 20_agentflow, meaning compiling observed tool-call sequences into deterministic Python with guards that fall back to the LLM path. The registry has no trajectory-compile capability; the nearest matches (audit_wiring, cli-6, detect_freshness) are lexical hits only. However, the operator already prefers hand-written deterministic code over LLM calls, so the stated benefit can be achieved by promoting stable flows to explicit code. No current agentflow blocker around latency or token cost on repeated trajectories is evidenced. Adopting a Windows-DLL-heavy native dependency with unverified claims adds supply-chain and maintenance cost that outweighs a speculative gap.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:27 rev:49830643f6d9418093c8087e263afd01
source: gap 27
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R9 — Show HN: Give Claude Code / Cursor a real eng team (tiers, roles, escalation) — reject

**Artifact:** Show HN: Give Claude Code / Cursor a real eng team (tiers, roles, escalation) — https://news.ycombinator.com/item?id=49677601
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Node-based tiered role/skill pack (21 roles, 26 skills, HANDOFF protocol, T0 ceiling hook). Its workflow skills largely duplicate existing mp-* skills and 20_Skills/main-7 tooling. The only novel part, tier ceilings plus handoff packet, is a pattern rather than a dependency.
**Evidence:** stored snapshot SHA-256 d05ea67596e3f5f884d894c5fbb5b896e681d0083eca0cb0b256226573713ca7; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Possible gap: role-tier ceilings for agent delegation in 20_agentflow, i.e. a structured HANDOFF/BRIEF escalation packet and a mechanical hook that refuses low-tier edits on auth/schema/migration/dependency paths. Existing coverage: main-7 already builds and installs Claude Code skills, hooks, agents and slash commands. mp-to-spec, mp-to-tickets, mp-tdd, mp-code-review, mp-diagnosing-bugs, mp-triage and mp-implement cover spec, plan, build, review and debug. 05_beehive and 20_Skills cover role/skill orchestration. Costs: a Node >=18 artifact in a Python/FastAPI stack, a 47-unit roster mostly redundant with local skills, and the adopt gate parked it for lack of stack-fit and usage evidence. The residual gap (tier ceiling and handoff schema) is narrow. It can be re-derived natively if needed, so it does not justify adopting this package.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:28 rev:f33c712c57e24d9eba3a19b7d9f93f26
source: gap 28
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R10 — Show HN: Local subagent orchestration for Codex/Claude — reject

**Artifact:** Show HN: Local subagent orchestration for Codex/Claude — https://news.ycombinator.com/item?id=49764869
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Oh My Subagents offers durable local subagent orchestration with persistent waves and recovery, but it overlaps 20_agentflow and 40_mcp-gateway, needs Python 3.12+ against the operator's 3.11, and adds an always-on controller with its own SQLite store.
**Evidence:** stored snapshot SHA-256 34b8417a736b196a3d2d7089baf48775ef7b2e32a3124d51608d993c3f02b1f1; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Relevant need: durable fan-out/fan-in of Codex/Claude subagents with persisted waits, checkpoints and interruption recovery. This is already covered by 20_agentflow, 10_agentflow-demo and 40_mcp-gateway, and codex_token_usage already reports per-thread orchestration cost. Adopting OMS would add a second orchestration runtime with a separate controller service, SQLite state and Console. That requires Python >=3.12 versus the operator's 3.11, plus ongoing service upkeep at single-operator scale. The evidence is a README only, with no proof it beats agentflow on recovery or accountability. The cost of a duplicate runtime outweighs the marginal gap. Its ideas (wave-commit with parent wait, lead-only accepted Result, deny-by-default capabilities) could be mined as design references for agentflow without adopting the tool.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:40 rev:b19c6125710f479bb63b58e916d23f30
source: gap 40
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R11 — Show HN: Riftri – copy-on-write Git worktrees for running agents in parallel — reject

**Artifact:** Show HN: Riftri – copy-on-write Git worktrees for running agents in parallel — https://news.ycombinator.com/item?id=49807251
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Riftri offers COW Git worktrees (APFS clones/reflinks) to cut disk use for parallel agents. There is no named worktree checkout-cost pain for 20_agentflow, and APFS fit on the Mac Mini is unverified. Park until disk or checkout time becomes a measured bottleneck.
**Evidence:** stored snapshot SHA-256 2070dd80e6ed279a06d1b50746c2731f987ad8cd8b631d37342a29a3a264780d; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] No registry capability provides copy-on-write worktree dedup. The matches (app_audit_checkpoint, brain_commands, cli-7, decisions_convert_bullets, handover_stamp_gate) are only keyword hits and do not overlap. deploy.worktrees is related but is not confirmed to cover COW. The gap is real but has no named pain: the adopt gate says park, with no measured disk or checkout-time cost for parallel agent worktrees. Adding it would bring a new always-on filesystem-layer dependency whose APFS clone behavior is untested on the operator's Mac Mini dev server. The claimed savings (774→101 MiB for 10 worktrees) come only from the author. node_modules handling is unknown, and the stack is mostly Python/Swift/Flutter. Plain git worktree already works, so the maintenance and verification cost outweighs a speculative disk saving. Revisit if parallel agentflow runs hit disk or setup-latency limits.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:49 rev:5fe1ee3606b44f6d80828259dc83c577
source: gap 49
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R12 — Show HN: Wb-flow – Multi-agent CLI where state lives in Markdown, not context — reject

**Artifact:** Show HN: Wb-flow – Multi-agent CLI where state lives in Markdown, not context — https://news.ycombinator.com/item?id=49830875
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] wb-flow is a 33-command prompt-template workflow suite (npm-distributed, Vue-monorepo-authored). It overlaps existing agentflow/flows/skillengineering capabilities and no concrete unmet need is named; adoption cost outweighs a speculative gap.
**Evidence:** stored snapshot SHA-256 c70b806759de8dc12ed8ff0b2b40fc154ad43d360d199abbbdf1e9ea20bee5cb; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Candidate offers markdown-persisted plan state (task tables with five states), role-tagged suggestions (Planner/Validator/Worker/Mechanical), report consolidation/archival, and session tracking via /wb* prompt commands. Existing registry already covers adjacent ground: capture_insight appends session observations to draft work reports, foundations reads FOUNDATIONS.md state, app_audit_checkpoint persists audit phase state, governance_heatmap maps agent capability coverage, deps_registry maintains per-item markdown registries; plus mp-* skills (mp-to-spec, mp-to-tickets, mp-implement, mp-code-review, mp-tdd) and resume-handover cover plan/implement/review/handover loops. No evidence names an active gap; stack signals (npm install, Vue-specific /wbToWBC, wbc-ui2 examples) misfit the Python/FastAPI setup, and prior research on similar multi-agent orchestration tools was uniformly rejected. At most, the role-tagged 'Requires' column idea could be borrowed ad hoc without adopting the tool.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:55 rev:7b2f2e556f1f44e48814f9a2dc3b0fb2
source: gap 55
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R13 — Show HN: Epoptes – Run Claude Code and Codex for hours with human oversight — reject

**Artifact:** Show HN: Epoptes – Run Claude Code and Codex for hours with human oversight — https://news.ycombinator.com/item?id=50139543
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Epoptes is a v0.3 Node.js CLI and dashboard for long-running Claude Code, Codex and pi loops with fresh-context cycles. It overlaps 20_agentflow orchestration and 00_Governance oversight. It also adds a Node runtime and an always-on server, and its file formats are unstable.
**Evidence:** stored snapshot SHA-256 898b0f07aa8f71ef1268d31f81e94323f7142b9f14f6d81286f19ebec31651ab; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] The potential gap is a long-run autonomous loop harness: fresh-context cycles, capped state files, per-cycle time/round/budget caps, a live dashboard with mid-run feedback, and end-of-run reports. Existing capabilities in 20_agentflow, 00_Governance, and the CLI registry (main-7 for Claude Code skills/hooks/agents, migrate_sessions for token accounting) already cover orchestration and oversight in part. The rest is mostly in the design patterns, which can be applied without adopting the tool. The costs outweigh the gap. The tool is self-described as early, and its file formats may change. It needs Node 22+, which is outside the Python/FastAPI/SQLite stack, and it adds a long-running local dashboard service. Similar orchestration candidates were rejected in R9 and R10.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:58 rev:acf68d6f12304636b45eb994bf8b6f27
source: gap 58
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R14 — Show HN: Lights-on software factory boilerplate for Claude Code — reject

**Artifact:** Show HN: Lights-on software factory boilerplate for Claude Code — https://news.ycombinator.com/item?id=50160198
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Node/Alpine Claude Code boilerplate: container sandbox, deterministic bash regulator hook, ESLint PostToolUse feedback, plan-to-workflow generator. Concepts overlap 20_agentflow's own orchestration scope; the stack mismatch and the unproven need outweigh the gap.
**Evidence:** stored snapshot SHA-256 6067ae116d28961625f3962612485eb79b0c7d9a15cf85f88c4702ad64a6c923; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Candidate claims: (1) a deterministic PreToolUse bash-command regulator with approve/deny plus a remediation hint; (2) PostToolUse lint feedback via custom ESLint rules; (3) a deterministic generator that turns a plan into multi-agent workflow scripts with gates, claiming about 80% lower token spend; (4) a Docker sandbox. Items 1 and 3 are the agent-orchestration and hooks capability family that 20_agentflow, 10_agentflow-demo and 60_skillengineering already own, and main-7 (ASES CLI) already builds and installs Claude Code hooks, agents and commands. Item 2 is JS-only and does not fit the Python/FastAPI operator stack. Prior candidates R9 to R13 were rejected for the same reasons: orchestrators, oversight and subagent runners. The evidence is only a README, and the token-savings figure is the author's own unverified claim. At most, the regulator's deny-with-instruction pattern is a design reference. It is not an adoptable component.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:62 rev:d74b08de8a944a6cbbaf542846acf539
source: gap 62
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R15 — Overseer: Go + React hub for Claude Code, Codex and ACP agents running on multiple machines — reject

**Artifact:** Overseer: Go + React hub for Claude Code, Codex and ACP agents running on multiple machines — https://www.reddit.com/r/coolgithubprojects/comments/1xcdc9e/overseer_go_react_hub_for_claude_code_codex_and/
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Draft: Overseer is described only by its title, a Go + React hub for Claude Code, Codex and ACP agents on several machines. The fetched source contains just 'Reddit', so fit and need are unverified. The idea overlaps existing fleet and agent-orchestration capabilities.
**Evidence:** stored snapshot SHA-256 eb0050f72303bcdbbdc071e2a3bf810c903be8d05cdf09f7c3106f2b6f9878bf; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Claimed gap: a central multi-machine hub to monitor and control Claude Code, Codex and ACP agent sessions. This is already covered by fleet-ops (remote fleet state, restart, logs) and 20_agentflow / 40_mcp-gateway (agent orchestration and plumbing), so it is an augment at most. The stack (Go + React) sits outside the operator's Python/FastAPI, vanilla JS, Flutter, Swift and Astro stack. Similar orchestration and oversight tools were rejected before (R10 local subagent orchestration, R13 Epoptes oversight). There is no readable artifact to show any feature beyond these. Adopting would mean running and maintaining a foreign-stack service on top of capabilities that already exist, with unverified benefit.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:67 rev:5ef8018c159447c9a1ff70df3936331c
source: gap 67
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R16 — I built a file tree for Claude Code that shows every file Claude reads and edits, live (free, MIT) — reject

**Artifact:** I built a file tree for Claude Code that shows every file Claude reads and edits, live (free, MIT) — https://www.reddit.com/r/coolgithubprojects/comments/1xl08wo/i_built_a_file_tree_for_claude_code_that_shows/
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Reddit post claims a live file tree showing Claude Code reads/edits (MIT). Source body is empty: no repo, stack, mechanism or license evidence. Overlaps cockpit/graphify observability; prior similar agent-oversight tools rejected. Insufficient evidence to adopt.
**Evidence:** stored snapshot SHA-256 eb0050f72303bcdbbdc071e2a3bf810c903be8d05cdf09f7c3106f2b6f9878bf; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Possible gap: live per-session telemetry of agent file reads/edits for 20_agentflow, beyond existing cli tools (hermes_debt_dispatch, memory_store_unify, sync_global_commands) which dispatch or sync but do not visualize file access. Adjacent coverage likely in cockpit (agent observability/control surface) and graphify (file relationship graph). Claude Code hooks (PreToolUse/PostToolUse on Read/Edit/Write) could emit the same signal to an existing ledger without a new dependency. Fetched artifact contained only 'Reddit' — no repo, stack, license or mechanism — so stack fit, maintenance cost and actual delta over cockpit cannot be established; cost of an unverified always-on UI outweighs an unconfirmed gap.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:85 rev:d4b9bbe8da7c4da69bff0c391e5f1c05
source: gap 85
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R17 — Show HN: ECX – My Claude Code and Codex setup, where both agents share memory — reject

**Artifact:** Show HN: ECX – My Claude Code and Codex setup, where both agents share memory — https://news.ycombinator.com/item?id=50392297
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] ECX bundles Claude Code/Codex message sharing, vault search, hooks and phone sync. Only the live cross-agent sync looks new; the rest overlaps existing capabilities or adds heavy ML, cron and GitHub-sync upkeep. No active need named, so reject.
**Evidence:** stored snapshot SHA-256 289dc7d383cb9816c0d2003c188ab3b11affc41210cdcc0f7af2823dcd691998; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Closest registry entries: sync-memory-to-hermes (exports Claude Code memory and governance docs to Hermes), aggregate_prompt_library (thematic governance markdown), main-7 (skill registry; build/install of Claude Code skills, hooks, agents, slash commands) and claude_code_to_gist (session lookup/publish). None is described as live two-way Claude Code/Codex message sharing, so agent-sync is a narrow real gap. Costs outweigh it: the gate says park, with no active need named; it flags the GitHub sync bridge, nightly cron indexers, 3 MCP servers and 21 hooks as too heavy for single-operator local-first use, and ChromaDB/LightRAG/CLIP as new ML deps outside Python 3.11/FastAPI/SQLModel/SQLite. It also cites strong overlap with 40_mcp-gateway, 20_agentflow, 55_opencode and 20_Skills. Evidence is an author README; agent-sync code was not supplied, and feeding one agent's transcripts into another's prompts adds context and injection risk. Revisit if live sync becomes a named need.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:101 rev:6fac8b6b54a74c70a82b6fc9d189a395
source: gap 101
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R18 — Crewtree – run a tree of Claude Code agents from a local web UI: a Supervisor delegates, you watch, approve and steer — reject

**Artifact:** Crewtree – run a tree of Claude Code agents from a local web UI: a Supervisor delegates, you watch, approve and steer — https://www.reddit.com/r/coolgithubprojects/comments/1xv29l6/crewtree_run_a_tree_of_claude_code_agents_from_a/
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Crewtree is a local web UI for a tree of Claude Code agents with a delegating Supervisor and human approval. The fetched evidence is only the Reddit page title. Similar orchestration and oversight tools have been rejected repeatedly (R9, R10, R13, R15).
**Evidence:** stored snapshot SHA-256 eb0050f72303bcdbbdc071e2a3bf810c903be8d05cdf09f7c3106f2b6f9878bf; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] No confirmed gap. The title describes a Supervisor that delegates to a tree of Claude Code agents through a local web UI with approve and steer controls. That overlaps with what 20_agentflow already covers: agent orchestration and workflow delegation with human-in-the-loop. Adjacent profiles 10_agentflow-demo, 85_HermesWebui and cockpit cover a web UI and oversight surface. The registry match is only augment-level, on generic terms (agents, claude, code), and the nearest slug, adopt_vendor_skill, has nothing to do with orchestration. Recent prior research rejected nearly identical candidates: tiered agent teams with escalation (R9), local subagent orchestration (R10), long-running oversight (R13) and a multi-machine agent hub (R15). With no readable source content, there is no evidence of stack fit (Python/FastAPI), license, maturity, or any capability that 20_agentflow lacks. The cost of evaluating and integrating it outweighs an unproven gap.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:114 rev:7933616f8f124ed3826c4281fbd676c8
source: gap 114
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R19 — Show HN: Skylands – Run coding agents on any machine, approve from your phone — reject

**Artifact:** Show HN: Skylands – Run coding agents on any machine, approve from your phone — https://news.ycombinator.com/item?id=50484659
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Skylands offers multi-machine agent dispatch with phone approvals, but it is an early-stage Go multi-service stack (NATS, citadel, daemon, 3D UI) that overlaps 20_agentflow and mirrors ten prior rejected orchestration tools.
**Evidence:** stored snapshot SHA-256 89eb640aa832afd0fd14a90026d775ab316a297978cf11420aea547f15319127; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Possible gap: remote approve/reject of agent permission requests from a phone, and dispatching agent runs to other machines (thinkcentre-runner, thinkcentre-gateway) with a signed audit log. Existing coverage: 20_agentflow already does agent orchestration, 40_mcp-gateway handles tool permissions and auth paths, fleet-ops covers multi-machine operation, and the consigliere-gaps approve/decide loop provides approval workflows. The heavy embedded NATS + citadel + daemon + 3D browser UI architecture does not fit the Python/FastAPI/SQLite local-first stack at single-operator scale. The tool is immature and its security claims are unverified. Prior research rejected comparable hubs (R13 Epoptes, R15 Overseer, R10). Adopting it would add a parallel control plane, and that cost outweighs the narrow phone-approval delta. That delta is better tracked as a feature idea inside 20_agentflow.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:117 rev:d2f41845fd244d03b9bb04403f6feda3
source: gap 117
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R20 — AdaptOrch hosted MCP (adaptorch.com/mcp-docs) — reject

**Artifact:** AdaptOrch MCP — https://adaptorch.com/mcp-docs (PyPI client `adaptorch-mcp` 0.6.1)
**Question:** does it enhance 20_agentflow (multi-agent task orchestration for Claude Code sessions)?
**What it does:** A paid hosted control plane. You send it a prompt or a list of subtasks over MCP; it decomposes and routes them, runs them on its own hosted model, synthesizes one answer, and returns run records, artifacts and traces. One tool, `adaptorch_route_topology`, suggests an execution shape for a task DAG locally without calling the service.
**Evidence:** [verified: curl -sL -w "%{http_code}" https://adaptorch.com/mcp-docs -> 200] page extracted with trafilatura and read in full on 2026-11-26. [web: adaptorch.com/mcp-docs] says runs use the hosted model "WorkBuddy deepseek-v4.1-flash" unless you pass BYOK provider headers; shared hosted command verification is disabled by default, so a SUCCEEDED run does not mean any repo check ran; the engine is proprietary and the docs say not to clone the private core; the PyPI 0.6.1 package is only a remote stdio client with no engine; the plan catalog lists Pro $39 and Team $149. The URL anchor `#from-source` matches no section on the page: there is no build-from-source path. Tool behaviour and output quality: [unmeasured], no account was created.
**Verdict:** reject
**Justification:** It covers what we already run locally and adds nothing we lack. Fan-out and synthesis are covered by Claude Code subagents and the Workflow tool, DAG scheduling by dagu, and multi-session coordination by concord (00_Governance R3/R63). The default model is a flash-tier DeepSeek, weaker than the Claude models our sessions already run, and BYOK only swaps the model while the orchestration stays a closed box. Hosted runs cannot execute repository checks, so it can't verify code, which is the part our workflows depend on. Every task's prompt and context would go to a third-party service, which conflicts with local-first and with keeping client and project data private. It is closed source, so we can't adopt or vendor the topology router either.
**Cost if adopted:** n/a. It would have meant a $39+/month subscription, a proprietary dependency, and project context sent off-machine.
**Revisit-if:** —
**Ref:** (pending)

## R21 — enano (enano-ai/enano) — reject

**Artifact:** enano CLI v0.4.3 — https://github.com/enano-ai/enano (PyPI `enano`)
**Question:** does enano's detector design improve 20_agentflow `scripts/dor_gate.py`, so that a placeholder acceptance criterion no longer passes DoR?
**What it does:** A Python CLI that checks notes against "bundles" of rules extracted from self-help books. Each rule group has regex patterns with a role (match / gate_only / absence) and a strength (strong / loose). Together they set one of four statuses: absence > documented > partial > topic_only. A second pass scores each line by cosine similarity against a precomputed vector index, using a small fine-tuned embedder (MiniLM/bge-small class, ONNX q8).
**Evidence:** Cloned at 78259f2 and read `enano/tools/scan.py`, `semantic.py`, `cli.py`, `store.py`, `web.py`, `auth.py`. [verified: python -m pytest -q (in the clone, throwaway HOME/ENANO_HOME) -> 276 passed in 26.05s] Pulled the `greenberg-fck-love-2017` and `fraud-detection` bundles anonymously into a throwaway store. [verified: enano scan docs/samples/braindump.md (default model greenberg-fck-love-2017) -> "semantic: enano/pg-mnrl-47845708 (20 direct, 2 related, 0 possible lines)"; L1 "# Braindump (phone, no date)" -> 78.4% direct] fraud-detection gave 21 of 22 "direct". The tier floors (0.70/0.66/0.60) are fixed in `semantic.py` `TIERS`, not calibrated per corpus. Measured the gap in our own backlogs: 24 unique BACKLOG.md files (deduplicated by realpath) contain 3,266 AC lines. 26 contain a placeholder marker (TBD/TODO/FIXME/??/placeholder); in the sample read, those were real criteria that mention the word in passing. The 6 very short ones (`AC-03: Scope.`, `AC-02: Inside:`) are headings with real criteria nested under them. [verified: AC_RE from dor_gate.py over realpath-deduped ~/projects/*/BACKLOG.md -> "unique backlogs 24 AC lines 3266 empty 6 marker 26"; grep -A2 on the 6 short lines -> each followed by nested "  - " criteria] Placeholder ACs actually in use: 0. [web: pyproject.toml] license "Proprietary", no LICENSE file.
**Verdict:** reject
**Justification:** The absence role would catch placeholder ACs, and our backlogs have none. Adding it to dor_gate would only add false positives, from ACs that mention TODO and from lead-in lines. The license is proprietary, so the code can't be reused anyway. The semantic layer isn't usable as a coverage signal: its tiers rate almost any line "direct". One lesson is worth keeping, and it is general rather than enano's: calibrate similarity floors against unrelated text before trusting a tier label.
**Cost if adopted:** n/a. Its bundles also carry Python (`tools/scan.py`, preferred over the CLI's own copy) that the CLI runs.
**Revisit-if:** —
**Ref:** (pending)

## R22 — OpenTimeline (mateonunez/opentimeline) — reject

**Artifact:** OpenTimeline, pre-1.0 — https://github.com/mateonunez/opentimeline
**Question:** does it help our user stories (BACKLOG.md entries with acceptance criteria, `scripts/dor_gate.py`, the workflow/TODO queue)?
**What it does:** A self-hosted shared feed where people and AI agents post "stories": an update with its evidence, replies, corrections and decision marks. Agents post through a built-in MCP server under their own identity. A ranked "For you" feed, a notification bell, search and spaces sit on top.
**Evidence:** Read the README, `CONTEXT.md` (the domain glossary), `apps/mcp/guide.md` and `packages/events/src/schema.ts` through the GitHub API. Did not clone or run it [unmeasured]. GitHub code search for "acceptance criteria" returned 9 files. In the three I read, "acceptance" means the time the publication transaction committed ("Ingest acceptance") or agent-onboarding verification, never story criteria. [verified: gh api repos/mateonunez/opentimeline/contents/CONTEXT.md (raw) | grep -ci acceptance -> 4, all ingest/read/draft acceptance] The glossary defines Event (post/question/reply), Decision (a record, never approval), and reactions, follows and read positions. [verified: grep -o 'Never approval, task completion.*execute' CONTEXT.md -> "Never approval, task completion or authority to execute"] It has no backlog, estimate, user-story or AC entity. [verified: grep -ciE 'backlog|estimate|user story|acceptance criteri' CONTEXT.md -> 0] Stack: Node 26, pnpm, Next.js, Fastify, PostgreSQL in Docker. [web: README] MIT, 4 stars, created 2026-11-10, last push 2026-11-29. [web: gh repo view]
**Verdict:** reject
**Justification:** The name collides with our term: an OpenTimeline "story" is a narrative feed post, not a user story, so the tool has nothing to say about writing, gating or tracking our stories. What it does cover (agents posting findings, decisions, blockers and handoffs with evidence) is already done by concord messages/findings, the HANDOVER store and `DECISIONS.md`. Adopting it would add a fourth channel for the same records, on a Node/Postgres/Docker stack outside our Python/FastAPI/SQLite stack. One piece is worth keeping as a reference: the `timeline_publish_update` posting rule in `apps/mcp/guide.md`, which allows one meaningful finding/decision/blocker/handoff with evidence and remaining work, and no routine progress. It matches the bar we want for concord `update_work` notes.
**Cost if adopted:** n/a. It would have meant a Node 26 + Postgres + Docker service with per-agent credentials, running alongside concord.
**Revisit-if:** —
**Ref:** (pending)

## R23 — Show HN: Telesma – an autonomous development loop for Claude Code — reject

**Artifact:** Show HN: Telesma – an autonomous development loop for Claude Code — https://news.ycombinator.com/item?id=50641714
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Telesma is an MIT Ralph-loop wrapper for Claude Code (spec→clarify→PLAN.md→implement/test/commit loop, --adopt for existing code). It overlaps 20_agentflow's core scope, and its usage cost is unquantified. Prior similar loop/orchestrator candidates (R13–R22) were all rejected.
**Evidence:** stored snapshot SHA-256 2f965387f57b3a99bfcdb8c30f4f6857addc341996e70d311bfcc8ed4c1b4ff4; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Gap claimed: a plan-driven autonomous loop with a spec clarification phase, file-based state that survives compaction, per-task acceptance criteria enforced by the launcher and git hooks, phase-level release proposals, and an --adopt survey that writes AS_BUILT.md for existing code. Existing coverage: 20_agentflow covers agentic task execution and loop orchestration. 60_skillengineering, mop and workflow cover plan/task loops and deferral handling. mp-to-spec, mp-to-tickets, mp-tdd and mp-implement cover spec→tickets→TDD implementation. main-7 (ASES CLI) builds and installs Claude Code skills, hooks, agents and slash commands. resume-handover covers state continuity across sessions. The only partially novel pieces are the --adopt AS_BUILT survey and the git-history digest, and they are better mined as ideas than adopted as a parallel framework. Costs: a second competing loop framework, heavy plan usage (the README admits this), and lock-in to telesma/ directory conventions.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:144 rev:ebd9720f873f4ee28e9c6a6f6b7fac6d
source: gap 144
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R24 — Show HN: RIL – A 6ms policy, state-machine, and proof verifier for AI agents — reject

**Artifact:** Show HN: RIL – A 6ms policy, state-machine, and proof verifier for AI agents — https://news.ycombinator.com/item?id=50687518
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] RIL is a closed-binary PreToolUse hook that checks agent tool calls against plain-English rules. 20_agentflow has a real gating need, but the engine is closed, only Claude Code is verified, and MCP is not wired in. Existing governance and permission prompts already cover much of it.
**Evidence:** stored snapshot SHA-256 30029b5dd51e4decb971787a2366882af09c78e8fd2ec28eb457f0cf5da1371b; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Partial gap: deterministic pre-execution policy gating of agent tool calls (shell/read/write/edit/search/fetch), with secret-read blocking, force-push and destructive-delete blocking, ask-before-publish, and a hash-chained tamper-evident decision log. Existing coverage: 00_Governance (decisions, log-decisions), 40_mcp-gateway (MCP connectors, local env-file credential handling) and native agent permission prompts already provide gating and audit trails. Nearest registry slugs (app_audit_checkpoint, main-7 hook builder) give checkpointing and hook scaffolding but not semantic command analysis. Costs outweigh the gap. The engine is a closed binary in the agent's execution path. Codex, Gemini and Cursor support is unverified. The MCP gateway mode is explicitly not wired in, which is the integration point 20_agentflow would need. The Python SDK is untested against a live model. The vendor says it is a seatbelt, not a sandbox, and can be bypassed. Revisit once MCP integration ships and the
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:151 rev:9e8915d66c7a4e96baf618cbcfad94fd
source: gap 151
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R25 — Show HN: Fewer AI tokens. Better context. No silent information loss — reject

**Artifact:** Show HN: Fewer AI tokens. Better context. No silent information loss — https://news.ycombinator.com/item?id=50776066
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] pithio is a Rust context-compression CLI that hooks into coding agents and offers an MCP gateway. It is relevant to 20_agentflow token use. But no active need is established, the stack fit is unproven, and it would add a third-party hook layer over every agent tool output.
**Evidence:** stored snapshot SHA-256 e324f9bb19b3c84b7f34bc21eaef4c9d8bf5d15014ca7dd478594db188f429ce; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] 20_agentflow orchestrates agents and could benefit from compressing tool output in the loop. session_budget already reports context-budget replay, and 40_mcp-gateway covers the gateway/proxy layer where trimming would live. The missing piece is query-aware compression of tool output with retrievable originals. No recorded pain point shows context overflow or token cost blocking agentflow today. Adopting pithio means a Rust binary installed via curl|sh, global agent hooks across Claude Code/Codex/Cursor, and a bundled embedding model, all outside the Python 3.11/FastAPI stack. That hook would silently rewrite tool output for every project, not just agentflow. The benefits are vendor-reported benchmarks with wide ranges, mostly 'level' accuracy. The integration risk and blast radius outweigh an unestablished gap. This matches the prior rejections of agent-tooling overlays (R15–R24). Revisit if session_budget shows recurring context pressure in agentflow runs.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:168 rev:044960dc2efc4b3aaab4fc7c00ab5f6b
source: gap 168
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R26 — Show HN: Halfdesk – An app for each of your AI workflows, on your own agents — reject

**Artifact:** Show HN: Halfdesk – An app for each of your AI workflows, on your own agents — https://news.ycombinator.com/item?id=50839679
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Halfdesk is a cross-platform Electron-style desktop GUI that wraps Claude Code/Codex/Antigravity into per-workflow 'suites' with a marketplace. It overlaps agentflow, flows and mcp-gateway, and it does not match the local-first Python stack.
**Evidence:** stored snapshot SHA-256 5d40573440d8ffd6a7305af6cc3ae6308c3ee299fbb3a58915d25bfe4ac525b6; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Nominal gap: a per-workflow GUI layer with approval gates, cost-declared paid actions, scheduling from the tray, plan-limit-aware agent failover, and checkpoint/undo per run. Existing capabilities already cover the core. agentflow/agentflow-demo and flows handle workflow orchestration, mcp-gateway handles MCP connections, main-7 (ASES CLI) handles the skill registry and autopilot scheduling, and claude-usage-systray handles plan-limit visibility. Adopting it would add a heavy npm/desktop runtime and a third-party marketplace trust surface outside the Python/FastAPI single-operator stack. Prior near-identical agent-host GUIs (R18 Crewtree, R19 Skylands, R23 Telesma) were rejected. At most, the approval-card-with-cost and limit-triggered agent handoff ideas could be noted as patterns, not adopted as a dependency.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:169 rev:37809b9cc2cf42a5bad433b282b59c91
source: gap 169
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R27 — LeseLang (Team-silvortex/leselang) — park

**Artifact:** LeseLang — https://github.com/Team-silvortex/leselang — MIT, Rust, v0.4.3, source rev `2d3a610`
**Question:** does it enhance 20_agentflow — specifically, does it give our agents a safer, verifiable way to drive GUI/CLI applications than the current Playwright-based ladder?
**What it does:** An embeddable typed language plus VM. The host application declares a catalog of operations; an agent writes a small Lese program against that catalog; the VM pauses at every host call (`poll → authorize → dispatch → accept`) so the host authorizes each effect individually and then verifies what actually changed. Bindings for Rust, Node/TS, C#, Python, C/C++; reference GUI hosts for AppKit, Tauri WebView, browser Wasm and macOS Accessibility.
**Evidence:** [web: GitHub API] repo created 2026-10-28, pushed 2026-12-13, 1 star, 0 forks, 0 open issues, MIT, 22.4 MB, Rust, not archived. [web: README.md, STATUS.md, docs/embedding.md @ main, read 2026-12-13] architecture, host protocol, roadmap and dependency policy as described. [web: docs/embedding.md] language crates require `serde = "=1.0.228"` as an exact pin and the docs state a consumer requiring `^1.0.229` "has no version in common"; crates are `publish = false`, so integration is by source-revision pin, not a registry install. [web: STATUS.md] 93 closed contracts, 11 future targets, with the authors' own caveat that these "describe the scope of testing… do not measure release readiness"; four of five 0.5.0 goals passed; clean candidate installation, signature drift and 0.4.0 compatibility checks remain open. Our own GUI-automation surface, which is what decides reachability: [verified: `grep -rl "browser_evaluate\|playwright\|Playwright" ~/.claude/skills/*/SKILL.md | wc -l` -> 7] (design-md, datev-erfassung, declare, dew, mp-diagnosing-bugs, sh-ux-design, youtube-transcript) versus [verified: `grep -rl "osascript\|AXUIElement\|System Events" ~/.claude/skills/*/SKILL.md | wc -l` -> 0] — every GUI we drive is a browser, and we have no native-app UI-scripting footprint for its AppKit/macOS-AX hosts to serve. [verified: `ls ~/projects/*/Cargo.toml | wc -l` -> 1] and that one is `meetily/Cargo.toml`, a vendored upstream clone; our owned apps are Swift (claude-usage-systray), Python/FastAPI, Flutter (KETO) and web (Astro), so there is no Rust surface to embed into. Runtime behaviour, the VM benchmarks and every acceptance record are [unmeasured] — nothing was built or run.
**Verdict:** park
**Justification:** The permission-and-verification model is genuinely better than ours and names a real gap: it separates "the write committed" from "the agent can prove the write committed", and refuses stale writes bound to a revision the agent observed. Our Playwright ladder treats a successful click and a confirmed state change as one event, so that failure class — commit succeeded, confirmation lost, retry writes twice — is currently invisible to us. But adoption is gated on owning the target application: LeseLang requires the app to embed the VM and declare an operation catalog. Our automation targets are third-party web apps we cannot modify (DATEV Belege online, Etsy, the all-inkl webspace, bank portals), and the apps we do own are not Rust and have no GUI an agent needs to drive. So the gap it closes is one we cannot reach from where we stand. Secondary blockers, any one of which would be enough on its own: pre-1.0 at six weeks old with 1 star and no external users, so we would be the integration testers; the exact `serde` pin makes in-process embedding hostile to any Rust consumer, leaving the out-of-process worker as the only sane path — which is the part of the product that is *not* the headline feature; `publish = false` means a vendored git SHA with no upstream version to bump, so the deps registry entry would carry maintenance entirely on our side. Distinct from [[R24]] (RIL): that was rejected for being a closed binary in the execution path, which does not apply here — LeseLang is MIT and auditable. This is a park on reachability and maturity, not on openness or quality.
**Cost if adopted:** Rust toolchain pinned at 1.98.0; a vendored source revision with no registry install; `serde` frozen at `=1.0.228` for any in-process host, or an out-of-process worker process to supervise; a new language for agents to emit and for us to review; an operation catalog to define and maintain per host. MIT license is clean and imposes nothing.
**Revisit-if:** any **one** of these fires — (a) we build or take ownership of an application with a GUI an agent must drive and whose writes must be provably verified, in particular a Rust or Tauri surface (the systray/cockpit line is the only plausible candidate); (b) a DATEV- or bank-class workflow causes a real double-write incident that our Playwright verification could not have caught, making the commit-vs-confirm distinction a measured cost rather than a theoretical one; (c) LeseLang reaches 1.0 with crates published to crates.io, caret-range `serde`, and at least one external production integration we did not write.
**Ref:** 00_Governance BACKLOG US-GOV-GUI-WRITE-PROOF-01 (Ideation, `c7ff466b0`) — the gap this park exposed, filed tool-agnostically; trigger (b) above is that story's AC-01

## R28 — Show HN: Memnos – shared Postgres memory and message bus for coding agents — reject

**Artifact:** Show HN: Memnos – shared Postgres memory and message bus for coding agents — https://news.ycombinator.com/item?id=50866154
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Memnos offers cross-harness shared memory plus a coordination bus, but it needs an always-on server and a Postgres+pgvector engine. That conflicts with the SQLite local-first stack, it is aimed at teams, and it is early-stage.
**Evidence:** stored snapshot SHA-256 79ea8359ddf1d751549117f702d3a1fd968aa585bcce310ea31aa4b692046da2; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Cross-agent shared memory with supersession (valid_from/valid_to) and git-anchored drift detection is a real need. The existing memory tooling (memory_store_inventory, memory_ship_reconcile, aggregate_prompt_library) is file-based and report-only, and it has no temporal supersession. Even so, adopting Memnos would add an always-on server, embedded Postgres+pgvector, local models and hooks across every harness. That conflicts with SQLite + SQLModel + FastAPI local-first. Its main value proposition is team or multi-developer memory, which a single operator does not need. 20_agentflow and 40_mcp-gateway already cover orchestration and MCP. The ideas (supersession, blob_sha drift anchors) are worth borrowing into the existing memory CLIs rather than adopting the engine.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:171 rev:42fcf51a1f664652ba75ab9b05dba18f
source: gap 171
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R29 — Show HN: The Linked System – AI agents that only learn from work they can prove — reject

**Artifact:** Show HN: The Linked System – AI agents that only learn from work they can prove — https://news.ycombinator.com/item?id=50873662
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Positioning paper for a hash-chained Ed25519 agent action log (AgentProof) plus verified-only training loop. No repo, API, license or self-host path; agentflow already logs actions and the training-distillation loop is out of scope for a single operator.
**Evidence:** stored snapshot SHA-256 b0ab50ae787dd64c92114dd5c59dbb10a3d8f826a41b7b4deaa24ee67162be5a; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Candidate gap: tamper-evident (hash-chained, signed) agent action records in 20_agentflow, with provenance overlap in 00_Governance. Existing capabilities: agentflow action logging, findings ledger (report/show/consolidate) and admit/backlog tooling already capture agent work; claims are verified through tests and review, not signatures. The artifact here is a 13-page PDF and a hosted notary service, not an installable component, so there is nothing to integrate and the stack fit with Python/FastAPI/SQLModel/SQLite is unknown. The core novelty, gating model distillation on signed records, targets model training, which agentflow does not do. If tamper evidence is ever wanted, a local hash-chain column over existing logs is a cheaper in-stack option than adopting an external chain. Costs (external dependency, unverified claims, vendor-hosted proofs) outweigh the marginal gap.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:187 rev:d156a8fe1fac43b3bb1ea5d3770c7e26
source: gap 187
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)

## R30 — Show HN: Agent Deck: control deck for AI coding agents (queue, tokens, verified) — reject

**Artifact:** Show HN: Agent Deck: control deck for AI coding agents (queue, tokens, verified) — https://news.ycombinator.com/item?id=51118998
**Question:** does it enhance 20_agentflow?
**What it does:** [inference] Agent Deck is a Node.js dashboard for agent queues, tokens and claimed-vs-verified audits. Only its OpenCode adapter exists; Claude Code and Codex are planned. It would add an always-on Node/Docker service beside a Python/FastAPI/SQLite stack.
**Evidence:** stored snapshot SHA-256 7a947c0ef1d1e4286c4f2542498c92ad95527909b010a8189b9fbbdafe125a2f; runtime capability [unmeasured].
**Verdict:** reject
**Justification:** [inference] Partial gap: no registry entry offers a token/quota burn-down view, context-window fill tracking, stuck/loop detection, or a claimed-vs-verified done audit for agent cards. Existing nearby coverage: nightshift_gate (queue-depth gate, open-PR reconcile, blocked-findings ledger), orchestrate (cross-agent handoff validation), nkl-review (pre-sign-off evidence review), main-7 (Claude Code agent/hook build/install), and the queued project_cc_switch_eval_queued. Costs outweigh the gap. The Claude Code adapter is only planned; OpenCode is the sole working adapter. The tool needs a Node.js 20+ runtime plus a Docker collector, a new always-on service outside the Python 3.11 + FastAPI + SQLModel + SQLite stack. Most of its value, queue and verified-done auditing, overlaps nightshift_gate and 20_agentflow patterns that could be extended natively. Revisit once a Claude Code adapter ships.
**Cost if adopted:** n/a
**Revisit-if:** —
**Ref:** gap:214 rev:d835cdc52e624d8e9f1edc914113d1e1
source: gap 214
drafted-by: gap loop (claude-opus-5-5, from untrusted evidence)
