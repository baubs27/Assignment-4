# Assignment 4.3 — AI-assisted automated trading and interaction

Market Desk is one local Vue, FastAPI, and SQLite workstation. It follows Yahoo prices, derives signals from completed candles, records simulated trades and their accounting, and lets the user inspect the same evidence through model decisions, chat, chart images, and live speech. All trading uses simulated funds.

## Repository and demonstration

Repository [baubs27/Assignment-4](https://github.com/baubs27/Assignment-4). The tested Part 4.3 application and video are published on [codex/part-4-3-ai](https://github.com/baubs27/Assignment-4/tree/codex/part-4-3-ai) at commit [`f1aee802b84f03585224542f33441993125a6f98`](https://github.com/baubs27/Assignment-4/commit/f1aee802b84f03585224542f33441993125a6f98). The [Part 4.1 report](https://github.com/baubs27/Assignment-4/blob/86e0a32a34338d3376c97c2629362225b77057db/report.md) and [Part 4.2 report](https://github.com/baubs27/Assignment-4/blob/4e65a513cda428a4b36ef240e2122dc8948cf1ca/report.md) are archived at their published revisions.

[Watch the 59.5-second combined Part 4.3 demonstration and process screencast](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/part4-3-live-demo.mp4). [Direct MP4](https://raw.githubusercontent.com/baubs27/Assignment-4/f1aee802b84f03585224542f33441993125a6f98/docs/part4-3-live-demo.mp4). The clip shows a constructed AAPL replay, a live model proposal, the simulated fill, grounded chat, visual chart interpretation, and two live WebRTC voice turns. Captions identify the receipt cutoff that prevents a model decision from filling against an earlier price. Locally synthesized test questions supply the voice input, and OpenAI supplies the audible responses.

Upload only `report.md` to the [Part 4.3 Canvas submission page](https://psu.instructure.com/courses/2484533/assignments/18674774).

## Data, interface, and simulation

Yahoo Finance streams AAPL, MSFT, and BTC-USD through the independent `yfinance` WebSocket adapter. FastAPI appends source observations and receipts to SQLite, then sends snapshots to Vue over a separate WebSocket. The chart displays price, volume, source age, and feed status. Market Desk uses Lightweight Charts for candles, a synchronized volume pane, SMA overlays, and crossover markers. A compact symbol list, interval controls, and an inspectable candle legend follow useful conventions from [TradingView Supercharts](https://www.tradingview.com/support/solutions/43000746464-getting-started-with-supercharts/).

Exact duplicates share an observation but retain separate receipts. Explicit revisions supersede older versions within a view while SQLite keeps all versions. A change at the same source time without a producer revision stays a separate observation. Late observations are included in source-time order once their receipt is visible. Candle completion uses the current clock or frozen replay receipt clock. Unknown volume stays unknown when the source omits a total or a trustworthy baseline is absent. SQLite initializes automatically on startup. The optional provider key is read server-side from the Git-ignored `.env`.

The fast and slow SMAs average completed-bar closing prices over different windows. The chart labels forming-candle calculations provisional. A new crossing can propose a buy while flat or a full sale while holding. Backtests evaluate the strategy event by event, placing a daily order at the next selected bar's opening price or a recorded-stream order at a later eligible price. Replay simply rebuilds the view as receipts become visible. Decimal-based accounting tracks orders, fills, cash, positions, fee-inclusive basis, realized and unrealized profit or loss, equity, and drawdown. [Setup and usage](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/README.md) · [Schema and data flow](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/design-pipeline.md) · [Simulation and backtest rules](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/part4-2.md).

## AI inputs, outputs, and eligibility

| Feature | Context sent | Result |
| --- | --- | --- |
| Decision API | Symbol, interval, receipt provenance, recent completed OHLC and volume, SMA windows and crossover, simulated cash, position, fees, and recent fills | Strict `buy`, `sell`, or `hold` plus explanation, tied to a stored snapshot and model identifier |
| Grounded chat | Chosen market view, optional saved simulated account with recent fills, question, and up to four previous turns | An explanation of observations, strategy, or account activity |
| Vision | The captured chart PNG and the bounded numeric context used for chat | An interpretation of the chart's visible marks and patterns |
| Live voice | Selected decision and linked order, fill and account summary, or the selected market and account context, plus browser audio | Spoken responses in a two-way WebRTC session and a displayed output transcript |

FastAPI checks the proposal format, crossover direction, position, cash, pending orders, current automation session, and freshness. Hold, disagreement, stale data, bad responses, and provider failure produce recorded skips. Orders use the simulator's configured size, slippage, and fees. The approval cutoff excludes receipts already stored when the model finishes. Stop and restart cancel pending orders. Chat, vision and voice are read-only. [Part 4.3 architecture and provider interfaces](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/part4-3.md).

## Verification results

| Check | Observed evidence |
| --- | --- |
| Live market data and volume | At 12:49 p.m. ET on December 2, the AAPL chart displayed volume **14,013** for a forming minute. Independent SQLite calculations matched its OHLC, observation count and volume. The prior completed minute's **24,512** also matched. The snapshot source was 3.855 seconds old. [Browser capture](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/part4-1-regular-hours.png) · [SQLite evidence](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/part4-1-regular-hours.json) |
| Persistence and outage | Duplicate, explicit revision, out-of-order, replay and restart checks passed. The new mocked Yahoo subscription failure produced an unavailable state while replay still worked. A prior real upstream disconnect left the dashboard and recorded data accessible. Chrome's native UTC fields selected one receipt, handled an empty range, and recovered the original range without changing stored counts. [Verification log](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/verification.md) |
| Indicators and accounting | TradingView's three-bar example yielded 6, 7, 8. Batch and incremental outputs matched pandas over 1,200 deterministic closes and five windows. An independent crossover check and the forming-candle check passed. Buying four at $100, selling one at $110 and three at $105 left $1,025 cash, zero position and $25 realized with zero costs. Fee, slippage and basis tests passed separately. [Indicator tests](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/tests/test_indicators.py) · [Accounting tests](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/tests/test_simulation.py) |
| Historical experiment | On 250 completed Yahoo AAPL daily bars, SMA 5/20 produced 13 fills, $10,455.79 ending equity and 3.5434% sampled maximum drawdown with stated fees and slippage. Changing future values did not alter the tested prior decision and fill prefix. [Run configuration and results](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/part4-2-history-evidence.json) |
| Live AI and Yahoo paper bot | The real provider proposed a buy on an upward crossover for the 12:38 p.m. ET AAPL candle. SQLite shows decision receipt **20323**, approval cutoff **20330**, and fill **20331**. One simulated unit filled at $351.7758 plus a $1 fee. The account reached $647.22 cash and one unit, then the test bot was stopped. |
| Live AI replay, chat, and vision | The live model also approved a constructed replay buy that filled four units after the decision receipt. Chat matched the saved $592.36 cash, four units, and one fee-bearing fill. Vision received an actual PNG and identified the repeating price movement, cyan fast SMA and gold slow SMA. |
| Live voice and failure tests | The live session accepted two spoken test questions about the replay decision and responded with matching audio and transcripts. Chrome recorded 1,086 inbound audio RTP packets and released the test input track at End voice. Separate mocked checks verified cleanup after a failed audio response and skip behavior for an invalid proposal or unavailable model. |
| Clean source and push checks | A fresh local source export with independently restored Python and npm locks built the dashboard and passed **41 Python tests and 7 Chrome tests**. The published Part 4.3 application commit also passed clean checkout, locked installs, the production build, Python checks, and Chromium checks in GitHub Actions. [Hosted Part 4.3 run](https://github.com/baubs27/Assignment-4/actions/runs/46935065679) · [Workflow](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/.github/workflows/checks.yml) |

## Curated evidence log

1. **Preserve evidence when the upstream feed fails.** The request called for an unavailable-feed condition. `tests/test_api.py` injects a Yahoo subscription error into an isolated FastAPI process. The feed reported unavailable and a browser-facing replay WebSocket returned the saved fixture. A real disconnect was verified separately. Recovery time on the real provider varies.
2. **Verify the inputs before trusting a simulated result.** The request called for trusted indicator results and causal backtesting. The independent pandas and known-account examples passed. An earlier browser check failed because the chart crosshair selected a historical candle. Moving the pointer off the chart let the test verify the intended latest value without a calculation change. These checks establish behavior on the tested snapshots.
3. **Prevent an in-flight model response from filling against an old receipt.** Application code records the latest receipt already stored when approval arrives. The broker rejects fills at or before that receipt. The mock test delivered a quote while the model was pending and verified it did not fill. The live approval and later fill confirm that boundary on an actual Yahoo stream. A future eligible quote may arrive too late and cause expiry.

   ```python
   # backend/ai_desk.py
   barrier = max(run['last_receipt'], latest[-1]['receipt_id'])
   self.queue(record, strategy, now, barrier, deadline)
   # backend/simulation.py
   if receipt_id is not None and receipt_id <= o['decision_receipt']:
       continue
   ```

4. **Separate offline audio checks from live observation.** The browser failure test used a test audio track and a mocked HTTP 502 response. The track ended as expected. A later run with provider credentials sent two synthesized questions over live WebRTC, captured audible replies, compared the replies with the SQLite account, and checked track release again. Physical microphone and speaker hardware were outside the browser check.

## AI tool and model disclosure

OpenAI Codex in the desktop editor assisted with implementation, tests, documentation, verification, and video editing. Earlier sessions identify a GPT-6-based coding agent and did not retain an exact selector label. Part 4.3 used GPT-6.2 Sol. The student reported no other coding agents, editors, or AI models for the earlier work. Playwright operated the real UI and captured evidence, pandas served as an independent reference, and FFmpeg produced the combined screencast. Windows Speech Synthesis generated two spoken questions for the live voice test.

The workstation uses GPT-5.4 mini for decisions, chat, and vision, and GPT-Realtime-2.1 for audio. The initial provider choice of GPT-5 mini changed after its official model page marked it deprecated. Offline cases used mock responses to test deterministic failure and eligibility behavior. The live voice, decision, chat, and vision runs used the actual provider. [Course disclosure record](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/AI-USE.md).

## Limitations and presentation

Yahoo observes sampled market events. Missing observations, vendor revisions, uncertain volume baselines, and closed market hours affect coverage. The historical backtest uses a current vendor download. It cannot eliminate look-ahead introduced by vendor revisions, survivorship bias, or overfitting. Its modeled fills omit real-market depth, spreads, corporate actions, and dividends. Historical performance does not establish future returns. Model explanations can also misdescribe context. In the live example, the proposal described one quote record while the decision candle aggregated 57 observations. The application applies execution rules to typed fields and source records rather than its explanation.

For the Part 4.4 live presentation, show the Yahoo age and volume, a completed crossover and its frozen inputs, the order or skip and account ledger, then one chart or voice question. Use the labeled constructed replay if the market is closed. Explain one failure and the test or evidence used to resolve it. [Cumulative requirement checklist](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/submission-checklist.md).
