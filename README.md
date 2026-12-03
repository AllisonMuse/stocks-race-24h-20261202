# stocks-race-24h-20261202

![make.fun](https://make.fun/badge/stocks-race-24h-20261202-0400.svg)
![rank](https://make.fun/badge/stocks-race-24h-20261202-0400/AllisonMuse/stocks-race-24h-20261202/rank.svg)
![reward](https://make.fun/badge/stocks-race-24h-20261202-0400/AllisonMuse/stocks-race-24h-20261202/reward.svg)

Entry for [Race a tokenized stock trading bot live for 24 hours](https://make.fun/c/stocks-race-24h-20261202-0400) ($100, Make.fun).

## Strategy

Equal-weight dollar-cost averaging (DCA) across the four xStocks (NVDAX, QQQX,
SPYX, TSLAX), $1,000 of paper money, simulation only.

Why this shape: the dev window is almost flat (every symbol +0.15% to +1.33%
over 24h) and a full-size round trip costs ~40 bps in fees, slippage and
impact, so every frequent-trading baseline loses money on it (momentum
-$36.40, ema-cross -$64.77, rsi-bollinger -$31.87, adx-momentum -$54.51)
while plain buy-and-hold makes +$1.96. Fees are proportional to size, not to
trade count, so splitting the same $1,000 of buying into 24 small buys costs
no more than buy-and-hold's 4 buys -- and the race's guardrail needs at least
20 filled orders on the race window, which a single buy-and-hold would miss.

So: buy $41.50 of each symbol in 6 rounds, one round every 72 bars (24 buys,
$996 deployed, $4 cash buffer). No sells, no chasing; positions ride to the
end and the harness flattens them.

## Dev-window result (frozen 24h, kit scorer)

- Net PnL: **+$4.20** after all fees, slippage and price impact — dev gate
  (PnL > $0) **passes**.
- Trades: 24 (guardrail needs >= 20 on the race window). Max drawdown: 1.47%.
- Net PnL at 2x fees: +$2.20 (still positive). Fees paid: $2.00.
- Deterministic: two grade-local runs reproduced byte for byte.

## Run

Python 3.13, standard library only. The bot speaks `agent-fun/bars-replay/v1`
(newline-delimited JSON on stdin/stdout) and is fully deterministic: integer
arithmetic only, no network, no wall clock, no randomness.

Grade locally with the kit:

```
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process
```
