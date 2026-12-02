# Current handoff

## Part 4.3 continuation

The working tree adds the AI workstation on top of the published Part 4.2 app. Its OpenAI Responses adapter provides structured decisions, grounded chat, and chart PNG analysis. Its Realtime adapter negotiates browser WebRTC audio. The bot uses an independently started simulated account and checks fresh completed SMA crossovers, model consent, session identity, position and affordability before queuing a linked order. The existing broker checks and fills against a future receipt. [Design and live runbook](../docs/part4-3.md).

The app is running at http://127.0.0.1:8000. The configured provider returned live decision, text, chart-vision and two-way WebRTC audio results. The audio check used synthesized test input and real provider audio output. A separate actual Yahoo AAPL crossover generated an approved one-unit paper fill. That verification account is paused. [Live screencast](../docs/part4-3-live-demo.mp4) and [verification results](../docs/verification.md).

The overview audit added regular-hours live volume evidence, a modeled Yahoo outage test, and a browser regression for UTC date ranges. The [single-file Part 4.3 report](../report.md) now pins the [published application commit](https://github.com/baubs27/Assignment-4/commit/f1aee802b84f03585224542f33441993125a6f98), public video, and [successful GitHub Actions run](https://github.com/baubs27/Assignment-4/actions/runs/46935065679). The [cumulative checklist](../docs/submission-checklist.md) includes the Canvas destination and presentation sequence.

## Part 4.2 continuation

November 17 report follow-up: report.md is now the self-contained Part 4.2 submission narrative, with design/accounting assumptions, verification, full AI disclosure, a curated evidence log, source commit 5dd85d78669a50394690e44f9d0fae3237c3df8a, and successful hosted Actions run 44005363811. The new docs/part4-2-demo.mp4 is 54 seconds: 18 seconds of the student recording plus 36 seconds of actual app capture in an isolated database copy. The supplied 72.67-second original is preserved. Its later MSFT/demo selection correctly showed no completed candles; the added capture uses the matching AAPL demo and the saved actual Yahoo historical run. No application source or original market/account data changed. The isolated recording server on port 8012 was stopped; do not stop the student's primary test app. Public publication is authorized; Canvas upload remains the student's task.

The latest user request expands scope to cumulative Part 4.2. Implemented two configurable SMA overlays/crossover markers, provisional-candle labeling, a strategy lab, saved receipt-causal and historical-daily backtests, Decimal cash/position/basis/P&L accounting, persisted orders/fills/equity/decisions, and live paper-account start/pause/resume. Active paper accounts pause automatically after server restart; resume skips downtime decisions. See docs/part4-2.md for complete rules, schema, limitations, and the actual 250-bar AAPL experiment.

Added backend/indicators.py, simulation.py, research.py, research_api.py, frontend StrategyLab/ResearchChart/research.css, Python reference/accounting/API tests, Playwright e2e checks, and .github/workflows/checks.yml. The current working branch is codex/part-4-2-strategy. Existing submitted Part 4.1 artifacts remain pinned historical evidence. Current verification is appended to docs/verification.md; GitHub Actions is checked after the branch push. No Canvas upload, real order, or Part 4.3 model integration is authorized by this continuation.

The notes below retain the original Part 4.1 handoff history.

## Part 4.1 history

Implemented Part 4.1 in the selected project root. See README.md for commands and docs/design-pipeline.md for responsibilities/schema. The ZIP's prompts are preserved as reference material; the pasted request is saved under prompts/00-user-request.md. No later-part prompts were automatically executed.

Application: Vue dashboard, Lightweight Charts candles and volume, FastAPI HTTP and WebSocket routes, Yahoo subscription to AAPL/MSFT/BTC-USD, append-only receipts and immutable observations, exact-repeat handling, explicit revision projection, source-time candles and completion, and frozen receipt-order replay. Demo data is a separate dataset. Source age and upstream/backend status are independent.

Verification: 9 automated tests pass; frontend builds; actual Yahoo capture traced into SQLite and the browser; demo and real replay work; disconnect and backend recovery work; direct/proxied health verified; a real capture backup replayed identically after an offline restart. Evidence JSON and screenshots are in docs/. See docs/verification.md for observed counts, corrections, and remaining limitations. Local dependencies and recordings are ignored by Git.

Servers used for verification are stopped at handoff. Run `.\scripts\start.ps1` to launch the built app at http://127.0.0.1:8000, or add -Offline for disconnected startup. The selected computer uses the bundled Python path saved in .runtime/python-executable.txt; set MARKET_PYTHON if the runtime changes. No global Python installation was performed.

Remaining: manually exercise date-range entry in the browser; capture regular-hours equity volume when Yahoo supplies it; student code review and Canvas/presentation evidence. The user subsequently requested GitHub publication to https://github.com/baubs27/Assignment-4.git; source upload is authorized, with runtime dependencies and recordings excluded. No deployment or Canvas submission was performed. Further cumulative parts need their detailed requirements.

Submission follow-up: the user asked for report.md and explicitly approved publishing the attached recording and supporting report documents to public GitHub. Added AI-USE.md, docs/evidence-log.md, docs/clean-checkout-verification.md, and a captioned 56-second docs/part4-1-demo.mp4. A fresh GitHub clone independently installed locked dependencies, passed 9 tests, built the frontend, and passed offline dashboard/health/database checks. The report pins the submitted evidence revision, source baseline, and video. Original recording remains outside the repository. The main app was later started for user testing; do not stop that app as part of document work. The isolated clean-checkout server on port 8002 has been stopped. Canvas upload remains the student's action.
