# Tool and model disclosure - Assignment 4, Part 4.1

## AI tool, editor, and model

The AI coding tool used was **OpenAI Codex in the Codex desktop app**, a GPT-6-based coding agent. The exact model variant/selector label was not recorded in the retained project evidence; this disclosure does not guess a more specific model name. The student confirmed that no other coding agents, editors, or AI models were used for this assignment. No model switch is documented during the work.

Codex read the supplied assignment and starter prompts, proposed the local architecture, generated and edited the Vue/FastAPI/SQLite application, wrote tests and documentation, inspected failures, corrected code, ran the app, operated the browser for verification, and uploaded the authorized project to GitHub. Codex also drafted report.md, this disclosure, and the curated evidence log from retained project evidence. The student supplied the requirements, requested and tested the app, supplied the screen recording, confirmed the tool disclosure, and authorized publication of the recording and supporting documents.

The generated code and prose are AI-assisted work. Test results establish the checks described in the evidence, not that every possible behavior is correct. No independent student review of every generated line is claimed by this disclosure.

## Supporting tools and changes in approach

| Tool | Use |
| --- | --- |
| Codex workspace editor and PowerShell | Create/edit source and Markdown; inspect files; run the project commands |
| Git and GitHub connector | Inspect the repository, commit and push authorized files, verify the published commit |
| Python 3.12, FastAPI, sqlite3, yfinance | Implement the backend, immutable observation store, receipts, Yahoo connection, and candle calculation |
| Node.js/npm, Vue, Vite, Lightweight Charts | Build the browser dashboard and price/volume chart |
| pytest and FastAPI TestClient | Verify data semantics, replay transport, database behavior, and the feed cancellation regression |
| Browser automation and screenshots | Exercise real UI operations, inspect console failures, and preserve selected verification screenshots |
| FFmpeg 9.0.2 via project-local imageio-ffmpeg 0.8.1 | Inspect the supplied screen recording, shorten/re-encode it, add captions, and assemble the single 56-second submission video |

The computer's Windows Python alias did not run, so the agent reused the available bundled Python with project-local dependencies. The Yahoo client could swallow cancellation, so an explicit enable flag and a regression test replaced reliance on cancellation alone. The chart library rejected an inappropriate historical-update call, so latest/new candle updates and historical rebuilds were separated. These were implementation and tool-use changes; they were not changes of AI model.

## Video and evidence preparation

The student's original recording was 65.1333 seconds, exceeding the one-minute limit. Its audio track measured approximately -91 dB and contained no useful narration. The published derivative contains the first 44 seconds of that recording, followed by two six-second verification screenshots from the actual project. The screenshots are visibly labeled as verification screenshots; the demo screen is explicitly labeled as constructed data. Captions identify the design decision to distinguish browser connectivity from market-source freshness/status. The output is a silent, captioned 56-second MP4, not a claim that the still images are continuous live footage. The original recording is preserved outside the repository.

No generative image/video model was used. No AI decision service, chart-image model, live-audio model, or autonomous trading model is implemented in Part 4.1. The curated [evidence log](docs/evidence-log.md) records selected prompts, code, observed checks, decisions, and limitations without exporting the full chat. Credentials, student account details, local absolute user paths, and private third-party messages are omitted from that log.

## Part 4.2 continuation - November 16, 2026

Codex extended the existing app with closing-price SMA/crossover calculations, a Decimal-based simulated broker, persistent paper accounts, receipt-causal and daily-history backtests, the strategy-lab UI, Python reference/accounting tests, Playwright browser tests, and a GitHub Actions workflow. It used pandas and TradingView's documented SMA example as independent calculation references, and fetched actual Yahoo daily bars for a separately labeled experiment. No new AI service is part of the application and no different coding agent/model is claimed. The exact runtime model variant remains unrecorded.

Playwright is a test tool, not a model. It operates the built Vue app and FastAPI in an isolated offline database; its Yahoo/provider fixture tests are not presented as live-provider evidence. The real historical download is recorded separately in docs/part4-2-history-evidence.json. Account examples, fees/slippage, next-price eligibility, unfinished-candle behavior, and look-ahead checks are documented in docs/part4-2.md. The original Part 4.1 report/video describe their pinned version; no new Part 4.2 submission video is claimed here.

## Part 4.2 report and video follow-up - November 17, 2026

The student requested the entire Part 4.2 report, verification, disclosure, evidence log, and GitHub commit together in report.md, then supplied a new 72.67-second recording. Codex prepared a silent, captioned 54-second derivative: 18 seconds from that recording plus 36 seconds of actual Playwright app capture from an isolated database copy. The added capture shows the matching constructed AAPL dataset and the saved actual Yahoo daily-history result; it does not fabricate a successful result for the original MSFT/demo empty-data selection. The original recording and main database are preserved. FFmpeg inspected/encoded the output; a missing Playwright recorder helper was installed only in the ignored local runtime. No model switch or generative media use is claimed. The complete disclosure and revised-approach evidence are also inline in report.md.

## Part 4.3 continuation · December 2, 2026

OpenAI Codex desktop used GPT-6.2 Sol to read the assignment and classroom references, build the application changes, write and run tests, document the model inputs and execution rules, and capture an offline browser demonstration. It used the bundled Python PDF reader to extract reference text, PowerShell and the workspace editor to make changes, Playwright/Chrome to check the browser and record the app, and FFmpeg to encode captions. No additional coding agent or editor was added in this continuation.

The application is configured for GPT-5.4 mini for structured decisions, text and chart images, and GPT-Realtime-2.1 for browser audio. The model choices came from the provider’s documentation for image, JSON and WebRTC capabilities. GPT-5 mini appeared in an initial implementation and was replaced after its provider page marked it deprecated. The configured app model names describe intended live requests. The offline clip and tests use explicitly labeled fixture responses.

During live verification Codex used Playwright to operate the existing workstation against real OpenAI and Yahoo services. GPT-5.4 mini returned decision, chat and vision results. GPT-Realtime-2.1 returned live audio and output transcripts. Windows Speech Synthesis generated two test questions as browser audio input, and FFmpeg combined the capture, captions and actual call audio. The screencast labels the synthetic questions and constructed market replay. The real Yahoo paper fill is independently recorded in the verification log.
