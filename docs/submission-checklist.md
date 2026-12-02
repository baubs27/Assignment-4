# Assignment 4 cumulative review and submission checklist

Market Desk keeps Vue, FastAPI and SQLite on localhost throughout the three cumulative parts. The application uses Lightweight Charts and separates market-data, text and vision, and live-audio services. All trades use the paper simulator.

| Overview requirement | Project location and evidence |
| --- | --- |
| TradingView reference, suitable chart library, and clear source/age/status | [Interface and data design](design-pipeline.md) · [Actual regular-hours AAPL chart](part4-1-regular-hours.png) |
| Part 4.1 Yahoo streaming, OHLC and volume, and WebSockets | [Live volume trace through browser, WebSocket and SQLite](part4-1-regular-hours.json) · [Feed and chart verification](verification.md) |
| Part 4.1 source and receipt times, observation identity, revisions, completion and replay | [SQLite and receipt projection](design-pipeline.md) · [Data and outage tests](../tests) · [Startup and initialization](../README.md) · [Agent instructions](../AGENTS.md) |
| Part 4.1 unavailable upstream with persistent recorded data | [Actual disconnect capture](feed-disconnected.png) · [Mocked Yahoo subscription failure and replay](../tests/test_api.py) · [Restart check](restart-evidence.json) |
| Part 4.2 two SMAs, crossover, reference comparison and forming-candle behavior | [Design and references](part4-2.md) · [Indicator tests](../tests/test_indicators.py) · [Browser tests](../frontend/e2e/workstation.spec.js) |
| Part 4.2 order and fill ledgers, balances, positions, realized and unrealized P&L | [Simulator, fees and execution policy](part4-2.md) · [Known accounting cases](../tests/test_simulation.py) |
| Part 4.2 causal historical backtest, results and uncertainties | [AAPL run evidence](part4-2-history-evidence.json) · [Biases, liquidity and execution limits](part4-2.md) |
| Part 4.2 offline browser and push/PR tests | [GitHub Actions workflow](../.github/workflows/checks.yml) · [Published Part 4.2 run](https://github.com/baubs27/Assignment-4/actions/runs/44136911940) |
| Part 4.3 structured model decision, automatic checks, simulated outcome | [Decision rules](part4-3.md) · [Actual Yahoo-to-model-to-paper fill and SQLite trace](verification.md#live-provider-verification--december-2-2026) |
| Part 4.3 grounded chat, actual chart imagery and two-way audio | [Provider inputs and outputs](part4-3.md) · [Live 59.5-second demo and process screencast](part4-3-live-demo.mp4) |
| Part 4.3 invalid responses, unavailable service and voice failure checks | [Backend tests](../tests/test_ai_desk.py) · [Browser tests](../frontend/e2e/ai.spec.js) · [Mocked and live observations](verification.md) |
| Clean source, project documents, AI disclosure, and curated evidence | [Single Part 4.3 report](../report.md) · [AI-USE](../AI-USE.md) · [Clean source export and tests](verification.md) |

CSV loading, additional indicators such as EMA/MACD/RSI, alternative feeds, and external backtesting frameworks are optional. The local deliverable is one application. The [Part 4.1 report](https://github.com/baubs27/Assignment-4/blob/86e0a32a34338d3376c97c2629362225b77057db/report.md) and the [Part 4.2 report](https://github.com/baubs27/Assignment-4/blob/4e65a513cda428a4b36ef240e2122dc8948cf1ca/report.md) stay pinned to the earlier versions.

## Part 4.3 submission

The consolidated report cites the [verified Part 4.3 application commit](https://github.com/baubs27/Assignment-4/commit/f1aee802b84f03585224542f33441993125a6f98), its [passing hosted checks](https://github.com/baubs27/Assignment-4/actions/runs/46935065679), and the [public 59.5-second video](https://github.com/baubs27/Assignment-4/blob/f1aee802b84f03585224542f33441993125a6f98/docs/part4-3-live-demo.mp4). Upload only the finished `report.md` to the Part 4.3 Canvas page. Confirm the due date on Canvas. [Assignment 4.3 submission](https://psu.instructure.com/courses/2484533/assignments/18674774).

## Part 4.4 live presentation

1. Show the Yahoo chart's instrument, interval, source age and volume. If the market is closed, open the labeled constructed replay and explain the two clocks.
2. Show the completed SMA crossover, frozen model inputs and checked proposal. Open its linked fill or skip and compare the simulated account with what chat or voice says.
3. Show the captured chart and ask what the two overlays are. Include a short two-way voice example if the room audio is available.
4. Explain one generated-code decision and the test that supports it. The recorded receipt cutoff and the test that rejects already-stored quotes give a reproducible example. Mention one backtest limitation and one provider limitation.
