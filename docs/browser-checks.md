# Repeatable browser check for Part 4.1

Start `.\scripts\start.ps1 -Offline`, then open http://127.0.0.1:8000. Backend tests are `.\scripts\test.ps1`; the following UI steps use the real Vue frontend and FastAPI WebSocket, not mocked DOM state.

1. Select Demo replay. It must say CONSTRUCTED TEACHING DATA, Replay paused, 0 / 276 receipts, and Your recording is ready. Select 50 receipts/tick and Play. At the end expect 276 / 276, 275 unique observations, one exact repeat, 92 one-minute bars, last price 102.50, last volume 100, and revision 0/1 in the ledger. The last bar remains forming at replay clock 16:31:10 UTC on Nov 9, 2026.
2. Reset and Step. Expect one receipt, one candle, and unknown first-bar volume. Play again: the same final values should return. Saved demo counts in GET /api/sessions must not change.
3. Try 5m and 1d, replay again, and inspect the resulting bars. Changing timeframe resets replay. Reset then use the replay slider to seek to the end; the final price remains 102.50. Pan/zoom and Fit chart should work.
4. Load a receipt range after the demo session, such as Nov 10 2026 00:00:00-01:00:00 UTC. Expect No recorded observations and disabled Play. Clear the inputs and reload to recover.
5. Inspect at desktop and narrow widths. The page must not scroll horizontally; the ledger alone can scroll within its container. The narrow-screen instrument selector must be available. Check console errors after playback; none should arise from chart updates.
6. Select Yahoo live and Connect Yahoo. Allow a bounded observation window (for example 60 seconds), then record whether the connection opened and whether each instrument produced data. Never describe subscription success alone as quote receipt. Trace an actual ledger row to SQLite and compare its source time, receipt time, and price with the last appropriate candle. Inspect any omitted volume fields.
7. Disconnect Yahoo while staying on Yahoo live. Expect Feed disconnected and upstream disconnected, while Backend WebSocket connected remains visible. Candles and recordings remain. Watch for longer than a reconnect-backoff interval to confirm it stays off. Reconnect to check recovery.
8. With Yahoo disconnected, choose Saved Yahoo, select the captured instrument/range, and replay to the end twice. Compare OHLCV against a direct SQLite aggregation; stored session counts must remain unchanged. Restart the server offline and repeat to prove persistence.
9. For frontend development, start `cd frontend; npm run dev` in a second terminal. Compare GET /api/health directly at :8000 and through Vite at :5173. Stop the backend: the proxied request must fail, and the browser must show offline. Restart offline and verify recovery. Stop the Vite process when done.

Record actual results, dates, screenshots, unresolved checks, and any corrections in verification.md. These original manual checks are complemented by the Part 4.2 automated browser suite below.

## Part 4.2 automated and manual checks

Playwright is now installed as a frontend dev dependency. After npm run build, run npm run test:e2e in frontend/ (set E2E_BROWSER_CHANNEL=chrome to use installed Chrome on Windows; CI installs Chromium). The runner creates a fresh ignored database, starts real FastAPI and the built Vue app on port 8765 with Yahoo off, exercises user operations, and stops its server. It never writes source files. Failure screenshots/traces go to ignored test-results/ and are uploaded by CI on failure.

The four browser tests verify: (1) seek the demo replay to the end, change SMA windows without resetting the cursor, and read the expected provisional 2/3 means 101.8600 / 101.5433 with the pointer outside the chart; (2) run the 2/3 demo backtest from $1,000 and four-unit buys, compare visible account/decisions/fills with the persisted result, reload, and reopen it; (3) start and pause a paper account and show an understandable empty-recording error; (4) use the strategy lab at a 390-pixel viewport without document overflow. Console exceptions fail the relevant checks.

Manual integrated check: open Strategy & backtests, fetch AAPL / 1y history, choose the saved daily dataset, set SMA 5/20, cash 10000, quantity 10, fee 1, slippage 5, and Run backtest. Inspect the saved source/date range, crossover chart, equity curve, order reasons, fills, cash/position/P&L, and cost assumptions. Reopen the saved run. For live paper mode choose Saved Yahoo observations, start an account, confirm history only warms the indicators, then inspect future completed-candle decisions and later fills. Pause/resume and restart must not create downtime fills. External availability is a separate observation from offline CI.

## Cumulative Part 4.3 checks

The native UTC range regression fills the actual browser fields and checks a one-receipt selection, an empty range with Play disabled, and recovery to 276 receipts after clearing. It also compares session counts before and after playback.

The suite includes two new AI tests. One uses the real replay chart, sends its PNG and bounded replay selection to the real API, verifies the missing-key error, and confirms a failed decision leaves its simulated cash and position untouched. The other generates a browser WebRTC audio offer using a test audio track and injects a failed provider response. The interface must show the failure and the track must end. The runner uses a new database and explicitly clears the provider key.

On Windows, use `npm run test:e2e -- --output=../.runtime/<fresh-folder>` if Playwright cannot remove an old results folder. To exercise real provider text, vision, audio, and the future-receipt paper bot, follow the [live procedure](part4-3.md#live-verification-and-recording). Compare the spoken reply with the selected record and verify that End voice releases the microphone.
