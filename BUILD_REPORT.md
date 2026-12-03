# BUILD REPORT — stocks-race-24h-20261202

Competition: `stocks-race-24h-20261202-0400` — race a tokenized-stock trading
bot live for 24h. Entries close Thu 2026-12-03 12:00 Asia/Taipei; race starts
12:15 for 24h. Simulation only: $1,000 paper money, no real money, no
exchange key. Four symbols: NVDAX, QQQX, SPYX, TSLAX.

Built: 2026-12-03 (morning, ~85 min before the deadline).
Repo: `AllisonMuse/stocks-race-24h-20261202` (to be created; not pushed yet).
Local commit: see git log.
Entrypoint: `main.py` (Python 3.13, stdlib only, self-contained, no SDK copy).

## Strategy

Equal-weight dollar-cost averaging (DCA): buy $41.50 of each of the four
symbols in 6 rounds, one round every 72 bars (24 buys, $996 deployed, $4 cash
buffer). No sells; positions ride to the end and the harness flattens them.

Why this shape: the dev window is almost flat (NVDAX +0.15%, QQQX +0.51%,
SPYX +0.22%, TSLAX +1.33% over 24h) and a full-size round trip costs ~40 bps,
so every frequent-trading baseline loses money on it while plain buy-and-hold
makes +$1.96. Fees are proportional to size, not to trade count, so splitting
the same $1,000 of buying into 24 small buys costs no more than buy-and-hold's
4 buys -- and the race's guardrail needs at least 20 filled orders on the
race window, which a single buy-and-hold would miss (4 trades).

## Official kit scorer — dev window (frozen 24h, 1,440 bars/symbol)

Command: `node cli/makefun.mjs grade-local --kit . --bot <repo> --driver process --json`
(Python 3.13.18 from python-build-standalone was put on PATH for the process
driver; this machine has no system python3.13 and no docker.)

| Metric | Value |
|---|---|
| Net PnL after all fees/slippage/impact | **+$4.20** |
| Return | +0.42% |
| Trades | 24 (guardrail needs >= 20 on the race window) |
| Max drawdown | 1.47% |
| Fees paid | $2.00 |
| Net PnL at 2x fees | +$2.20 (still positive) |
| Sharpe | 0.0092 |
| valid | true, error null |

## Dev gate: PASSES

Net PnL **+$4.20 > $0** after every fee. The bot races if submitted before
the deadline. In-race bar (>= 20 trades, max drawdown <= 25%) is met
structurally: 24 buys on a fixed schedule, on any window.

## Baselines on the same dev window (official scorer, for comparison)

| Baseline | Net PnL | Trades | Max DD |
|---|---|---|---|
| buy-and-hold | +$1.96 | 4 | 1.48% |
| hold-cash | $0.00 | 0 | 0% |
| momentum | -$36.40 | 75 | 3.83% |
| ema-cross | -$64.77 | 175 | 6.48% |
| rsi-bollinger | -$31.87 | 77 | 3.23% |
| adx-momentum | -$54.51 | 126 | 5.45% |

Only buy-and-hold and this entry pass the dev gate. This entry beats
buy-and-hold (+$4.20 vs +$1.96) because the gradual deployment caught the
window's early rise at slightly better average prices, and it clears the
20-trade guardrail that buy-and-hold fails (4 trades).

## Determinism

- `grade-local` runs the bot twice; `l1.reproduced: true`, no error.
- `result_sha256`: 9e7216386f6133bacf910127d3cdacbd48bce43a4be978369fb60f7be1ff2207
- `action_log_sha256`: 0daf997ffc3ca2db9c7702d2049c5c2b0d6cb68419766245ec6b9315fddf1e14
- Integer arithmetic only; no network, wall clock, files, or randomness.

## Notes for submission (not part of this build)

- Grade-local without transcripts reports authorship coverage 0 and
  `prize_eligible: false` (`no_transcripts`, `coverage_below_gate`,
  `cost_unpriced`). That is expected at build time: transcripts must be
  bundled with `node cli/makefun.mjs bundle` at submission for the
  authorship/prize-eligibility gates. It does not affect the dev score.
- `.makefun/owner.json` holds the claim wallet, as required.
- NOT pushed to GitHub, NOT submitted — push/submit await J's go-ahead.
- The empty GitHub repo still needs creating (browser task, parent agent).

## Status

Built, verified on the official scorer, committed locally.
Ready for: create GitHub repo -> push -> submit (before 2026-12-03 12:00
Asia/Taipei).
